from typing import Protocol

class Constraint(Protocol):

    def get_valid_tokens(self):
        pass

    def advance(self):
        pass

    def is_finished(self):
        pass


class TrieConstraint:

    def __init__(self, trieTree):
        self.node = trieTree.root

    def allowed_token_ids(self):
        allowed_ids = []
        for token_id in self.node.children.keys():
            allowed_ids.append(token_id)
        return allowed_ids

    def advance(self, token_id):
        if token_id in self.node.children:
            self.node = self.node.children[token_id]
        else:
            raise ValueError(f"Token ID {token_id} not allowed.")

    def is_finished(self):
        return self.node.is_end_of_word

class FSMConstraints:

    def __init__(self, fsm, token_to_string, state):
        self.fsm = fsm
        self.state = state
        self.token_to_string = token_to_string

    def allowed_token_ids(self):
        allowed_ids = []
        for token_id, token_str in self.token_to_string.items():
            next_state = self.fsm.walk(self.state, token_str)
            if next_state == "error":
                continue
            allowed_ids.append(token_id)
        return allowed_ids

    def advance(self, token_id):
        token_str = self.token_to_string[token_id]
        next_state = self.fsm.walk(self.state, token_str)
        if next_state == "error":
            raise ValueError(f"Token ID {token_id} not allowed.")
        self.state = next_state

    def is_finished(self):
        if self.fsm.can_end(self.state) and self.state != "start":
            return True
        return False
