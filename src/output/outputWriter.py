"""Collect results and write them as one JSON array."""

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class OutputWriter(BaseModel):
    """Keep the results in memory and write them to a file at the end.

    Attributes:
        output_path: Where the JSON array is written.
        output: Results added so far.
    """

    output_path: Path
    output: list[dict[str, Any]] = Field(default_factory=list)

    def add_output(self, function: str, prompt: str,
                   arguments: dict[str, Any]) -> None:
        """Add the result of one prompt.

        Args:
            function: The chosen function name.
            prompt: The original prompt.
            arguments: The generated arguments.
        """
        self.output.append({
            "prompt": prompt,
            "name": function,
            "parameters": arguments
        })

    def output_to_file(self) -> None:
        """Write all results as one JSON array.

        Raises:
            ValueError: If a value is NaN or infinite.
            OSError: If the file cannot be written.
        """
        with self.output_path.open("w", encoding="utf-8") as f:
            json.dump(self.output, f, indent=2, allow_nan=False)
