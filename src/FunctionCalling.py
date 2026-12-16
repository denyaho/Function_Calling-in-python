"""Turn one prompt into a function name and its arguments."""

import json
import math
from typing import Any

from pydantic import BaseModel

from src.decoding.ConstrainedDecoding import ConstrainedDecoder
from src.decoding.FSM import BooleanFSM, IntegerFSM, NumberFSM, StringFSM
from src.decoding.TrieTree import TokenTrie
from src.decoding.constraints import FSMConstraints, TrieConstraint
from src.models import FunctionDefinition
from src.prompts import build_arguments_prompt, build_function_prompt
from src.vocab import get_token_to_string


class FunctionCallingService(BaseModel):
    """Choose a function with the model, then generate its arguments.

    Attributes:
        function_definitions: The functions the model may choose from.
        decoder: The constrained decoder wrapping the model.
        vocab_path: Path of the vocabulary JSON file.
    """

    function_definitions: list[FunctionDefinition]
    decoder: ConstrainedDecoder
    vocab_path: str

    def call(self, prompt: str) -> tuple[str, dict[str, Any]]:
        """Process one prompt.

        Args:
            prompt: The natural-language request.

        Returns:
            The function name and a dict of its arguments.

        Raises:
            ValueError: If the name or an argument cannot be generated.
        """
        function_name = self._select_function(prompt)
        arguments = self._select_argument(prompt, function_name)
        return (function_name, arguments)

    def _select_function(self, prompt: str) -> str:
        """Let the model choose one of the defined function names.

        Args:
            prompt: The natural-language request.

        Returns:
            The chosen function name.

        Raises:
            ValueError: If no name can be generated.
        """
        function_prompt = build_function_prompt(
            prompt, self.function_definitions
        )

        tree = self._build_function_trie()
        constraint = TrieConstraint(node=tree.root)
        try:
            generated = self.decoder.generate(function_prompt, constraint)
        except ValueError as e:
            raise ValueError(f"Error generating function name: {e}")

        # The last token is the closing quote that marks the end of the name.
        function_name = self.decoder.model.decode(generated[:-1])
        return function_name

    def _select_argument(self, prompt: str,
                         function_name: str) -> dict[str, Any]:
        """Generate every argument of the chosen function, one by one.

        The code writes the JSON structure (``{``, keys, ``,``); the model
        only writes each value under the FSM of its type.

        Args:
            prompt: The natural-language request.
            function_name: The chosen function.

        Returns:
            Argument names mapped to Python values.

        Raises:
            ValueError: If a value cannot be generated or is invalid.
        """
        parameter_type = self._get_parameter_types_of_function(function_name)

        arguments_prompt = build_arguments_prompt(
            function_name, prompt, parameter_type, self.function_definitions)

        arguments_prompt += "{"
        arguments: dict[str, Any] = {}
        for i, (param, param_type) in enumerate(parameter_type.items()):
            if i > 0:
                arguments_prompt += ", "
            arguments_prompt += f"\"{param}\":"
            constraint = self._choose_constraint(
                param_type, get_token_to_string(self.vocab_path))
            try:
                generated = self.decoder.generate(arguments_prompt, constraint)
            except ValueError as e:
                raise ValueError(
                    f"Error generating argument for parameter '{param}': {e}")
            value: Any
            if param_type in ["string", "boolean"]:
                text = self.decoder.model.decode(generated)
                if param_type == "string":
                    start = text.index('"')
                    value, end = json.JSONDecoder().raw_decode(text, start)
                    arguments_prompt += text[:end]
                else:  # boolean
                    word = text.strip()
                    if word not in ["true", "false"]:
                        raise ValueError(f"Invalid boolean value: {word}")
                    value = word == "true"
                    arguments_prompt += text
            else:
                # The last token is "," or "}", which only marks the end.
                raw = self.decoder.model.decode(generated[:-1])
                if param_type == "integer":
                    value = int(raw)
                elif param_type == "number":
                    value = float(raw)
                    if not math.isfinite(value):
                        raise ValueError(f"Number out of range: {value}")
                if (
                    param_type == "integer"
                    and not -(2**31) <= value <= 2**31 - 1
                ):
                    raise ValueError(f"Integer out of range: {value}")

                arguments_prompt += raw
            arguments[param] = value
        arguments_prompt += "}"
        return arguments

    def _get_parameter_types_of_function(self,
                                         function_name: str) -> dict[str, str]:
        """Return the parameter types of a function.

        Args:
            function_name: Name of a defined function.

        Returns:
            Parameter names mapped to type names such as ``"number"``.

        Raises:
            ValueError: If the function is not defined.
        """
        for func in self.function_definitions:
            if func.name == function_name:
                param_type: dict[str, str] = {}
                for param, value in func.parameters.items():
                    param_type[param] = value.type
                return param_type
        raise ValueError(f"Unknown function: {function_name}")

    def _choose_constraint(self, parameter_type: str,
                           token_to_string: dict[int, str]) -> FSMConstraints:
        """Return a fresh constraint for one parameter type.

        Args:
            parameter_type: The type name from the definition.
            token_to_string: Text of every token ID.

        Returns:
            An FSM constraint in its start state.

        Raises:
            ValueError: If the type is not supported.
        """
        if parameter_type == "string":
            fsm: StringFSM | IntegerFSM | NumberFSM | BooleanFSM = StringFSM()
        elif parameter_type == "integer":
            fsm = IntegerFSM()
        elif parameter_type == "number":
            fsm = NumberFSM()
        elif parameter_type == "boolean":
            fsm = BooleanFSM()
        else:
            raise ValueError(f"Unsupported parameter type: {parameter_type}")
        return FSMConstraints(fsm=fsm, token_to_string=token_to_string,
                              state="start")

    def _build_function_trie(self) -> TokenTrie:
        """Build a trie of every function name followed by a quote.

        The quote token lets the model end a name that is a prefix of
        another one (``fn_add`` and ``fn_add_numbers``).

        Returns:
            The trie of function names.
        """
        tree = TokenTrie()

        quote_id = self.decoder.model.encode('"')[0].tolist()
        for func in self.function_definitions:
            tokens = self.decoder.model.encode(func.name)[0].tolist()
            tree.insert(tokens + quote_id)

        return tree
