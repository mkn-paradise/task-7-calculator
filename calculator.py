class Intinity:
    def __init__(self, value):
        if value in {"inf", "+inf", "-inf", "nan"}
            self.value = value

    def __add__(self, other):
        if(self.value in ("inf", "+inf") and other.value == "-inf"
           or other.value in ("inf", "+inf") and self.value == "-inf"):
            self.value = "nan"
            return self

    def __sub__(self, other):
        if self.value == "nan" or other.value == "nan":
            return "nan"
        other_inverse = Infinity("-" + other.value)
        return self + other_inverse;


class Calculator:

    def __init__(self, x, y):
        self.x, self.y = x, y

    def __add__

