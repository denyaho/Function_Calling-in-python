from typing import List
from src.decoding.TrieTree import TokenTrie
from src.decoding.constraints import TrieConstraint
from src.decoding.constraints import FSMConstraints
from src.decoding.FSM import StringFSM, IntegerFSM, NumberFSM
import json


ARGUMENT_EXAMPLES = [
      {
          "name": "fn_book_room",
          "description": "Book a room for a guest.",
          "parameters": {"guest": "string", "nights": "integer"},
          "request": "Book 3 nights for peter",
          "arguments": {"guest": "peter", "nights": 3},
      },
      {
          "name": "fn_move_marker",
          "description": "Move a marker by an offset.",
          "parameters": {"label": "string", "offset": "number"},
          "request": "Move the marker 'Start here' by -12",
          "arguments": {"label": "Start here", "offset": -12},
      },
      {
          "name": "fn_split_join",
          "description": "Split a text at a regex pattern and join the parts.",
          "parameters": {"text": "string", "regex": "string", "joiner": "string"},
          "request": "Split 'x1y22z' at the numbers and join the parts with a plus sign",
          "arguments": {"text": "x1y22z", "regex": "[0-9]+", "joiner": "+"},
      },
      {
          "name": "fn_mask_text",
          "description": "Replace characters matching a regex pattern with a mask.",
          "parameters": {"text": "string", "regex": "string", "mask": "string"},
          "request": "Mask the letters x, y and z in 'Lazy fox' with percent signs",
          "arguments": {"text": "Lazy fox", "regex": "[xyz]", "mask": "%"},
      },
]


