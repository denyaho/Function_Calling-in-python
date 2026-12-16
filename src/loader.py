"""Load and validate the two input JSON files."""

import json
from src.models import (
    FunctionDefinition,
    ParamDefinition,
    ReturnDefinition,
    PromptDefinition,
)
from pydantic import ValidationError


def load_prompts(filename: str) -> list[PromptDefinition]:
    """Load the prompts file.

    Args:
        filename: Path of a JSON array of ``{"prompt": ...}`` objects.

    Returns:
        The validated prompts.

    Raises:
        ValueError: If the file is missing, is not valid JSON or has the
            wrong shape.
    """
    try:
        with open(filename, "r") as f:
            data = json.load(f)
        prompts = []
        for item in data:
            prompts.append(
                PromptDefinition(prompt=item["prompt"])
            )
    except FileNotFoundError:
        raise ValueError(f"File {filename} not found.")
    except json.JSONDecodeError:
        raise ValueError(f"{filename} is not a valid JSON file.")
    except Exception as e:
        raise ValueError(f"Unexpected error: {e}")
    return prompts


def load_function_definitions(filename: str) -> list[FunctionDefinition]:
    """Load the function definitions file.

    Args:
        filename: Path of a JSON array of function definitions.

    Returns:
        The validated function definitions.

    Raises:
        ValueError: If the file is missing, is not valid JSON or a
            definition is invalid.
    """
    try:
        with open(filename, "r") as f:
            data = json.load(f)
        functions = []
        for item in data:
            functions.append(
                FunctionDefinition(
                    name=item["name"],
                    description=item["description"],
                    parameters={
                        k: ParamDefinition(type=v["type"])
                        for k, v in item["parameters"].items()
                    },
                    returns=ReturnDefinition(type=item["returns"]["type"])
                )
            )
    except ValidationError as e:
        raise ValueError(f"Validation error: {e}")
    except FileNotFoundError:
        raise ValueError(f"File {filename} not found.")
    except json.JSONDecodeError:
        raise ValueError(f"{filename} is not a valid JSON file.")
    except Exception as e:
        raise ValueError(f"Unexpected error: {e}")
    return functions
