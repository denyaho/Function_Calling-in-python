"""Token trie used to constrain the function name."""

from __future__ import annotations

from pydantic import BaseModel, Field


class TrieNode(BaseModel):
    """One node of a token trie.

    Attributes:
        children: Child nodes, keyed by token ID.
        is_end_of_word: True if a stored token sequence ends here.
    """

    children: dict[int, TrieNode] = Field(default_factory=dict)
    is_end_of_word: bool = False


TrieNode.model_rebuild()


class TokenTrie(BaseModel):
    """Prefix tree of token ID sequences.

    Attributes:
        root: The empty root node.
    """

    root: TrieNode = Field(default_factory=TrieNode)

    def insert(self, tokens: list[int]) -> None:
        """Store one token sequence.

        Args:
            tokens: Token IDs to store, in order.
        """
        node = self.root
        for token in tokens:
            if token not in node.children:
                node.children[token] = TrieNode()
            node = node.children[token]
        node.is_end_of_word = True

    def search(self, tokens: list[int]) -> bool:
        """Check whether a complete sequence is stored.

        Args:
            tokens: Token IDs to look up.

        Returns:
            True if exactly this sequence was inserted.
        """
        node = self.root
        for token in tokens:
            if token not in node.children:
                return False
            node = node.children[token]
        return node.is_end_of_word

    def starts_with(self, tokens: list[int]) -> bool:
        """Check whether a stored sequence begins with the given tokens.

        Args:
            tokens: Token IDs of the prefix.

        Returns:
            True if at least one stored sequence has this prefix.
        """
        node = self.root
        for token in tokens:
            if token not in node.children:
                return False
            node = node.children[token]
        return True
