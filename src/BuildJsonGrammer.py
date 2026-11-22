
## 出力例
# [
#   {
#     "prompt": "What is the sum of 2 and 3?",
#     "name": "fn_add_numbers",
#     "parameters": {"a": 2.0, "b": 3.0}
#   },
#   {
#     "prompt": "Reverse the string 'hello'",
#     "name": "fn_reverse_string",
#     "parameters": {"s": "hello"}
#   }
# ]

from src.models import FunctionDefinition
import re

class JSONtoRegex:
    def __init__(self):
        self.valid_tokens = {}
        self.schema = None

        self.INTEGER = r'-?(0|[1-9][0-9]*)'
        self.NUMBER = r'-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?'
        self.STRING = r'[^"\\]*'
        self.BOOLEAN = r'(true|false)'
        self.WHITESPACE = r'[ \t\n\r]*'

    def build(self, function_definition: FunctionDefinition):
        self.schema = {
            "type": "object",
            "name": function_definition.name,
            "properties": self.get_params(function_definition.parameters)
            }

    def get_params(self, parameters):
        params = dict()
        for arg_name, param_def in parameters.items():
            params[arg_name] = {"type": param_def.type}
        return params

    def convert(self):
        return self._convert_schema(self.schema)

    def _convert_schema(self, schema: dict):

        schema_type = schema.get("type")

        if schema_type == "object":
            return self._convert_object(schema)
        elif schema_type == "array":
            return self._convert_array(schema)
        elif schema_type == "string":
            return self._convert_string(schema)
        elif schema_type == "number":
            return self._convert_number(schema)
        elif schema_type == "boolean":
            return self._convert_boolean(schema)
        else:
            raise ValueError(f"unsupported schema type: {schema_type}")

    def _convert_number(self, schema: dict):
        return self.NUMBER

    def _convert_string(self, schema: dict):
        return f'"{self.STRING}"'

    def _convert_boolean(self, schema: dict):
        return self.BOOLEAN


    def _convert_object(self, schema: dict):
        properties = schema.get("properties", {})

        if not properties:
            return r'\{\}'

        prop_regexes = []
        for prop_name, prop_schema in properties.items():
            prop_regex = f'"{re.escape(prop_name)}"'
            prop_regex += f'{self.WHITESPACE}:{self.WHITESPACE}'
            prop_regex += self._convert_schema(prop_schema)
            prop_regexes.append(prop_regex)

        inner = f'{self.WHITESPACE},{self.WHITESPACE}'.join(prop_regexes)
        return f'\\{{{self.WHITESPACE}{inner}{self.WHITESPACE}\\}}'
