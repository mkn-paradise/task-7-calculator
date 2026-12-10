from .parser import evaluate_tokens, tokenize


class Calculator:
    def __init__(self):
        self.last_result = 0.0

    def evaluate(self, text):
        result = evaluate_tokens(tokenize(text, self.last_result))
        if result == 0:  # превращает -0.0 в 0.0
            result = 0.0
        self.last_result = result
        return result
