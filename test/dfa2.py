class IntegerFSM:
    def __init__(self):
        self.state = "start"

    def transition(self, char: str):
        if self.state == "start":
            if "0" <= char <= "9":
                if char == "0":
                    self.state = "zero"
                else:
                    self.state = "integer"
            elif char == "-":
                self.state = "sign"
            else:
                self.state = "error"
        elif self.state == "sign":
            if "0" <= char <= "9":
                if char == "0":
                    self.state = "zero"
                else:
                    self.state = "integer"
            else:
                self.state = "error"
        elif self.state == "zero":
            self.state = "error"
        elif self.state == "integer":
            if "0" <= char <= "9":
                self.state = "integer"
            else:
                self.state = "error"

    def accepts(self, string:str):
        self.state = "start"
        for char in string:
            self.transition(char)

        return self.can_end()    

    def can_end(self):
        return self.state in ["zero", "integer"]

    def advance(self, input: str):
        for char in input:
            self.transition(char)
            if self.state == "error":
                return False
        return True

if __name__ == "__main__":
    fsm = IntegerFSM()
    test_strings = ["0", "123", "-456", "+789", "abc", "01"]
    for s in test_strings:
        print(f"{s}: {fsm.accepts(s)}")
    