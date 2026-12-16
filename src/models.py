"""Pydantic models for the input and output files."""

from pydantic import BaseModel
from typing import Literal


class ParamDefinition(BaseModel):
    """Type of one function parameter."""

    type: Literal["string", "number", "boolean", "array", "object", "integer"]


class ReturnDefinition(BaseModel):
    """Type of a function's return value."""

    type: Literal["string", "number", "boolean", "array", "object", "integer"]


class FunctionDefinition(BaseModel):
    """One entry of the function definitions file."""

    name: str
    description: str
    parameters: dict[str, ParamDefinition]
    returns: ReturnDefinition


class PromptDefinition(BaseModel):
    """One entry of the prompts file."""

    prompt: str


class FunctionCall(BaseModel):
    """A prompt to process (currently unused)."""

    prompt: str


class OutputFormat(BaseModel):
    """One entry of the output file (currently unused)."""

    prompt: str
    name: str
    parameters: dict[str, object]
