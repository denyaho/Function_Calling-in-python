"""Read the vocabulary file and restore the text of each token."""

import json
from typing import Dict


def get_token_to_string(vocab_path: str) -> Dict[int, str]:
    """Map every token ID to its text.

    Args:
        vocab_path: Path of the vocabulary JSON file.

    Returns:
        Token IDs mapped to the text they stand for.
    """
    with open(vocab_path, "r") as f:
        vocab = json.load(f)
    token_to_string = {
        int(token_id): restore_text(token_str)
        for token_str, token_id in vocab.items()
    }
    return token_to_string


def restore_text(token: str) -> str:
    """Turn the byte-level notation of a token back into text.

    The vocabulary writes control bytes and the space as characters
    U+0100 to U+0120 (for example ``"Ġ"`` for a space). Other characters
    are kept as they are.

    Args:
        token: The token as written in the vocabulary file.

    Returns:
        The token with spaces and control characters restored.
    """
    result = ""
    for c in token:
        code_point = ord(c)
        if 256 <= code_point <= 288:
            c = chr(code_point - 256)
        result += c
    return result
