import numpy as np
from typing import List

class ConstrainedDecoder:
    def __init__(self, model: object):
        self.model = model

    def generate(self, prompt: str, constraint: object) -> list:
        input_ids = self.model.encode(prompt)[0].tolist()

        generated = []

        max_new_tokens = 64

        for _ in range(max_new_tokens):
            allowed = constraint.allowed_token_ids()
            if not allowed:
                break
            logits = self.model.get_logits_from_input_ids(input_ids + generated)
            masked = self._masks_logits(logits, allowed)
            next_id = int(np.argmax(masked))

            generated.append(next_id)
            constraint.advance(next_id)
            if constraint.is_finished():
                return generated
        return ValueError("Failed to generate within constraints")


    def _masks_logits(self, logits: np.ndarray, allowed: List[int]):
        masked = np.full_like(logits, -np.inf)
        for token_id in allowed:
            masked[token_id] = logits[token_id]
        return masked