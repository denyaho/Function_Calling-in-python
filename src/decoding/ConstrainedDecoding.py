"""Greedy decoding loop that applies a constraint at every step."""

from typing import Any, Protocol, runtime_checkable

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from src.decoding.constraints import Constraint


@runtime_checkable
class LanguageModel(Protocol):
    """Methods of ``llm_sdk.Small_LLM_Model`` used here.

    A fake model with the same methods can be used in tests.
    """

    def encode(self, text: str) -> Any:
        """Return the token IDs of a text as a 2D tensor."""
        ...

    def decode(self, ids: list[int]) -> str:
        """Return the text of token IDs."""
        ...

    def get_logits_from_input_ids(self, input_ids: list[int]) -> list[float]:
        """Return the logits of the next token."""
        ...


class ConstrainedDecoder(BaseModel):
    """Generate tokens while masking those a constraint forbids.

    Attributes:
        model: The language model.
        max_new_tokens: Upper limit of generated tokens for one value.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    model: LanguageModel
    max_new_tokens: int = Field(default=64, gt=0)

    def generate(self, prompt: str, constraint: Constraint) -> list[int]:
        """Generate tokens until the constraint is finished.

        Args:
            prompt: Text given to the model before generation.
            constraint: Decides allowed tokens and when to stop.

        Returns:
            The generated token IDs, including the last token.

        Raises:
            ValueError: If no token is allowed or the limit is reached.
        """
        input_ids = self.model.encode(prompt)[0].tolist()

        generated: list[int] = []

        for _ in range(self.max_new_tokens):
            allowed = constraint.allowed_token_ids()
            if not allowed:
                break
            logits = self.model.get_logits_from_input_ids(
                input_ids + generated
            )
            masked = self._masks_logits(logits, allowed)
            next_id = int(np.argmax(masked))

            generated.append(next_id)
            constraint.advance(next_id)
            if constraint.is_finished():
                return generated
        raise ValueError("Failed to generate within constraints")

    def _masks_logits(self, logits: list[float],
                      allowed: list[int]) -> np.ndarray:
        """Set the logits of all forbidden tokens to minus infinity.

        Args:
            logits: Scores of every token in the vocabulary.
            allowed: Token IDs that may be chosen.

        Returns:
            A copy of the logits where only allowed tokens keep their score.
        """
        masked = np.full_like(logits, -np.inf)
        for token_id in allowed:
            masked[token_id] = logits[token_id]
        return masked
