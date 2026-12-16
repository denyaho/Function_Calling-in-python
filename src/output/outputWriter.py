import json

class OutputWriter:

    def __init__(self, output_path: str):
        self.output_path = output_path
        self.output = []

    def add_output(self, function, prompt, arguments):
        self.output.append({
            "prompt": prompt,
            "name": function,
            "parameters": arguments
        })
    

    def output_to_file(self):
        with self.output_path.open("w", encoding="utf-8") as f:
            json.dump(self.output, f, indent=2, allow_nan=False)
