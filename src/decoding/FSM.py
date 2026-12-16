"""Character-level finite-state machines for parameter values.

Each machine reads one character at a time. A token is allowed when every
character of it keeps the machine out of the ``"error"`` state. The value is
complete when the machine reaches the ``"end"`` state.
"""

from pydantic import BaseModel


class BaseFSM(BaseModel):
    """Common logic of all value FSMs.

    Subclasses only define ``transition``.
    """

    def transition(self, state: str, char: str) -> str:
        """Return the next state after reading one character.

        Args:
            state: The current state.
            char: The character to read.

        Returns:
            The next state, or ``"error"`` if the character is not allowed.
        """
        raise NotImplementedError

    def walk(self, state: str, input: str) -> str:
        """Read every character of a token.

        Args:
            state: The state before the token.
            input: The text of the token.

        Returns:
            The state after the token, or ``"error"`` as soon as one
            character is not allowed.
        """
        for char in input:
            state = self.transition(state, char)
            if state == "error":
                break
        return state

    def can_end(self, state: str) -> bool:
        """Tell whether the value is complete.

        Args:
            state: The current state.

        Returns:
            True only in the ``"end"`` state.
        """
        return state == "end"


class IntegerFSM(BaseFSM):
    """JSON integer such as ``-12``, ended by ``,`` or ``}``."""

    def transition(self, state: str, char: str) -> str:
        """Return the next state for an integer value.

        Args:
            state: The current state.
            char: The character to read.

        Returns:
            The next state, or ``"error"``.
        """
        is_digit = "0" <= char <= "9"

        if state in ["start", "sign", "space"] and is_digit:
            if char == "0":
                return "zero"
            else:
                return "integer"
        if state == "start" and char == " ":
            return "space"
        if state == "integer" and is_digit:
            return "integer"
        if state in ["start", "space"] and char == "-":
            return "sign"
        if state in ["zero", "integer"] and char in ",}":
            return "end"
        if state == "end" and char in ",}":
            return "end"
        return "error"


class NumberFSM(BaseFSM):
    """JSON number such as ``-1.5e3``, ended by ``,`` or ``}``."""

    def transition(self, state: str, char: str) -> str:
        """Return the next state for a number value.

        Args:
            state: The current state.
            char: The character to read.

        Returns:
            The next state, or ``"error"``.
        """
        is_digit = "0" <= char <= "9"

        if state in ["start", "sign", "space"] and is_digit:
            if char == "0":
                return "zero"
            else:
                return "integer"
        if state == "start" and char == " ":
            return "space"
        if state in ["start", "space"] and char == "-":
            return "sign"
        if state in ["integer", "zero"] and char == ".":
            return "decimal"
        if (
            state in ["zero", "integer", "decimal_digit"]
            and char in ["E", "e"]
        ):
            return "exponent"
        if state == "integer" and is_digit:
            return "integer"
        if state in ["decimal", "decimal_digit"] and is_digit:
            return "decimal_digit"
        if state == "exponent" and char in ["+", "-"]:
            return "exponent_sign"
        if (
            state in ["exponent", "exponent_sign", "exponent_digit"]
            and is_digit
        ):
            return "exponent_digit"
        if (
            state in ["zero", "integer", "exponent_digit", "decimal_digit"]
            and char in ",}"
        ):
            return "end"
        if state == "end":
            return "end"
        return "error"


class StringFSM(BaseFSM):
    """JSON string with escapes, ended by its closing quote."""

    def transition(self, state: str, char: str) -> str:
        """Return the next state for a string value.

        Args:
            state: The current state.
            char: The character to read.

        Returns:
            The next state, or ``"error"``.
        """
        if state in ["start", "space"] and char == '"':
            return "string"
        if state == "start" and char == " ":
            return "space"
        if state == "string" and char == "\\":
            return "escape"
        if state == "escape" and char in "\"\\/bfnrt":
            return "string"
        if state == "string" and char == "\"":
            return "end"
        if state == "string" and char < " ":
            return "error"
        if state == "string":
            return "string"
        if state == "end" and char in ",}[] \t\n\r":
            return "end"
        return "error"


class BooleanFSM(BaseFSM):
    """JSON ``true`` or ``false``, complete as soon as the word is read."""

    def transition(self, state: str, char: str) -> str:
        """Return the next state for a boolean value.

        Args:
            state: The current state.
            char: The character to read.

        Returns:
            The next state, or ``"error"``.
        """
        if state == "start" and char == " ":
            return "space"
        if state in ["start", "space"] and char == "t":
            return "true1"
        if state == "true1" and char == "r":
            return "true2"
        if state == "true2" and char == "u":
            return "true3"
        if state == "true3" and char == "e":
            return "end"
        if state in ["start", "space"] and char == "f":
            return "false1"
        if state == "false1" and char == "a":
            return "false2"
        if state == "false2" and char == "l":
            return "false3"
        if state == "false3" and char == "s":
            return "false4"
        if state == "false4" and char == "e":
            return "end"
        return "error"
