
class IntegerFSM:
    def transition(self, state: str, char: str):
        is_digit = "0" <= char <= "9"

        if state in ["start", "sign"] and is_digit:
            if char == "0":
                return "zero"
            else:
                return "integer"
        elif state == "integer" and is_digit:
            return "integer"
        elif state == "start" and char == "-":
            return "sign"
        elif state in ["zero", "integer"] and char in ",}":
            return "end"
        elif state == "end" and char in ",}":
            return "end"
        return "error"
    
    def walk(self, state: str, input: str):
        for char in input:
            state = self.transition(state, char)
            if state == "error":
                break
        return state
    # def accept(self, state: str, input: str):
    #     for char in input:
    #         state = self.transition(state, char)
    #     return self.can_end(state)
    
    # def can_end(self, state: str):
    #     return state in ["zero", "integer"]

    def can_end(self, state: str):
        return state == "end"

    # def advance(self, state: str, input: str):
    #     for char in input:
    #         state = self.transition(state, char)
    #     return self.can_end(state)

class NumberFSM:
    def transition(self, state: str, char: str):
        is_digit = "0" <= char <= "9"
        
        if state in ["start", "sign", "space"] and is_digit:
            if char == "0":
                return "zero"
            else:
                return "integer"
        if state == "start" and char == " ":
            return "space"
        if state in ["start","space"] and char == "-":
            return "sign"
        if state in ["integer", "zero"] and char == ".":
            return "decimal"
        if state in ["zero", "integer", "decimal_digit"] and char in ["E", "e"]:
            return "exponent"
        if state == "integer" and is_digit:
            return "integer"
        if state in ["decimal", "decimal_digit"] and is_digit:
            return "decimal_digit"
        if state == "exponent" and char in ["+", "-"]:
            return "exponent_sign"
        if state in ["exponent", "exponent_sign", "exponent_digit"] and is_digit:
            return "exponent_digit"
        if state in ["zero", "integer", "exponent_digit", "decimal_digit"] and char in ",}":
            return "end"
        if state == "end":
            return "end"
        return "error"

    def walk(self, state: str, input: str):
        for char in input:
            state = self.transition(state, char)
            if state == "error":
                break
        return state

    def can_end(self, state):
        return state == "end"

    # def can_end(self, state: str):
    #     return state in ["zero", "integer", "decimal_digit", "exponent_digit"]

    # def advance(self, state: str, input: str):
    #     for char in input:
    #         state = self.transition(state, char)
    #     return self.can_end(state)

class StringFSM:
    def transition(self, state: str, char: str):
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

    def walk(self, state: str, input: str):
        for char in input:
            state = self.transition(state, char)
            if state == "error":
                break
        return state

    def can_end(self, state):
        return state == "end"