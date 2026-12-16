"""Build the prompts given to the model."""

import json
from typing import Sequence

from src.examples import ARGUMENT_EXAMPLES
from src.models import FunctionDefinition


def build_function_prompt(prompt: str,
                          function_definitions: Sequence[FunctionDefinition]
                          ) -> str:
    """Build the prompt that asks for a function name.

    The prompt ends with an opening quote, so the next tokens are the name.

    Args:
        prompt: The natural-language request.
        function_definitions: The functions to choose from.

    Returns:
        The prompt text.
    """
    functions_list = ""
    for func in function_definitions:
        functions_list += f"- {func.name}: {func.description}\n"
    full_prompt = (
        f"Your task is to choose the appropriate function "
        f"for the given prompt \n"
        f"Available functions: \n{functions_list} \n"
        f"Output only the function name.\n"
        f"Prompt: {prompt} \n"
        f"Function name: \""
    )
    return full_prompt


def build_definition_json(name: str, description: str,
                          parameters: dict[str, str]) -> str:
    """Write a function definition as one line of JSON.

    Args:
        name: Function name.
        description: What the function does.
        parameters: Parameter names mapped to type names.

    Returns:
        The JSON text.
    """
    return json.dumps({
        "name": name,
        "description": description,
        "parameters": {k: {"type": v} for k, v in parameters.items()},
    })


def build_arguments_prompt(function_name: str, prompt: str,
                           parameter_type: dict[str, str],
                           function_definitions: Sequence[FunctionDefinition]
                           ) -> str:
    """Build the prompt with worked examples for argument extraction.

    Args:
        function_name: The chosen function.
        prompt: The natural-language request.
        parameter_type: Parameter names mapped to type names.
        function_definitions: All function definitions.

    Returns:
        The prompt text, ending with ``"Arguments: "``.

    Raises:
        ValueError: If the function is not defined.
    """
    definition = get_function_definition(function_name, function_definitions)
    if definition is None:
        raise ValueError(f"Unknown function: {function_name}")
    parts = [
        "Extract the function arguments from the user request as JSON.\n\n"
    ]

    for example in ARGUMENT_EXAMPLES:
        example_json = build_definition_json(
            example.name, example.description, example.parameters
        )
        parts.append(
            f"Function definition:\n{example_json}\n"
            f"User request:\n{example.request}\n"
            f"Arguments: {json.dumps(example.argument)}\n\n"
            )
    target_json = build_definition_json(
        definition.name, definition.description, parameter_type
    )
    parts.append(
        f"Function definition:\n{target_json}\n"
        f"User request:\n{prompt}\n"
        f"Arguments: "
    )
    return "".join(parts)


def get_function_definition(function_name: str,
                            function_definitions: Sequence[FunctionDefinition]
                            ) -> FunctionDefinition | None:
    """Find a function definition by name.

    Args:
        function_name: The name to look for.
        function_definitions: All function definitions.

    Returns:
        The definition, or None if no function has this name.
    """
    for func in function_definitions:
        if func.name == function_name:
            return func
    return None
