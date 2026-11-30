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

    

                
if __name__ == "__main__":
    fsm = IntegerFSM()
    test_strings = ["0", "123", "-456", "+789", "abc", "01"]
    for s in test_strings:
        print(f"{s}: {fsm.accept(s)}")

    numberFSM = NumberFSM()
    test_strings = ["0.001", "123.45", "-0.99", "1.", ".5", "abc", "1.2.3", "1e-10", "1e+10", "1e10"]
    for s in test_strings:
        print(f"{s}: {numberFSM.accept(s)}")