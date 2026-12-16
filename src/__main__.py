"""Command-line entry point: ``python -m src``."""

from src.loader import load_function_definitions, load_prompts
import argparse
from src.output.outputWriter import OutputWriter
from pathlib import Path
import sys
from llm_sdk import Small_LLM_Model
from src.FunctionCalling import FunctionCallingService
from src.decoding.ConstrainedDecoding import ConstrainedDecoder

INPUT_DIR = "data/input"
OUTPUT_DIR = "data/output"
FUNCTIONS_DEFINITION = "functions_definition.json"
INPUT_FILE = "function_calling_tests.json"
OUTPUT_FILE = "function_calls.json"


def _parse_args() -> argparse.Namespace:
    """Parse the command-line options.

    Returns:
        The parsed options, with defaults for missing ones.

    Raises:
        ValueError: If an unknown option is given.
    """
    parser = argparse.ArgumentParser(
        description="Load and print function definitions "
                    "from a JSON file."
    )
    parser.add_argument(
        "--functions_definition", type=Path,
        default=Path(INPUT_DIR + "/" + FUNCTIONS_DEFINITION)
    )
    parser.add_argument("--input", type=Path,
                        default=Path(INPUT_DIR + "/" + INPUT_FILE))
    parser.add_argument("--output", type=Path,
                        default=Path(OUTPUT_DIR + "/" + OUTPUT_FILE))
    args, unknown = parser.parse_known_args()
    if unknown:
        raise ValueError(f"Unknown arguments: {unknown}")
    return args


def _get_file_path() -> tuple[str, str, str]:
    """Return the three file paths from the command line.

    Returns:
        Paths of the function definitions, the prompts and the output.
    """
    args: argparse.Namespace = _parse_args()

    function_path: str = str(args.functions_definition)
    prompt_path: str = str(args.input)
    output_path: str = str(args.output)
    return function_path, prompt_path, output_path


def main() -> None:
    """Load the inputs, process every prompt and write the results."""
    try:
        functions_path: str
        prompt_path: str
        output_path: str
        functions_path, prompt_path, output_path = _get_file_path()

        output: Path = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output_writer = OutputWriter(output_path=output)

        function_definitions = load_function_definitions(functions_path)
        prompts = load_prompts(prompt_path)
    except Exception as e:
        sys.stderr.write(str(e) + "\n")
        sys.exit(2)

    model = Small_LLM_Model()

    decoder = ConstrainedDecoder(model=model)
    vocab_path = model.get_path_to_vocab_file()
    function_caller = FunctionCallingService(
        function_definitions=function_definitions,
        decoder=decoder,
        vocab_path=vocab_path,
    )
    err_count = 0
    for prompt in prompts:
        try:
            function, arguments = function_caller.call(prompt.prompt)
            output_writer.add_output(function, prompt.prompt, arguments)
        except ValueError as e:
            sys.stderr.write(str(e) + "\n")
            err_count += 1
            continue
        except Exception as e:
            sys.stderr.write(str(e) + "\n")
            err_count += 1
            continue
    output_writer.output_to_file()
    if err_count > 0:
        sys.stderr.write(f"Total errors: {err_count}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
