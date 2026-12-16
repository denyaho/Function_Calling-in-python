"""Constraints that decide which tokens may be generated next."""

from typing import Protocol

from pydantic import BaseModel

from src.decoding.FSM import BaseFSM
from src.decoding.TrieTree import TrieNode


class Constraint(Protocol):
    """Interface used by ``ConstrainedDecoder``."""

    def allowed_token_ids(self) -> list[int]:
        """Return the token IDs that may come next."""
        ...

    def advance(self, token_id: int) -> None:
        """Consume the chosen token."""
        ...

    def is_finished(self) -> bool:
        """Return True when generation must stop."""
        ...


class TrieConstraint(BaseModel):
    """Allow only token sequences stored in a trie.

    Attributes:
        node: The current position in the trie. Start with the root.
    """

    node: TrieNode

    def allowed_token_ids(self) -> list[int]:
        """Return the children of the current node.

        Returns:
            Token IDs that continue a stored sequence.
        """
        return list(self.node.children.keys())

    def advance(self, token_id: int) -> None:
        """Move to the child for the chosen token.

        Args:
            token_id: The generated token.

        Raises:
            ValueError: If the token is not a child of the current node.
        """
        if token_id in self.node.children:
            self.node = self.node.children[token_id]
        else:
            raise ValueError(f"Token ID {token_id} not allowed.")

    def is_finished(self) -> bool:
        """Return True when a complete stored sequence was generated."""
        return self.node.is_end_of_word


class FSMConstraints(BaseModel):
    """Allow only tokens that keep an FSM out of the error state.

    Attributes:
        fsm: The machine for the parameter type.
        token_to_string: Text of every token ID in the vocabulary.
        state: The current FSM state.
    """

    fsm: BaseFSM
    token_to_string: dict[int, str]
    state: str

    def allowed_token_ids(self) -> list[int]:
        """Return every token whose characters are all accepted.

        Returns:
            Allowed token IDs.
        """
        allowed_ids = []
        for token_id, token_str in self.token_to_string.items():
            next_state = self.fsm.walk(self.state, token_str)
            if next_state == "error":
                continue
            allowed_ids.append(token_id)
        return allowed_ids

    def advance(self, token_id: int) -> None:
        """Read the chosen token and update the state.

        Args:
            token_id: The generated token.

        Raises:
            ValueError: If the token leads to the error state.
        """
        token_str = self.token_to_string[token_id]
        next_state = self.fsm.walk(self.state, token_str)
        if next_state == "error":
            raise ValueError(f"Token ID {token_id} not allowed.")
        self.state = next_state

    def is_finished(self) -> bool:
        """Return True when the value is complete."""
        if self.fsm.can_end(self.state) and self.state != "start":
            return True
        return False
