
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

class BuildJsonGrammer:
    def __init__(self, llm):
        self.llm = llm
        self.valid_tokens = {}

    def build(self, function_definition: dict):
        schemas = list()
        for function in function_definition:
            schema = dict()
            schema["name"] = function["name"]
            schema["parameters"] = 