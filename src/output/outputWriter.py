class OutputWriter:

    def __init__(self):
        pass

    def build_output_json(self, function_name, prompt: str, function_definitions):
        output = {
            "prompt": prompt,
            "name": function_name,
            "parameters": self._get_function_parameters(function_name, function_definitions),
        }
        return output

    def _get_function_parameters(self, function_name, function_definitions):
        param_type = {}
        for function in function_definitions:
            if function.name == function_name:
                parameter = function.parameters
                for param, value in parameter.items():
                    param_type[param] = value.type
                return param_type
        return None