class FunctionCallingService:

    def __init__(self, function_definitions: List, llm, decoder, output_writer, vocab_path):
        self.function_definitions = function_definitions
        self.llm = llm
        self.decoder = decoder
        self.output_writer = output_writer
        self.vocab_path = vocab_path

    def _build_function_prompt(self, prompt: str):
        functions_list = ""
        for func in self.function_definitions:
            functions_list += f"- {func.name}: {func.description}\n"
        full_prompt = f"Your task is to choose the appropriate function for the given prompt \n" \
               f"Available functions: \n{functions_list} \n" \
               f"Output only the function name.\n" \
               f"Prompt: {prompt} \n" \
               f"Function name: \""
        return full_prompt
    def _build_definition_json(self, name: str, description: str, parameters: dict[str, str]):
            return json.dumps({"name": name, "description": description,
                          "parameters": {k: {"type": v} for k, v in parameters.items()}})

    def _build_arguments_prompt(self, function_name: str, prompt, parameter_type):
        definition = self._get_function_definition(function_name)
        parts = ["Extract the function arguments from the user request as JSON.\n\n"]
        
        for example in ARGUMENT_EXAMPLES:
            example_json = self._build_definition_json(example["name"], example["description"], example["parameters"])
            parts.append(
                f"Function definition:\n{example_json}\n"
                f"User request:\n{example['request']}\n"
                f"Arguments: {json.dumps(example['arguments'])}\n\n"
                )
        target_json = self._build_definition_json(definition.name, definition.description, parameter_type)
        parts.append(
            f"Function definition:\n{target_json}\n"
            f"User request:\n{prompt}\n"
            f"Arguments: "
        )
        return "".join(parts)
        definition = self._get_function_definition(function_name)
        definition_json = json.dumps({"name": definition.name, "description": definition.description,
                      "parameters": {k: {"type": v.type} for k, v in definition.parameters.items()}})
        
        full_prompt = (
        "You are a function argument extraction assistant.\n"
        "Extract arguments from the user request "
        "using the provided function definition.\n\n"

        "Rules:\n"
        "- Follow the parameter names and data types.\n"
        "- Use parameter descriptions to determine their meaning.\n"
        "- Preserve explicitly provided string values exactly.\n"
        "- Preserve case, spelling, punctuation and whitespace "
        "within literal string values.\n"
        "- Do not invent missing information.\n"
        "- Do not include explanations.\n"
        "- Return only JSON arguments.\n\n"

        f"Function definition:\n{definition_json}\n\n"
        f"User request:\n{prompt}\n\n"
        "Arguments: "
        )
        return full_prompt
        # full_prompt = f"Your task is to provide the arguments for the function '{function_name}' in JSON format.\n"
        # if "string" in parameter_type.values():
        #     full_prompt += (
        #         "Copy string values supplied in the request exactly. Preserve uppercase and lowercase letters, "
        #         "including in names. Do not capitalize lowercase names. "
        #         "For example, if the request says 'Greet alice', the name is 'alice'.\n"
        #     )
        # full_prompt += f"Prompt: {prompt} \n" \
        #                f"Argument: "

    
    def _get_function_definition(self, function_name: str):
        for func in self.function_definitions:
            if func.name == function_name:
                return func
        return None

    def call(self, prompt: str):
        function_prompt = self._build_function_prompt(prompt)

        tree = self._build_function_trie()
        constraint = TrieConstraint(tree)
        try:
            generated = self.decoder.generate(function_prompt, constraint)
        except ValueError as e:
            print(f"Error generating function name: {e}")

        print(f"Function calling result: prompt: {prompt}")
        print(f"Generated function name: {self.decoder.model.decode(generated)}")
        function_name = self.decoder.model.decode(generated)

        parameter_type = self._get_parameter_types_of_function(function_name)

        arguments_prompt = self._build_arguments_prompt(function_name, prompt, parameter_type)

        arguments_prompt += "{"
        arguments = {}
        for i, (param, param_type) in enumerate(parameter_type.items()):
            if i > 0:
                arguments_prompt += ", "
            arguments_prompt += f"\"{param}\":"
            constraint = self._choose_constraint(param_type, self._get_token_to_string(self.vocab_path))
            try:
                generated = self.decoder.generate(arguments_prompt, constraint)
            except ValueError as e:
                print(f"Error generating argument for parameter '{param}': {e}")

            print(f"Generated argument for parameter '{param}': {self.decoder.model.decode(generated)}")
            if param_type == "string":
                text = self.decoder.model.decode(generated)
                start = text.index('"')
                value, end = json.JSONDecoder().raw_decode(text, start)
                arguments_prompt += text[:end]
            else:
                raw = self.decoder.model.decode(generated[:-1])
                
                value = float(raw)
                arguments_prompt += raw
            arguments[param] = value
        return (function_name, arguments)


    def _get_parameter_types_of_function(self, function_name: str):
        for func in self.function_definitions:
            if func.name == function_name:
                param_type = {}
                for param, value in func.parameters.items():
                    param_type[param] = value.type
                return param_type
        return None

    def _choose_constraint(self, parameter_type, token_to_string):
        if parameter_type == "string":
            return FSMConstraints(StringFSM(), token_to_string, "start")
        elif parameter_type == "integer":
            return FSMConstraints(IntegerFSM(), token_to_string, "start")
        elif parameter_type == "number":
            return FSMConstraints(NumberFSM(), token_to_string, "start")
        else:
            raise ValueError(f"Unsupported parameter type: {parameter_type}")

    def _build_function_trie(self):
        tree = TokenTrie()

        for func in self.function_definitions:
            tokens = self.decoder.model.encode(func.name)
            tree.insert(tokens[0].tolist())
        return tree

        # import json
        # with open(self.vocab_path, "r") as f:
        #     vocab = json.load(f)

        # def find_token_sequence(remaining: str, vocab, path, tree):
        #     if not remaining:
        #         tree.insert(path)
        #         return
        #     for token, token_str in vocab.items():
        #         if token and remaining.startswith(token_str):
        #             find_token_sequence(remaining[len(token_str):], vocab, path + [token], tree)
        
        # for func in self.function_definitions:
        #     find_token_sequence(func.name, vocab, [], tree)
        # return tree

    def _generate_function_name(self, prompt: str):
        _ = self.decoder.generate(prompt, self.function_trie)


        pass

    def _get_token_to_string(self, vocab_path):

        import json
        with open(vocab_path, "r") as f:
            vocab = json.load(f)
        token_to_string = {int(token_id): self._restore_text(token_str) for token_str, token_id in vocab.items()}
        return token_to_string

    def _restore_text(self, token: str):
        result = ""

        for c in token:
            code_point = ord(c)

            if 256 <= code_point <= 288:
                c = chr(code_point - 256)
            result += c
        return result
    def _generate_function_arguments(self):
        pass

    def _build_json_output(self, function_name, prompt: str):
        output = {
            "prompt": prompt,
            "name": function_name,
            "parameters": self.function_definitions[function_name]
        }

    def _example_function_definitions(self):
        return {
            {
                "name": ""
            }
        }