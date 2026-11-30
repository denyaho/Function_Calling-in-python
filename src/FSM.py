class IntegerFSM:
    def __init__(self):
        self.state = "start"

    def transition(self, char: str):
        if self.state == "start":
            if char.isdigit():
                if char == "0":
                    self.state = "zero"
                else:
                    self.state = "integer"
            elif char == "-" or char == "+":
                self.state = "sign"
            else:
                self.state = "error"
        elif self.state == "sign":
            if char.isdigit():
                if char == "0":
                    self.state = "zero"
                else:
                    self.state = "integer"
            else:
                self.state = "error"

    def is_accept(self):
        return self.state in ["zero", "integer"]
    