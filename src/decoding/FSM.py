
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
        
        if state in ["start", "sign"] and is_digit:
            if char == "0":
                return "zero"
            else:
                return "integer"
        elif state == "start" and char == "-":
            return "sign"
        elif state in ["integer", "zero"] and char == ".":
            return "decimal"
        elif state in ["zero", "integer", "decimal_digit"] and char in ["E", "e"]:
            return "exponent"
        elif state == "integer" and is_digit:
            return "integer"
        elif state in ["decimal", "decimal_digit"] and is_digit:
            return "decimal_digit"
        elif state == "exponent" and char in ["+", "-"]:
            return "exponent_sign"
        elif state in ["exponent", "exponent_sign", "exponent_digit"] and is_digit:
            return "exponent_digit"
        elif state in ["zero", "integer", "exponent_digit", "decimal_digit"] and char in ",}":
            return "end"
        elif state == "end":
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
        if state == "string" and char == "\\":
            return "escape"
        elif state == "escape" and char in "\"\\/bfnrt":
            return "string"
        elif state == "string" and char == "\"":
            return "end"
        elif state == "string" and char < " ":
            return "error"
        elif state == "string":
            return "string"
        elif state == "end" and char in ",}[] \t\n\r":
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