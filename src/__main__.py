from src.loader import load_function_definitions, load_prompts
import argparse
from src.output.outputWriter import OutputWriter    
from pathlib import Path
import sys
from llm_sdk import Small_LLM_Model
#from src.LLMClient import LLMClient 
from src.FunctionCalling import FunctionCallingService
from src.decoding.ConstrainedDecoding import ConstrainedDecoder
# from src.BuildJsonGrammer import JSONtoRegex
# from src.decoding.TrieTree import build_function_trie

INPUT_DIR = "data/input"
OUTPUT_DIR = "data/output"
FUNCTIONS_DEFINITION = "functions_definition.json"
INPUT_FILE = "function_calling_tests.json"
OUTPUT_FILE = "function_calling_results.json"

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Load and print function definitions from a JSON file.")
    parser.add_argument("--functions_definition", type=Path,
                            default=Path(INPUT_DIR + "/" + FUNCTIONS_DEFINITION))
    parser.add_argument("--input", type=Path,
                            default=Path(INPUT_DIR + "/" + INPUT_FILE))
    parser.add_argument("--output", type=Path,
                            default=Path(OUTPUT_DIR + "/" + OUTPUT_FILE))
    args, unknown = parser.parse_known_args()
    if unknown:
        raise ValueError(f"Unknown arguments: {unknown}")
    return args

def main():
    try:
        args = parse_args()
    except ValueError as e:
        print(e)
        sys.exit(2)
    
    functions_path = str(args.functions_definition)
    prompt_path = str(args.input)
    output_path = str(args.output)

    function_definitions = load_function_definitions(functions_path)
    prompts = load_prompts(prompt_path)
    print(prompts)
    model = Small_LLM_Model()

    decoder = ConstrainedDecoder(model)
    output_writer = OutputWriter()

    vocab_path = model.get_path_to_vocab_file()
    function_caller = FunctionCallingService(function_definitions, model, decoder, output_writer, vocab_path)
    for prompt in prompts:
        function_caller.call(prompt.prompt)
        print("----")

if __name__ == "__main__":
    main()
