"""Worked examples placed in the argument prompt."""

from pydantic import BaseModel


class ArgumentExample(BaseModel):
    """One worked example: a definition, a request and its arguments.

    The functions are made up and never match the test functions.
    """

    name: str
    description: str
    parameters: dict[str, str]
    request: str
    argument: dict[str, object]


ARGUMENT_EXAMPLES = (
    ArgumentExample(
        name="fn_book_room",
        description="Book a room for a guest.",
        parameters={"guest": "string", "nights": "integer"},
        request="Book 3 nights for peter",
        argument={"guest": "peter", "nights": 3},
    ),
    ArgumentExample(
        name="fn_move_marker",
        description="Move a marker by an offset.",
        parameters={"label": "string", "offset": "number"},
        request="Move the marker 'Start here' by -12",
        argument={"label": "Start here", "offset": -12},
    ),
    ArgumentExample(
        name="fn_split_join",
        description="Split a text at a regex pattern and join the parts.",
        parameters={"text": "string", "regex": "string", "joiner": "string"},
        request="Split 'x1y22z' at the numbers "
                "and join the parts with a plus sign",
        argument={"text": "x1y22z", "regex": "[0-9]+", "joiner": "+"},
    ),
    ArgumentExample(
        name="fn_mask_text",
        description="Replace characters matching a regex pattern with a mask.",
        parameters={"text": "string", "regex": "string", "mask": "string"},
        request="Mask the letters x, y and z in 'Lazy fox' with percent signs",
        argument={"text": "Lazy fox", "regex": "[xyz]", "mask": "%"},
    ),
)
