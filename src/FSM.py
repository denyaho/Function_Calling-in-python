class IntegerFSM:
    def __init__(self):
        self.state = "start"

    def transition(self, char: str):
        state = self.state
        is_digit = "0" <= char <= "9"

        if state in ["start", "sign"] and is_digit:
            if char == "0":
                self.state = "zero"
            else:
                self.state = "integer"
        elif state == "integer" and is_digit:
            self.state = "integer"
        elif state == "start" and char == "-":
            self.state = "sign"
        else:
            self.state = "error"
        
    def accept(self, input: str):
        self.state = "start"
        for char in input:
            self.transition(char)
        return self.can_end()
    
    def can_end(self):
        return self.state in ["zero", "integer"]

    def is_accept(self):
        return self.state in ["zero", "integer"]


class NumberFSM:
    def __init__(self):
        self.state = "start"

    def transition(self, char: str):
        state = self.state
        is_digit = "0" <= char <= "9"

        if state in ["start", "sign"] and is_digit:
            if char == "0":
                self.state = "zero"
            else:
                self.state = "integer"
        elif state == "start" and char == "-":
            self.state = "sign"
        elif state in ["integer", "zero"] and char == ".":
            self.state = "decimal"
        elif state in ["zero", "integer", "decimal_digit"] and char in ["E", "e"]:
            self.state = "exponent"
        elif state == "integer" and is_digit:
            self.state = "integer"
        elif state in ["decimal", "decimal_digit"] and is_digit:
            self.state = "decimal_digit"
        elif state == "exponent" and char in ["+", "-"]:
            self.state = "exponent_sign"
        elif state in ["exponent", "exponent_sign", "exponent_digit"] and is_digit:
            self.state = "exponent_digit"
        else:
            self.state = "error"

    def accept(self, input: str):
        self.state = "start"
        for char in input:
            self.transition(char)
        return self.can_end()
    def can_end(self):
        return self.state in ["zero", "integer", "decimal_digit", "exponent_digit"]

    