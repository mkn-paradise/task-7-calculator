"""
Интерактивный калькулятор без eval.
Все числа это обычный float. inf, -inf и nan поддерживает сам float (IEEE 754),
а случаи, где Python бросает исключение, обрабатываются вручную.
"""

import math
import re

TOKEN_RE = re.compile(
    r"\s*(?:(?P<num>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)"
    r"|(?P<word>inf|nan|_)"
    r"|(?P<op>\*\*|[-+*/^()]))"
)


# --- операции над float ---

def _is_odd_int(x):
    return math.isfinite(x) and x.is_integer() and x % 2 == 1


def safe_div(a, b):
    if b == 0:
        if a == 0 or math.isnan(a):
            return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
    return a / b


def safe_pow(a, b):
    if math.isnan(a) or math.isnan(b):
        return math.nan
    # 0^0, inf^0, (-inf)^0
    if b == 0 and (a == 0 or math.isinf(a)):
        return math.nan
    # 1^inf, (-1)^inf, 1^-inf
    if math.isinf(b) and abs(a) == 1:
        return math.nan
    try:
        result = a ** b
    except ZeroDivisionError:  # 0 ** отрицательное
        return math.inf
    except OverflowError:  # большой результат
        return -math.inf if a < 0 and _is_odd_int(b) else math.inf
    if isinstance(result, complex):  # (-8) ** 0.5
        return math.nan
    return result

def add(a, b):
    return a + b


def sub(a, b):
    return a - b


def mul(a, b):
    return a * b


# разбор выражения

def _is_op(token):  # token is operation or (, not number
    return isinstance(token, str)


def _fold(tokens, ops):
    """Слева направо сворачивает тройки «значение оператор значение»."""
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if _is_op(t) and t in ops:
            if i == 0 or i + 1 >= len(tokens) or _is_op(tokens[i - 1]) or _is_op(tokens[i + 1]):
                raise SyntaxError(f"неверное выражение около '{t}'")
            tokens[i - 1 : i + 2] = [ops[t](tokens[i - 1], tokens[i + 1])]
        else:
            i += 1


def _eval_flat(tokens):
    """Вычисляет выражение без скобок: ^, унарный минус, * /, + -."""
    tokens = list(tokens)
    if not tokens:
        raise SyntaxError("пустое выражение")

    # степень, справа налево -- правая ассоциативность
    while True:
        carets = [i for i, t in enumerate(tokens) if _is_op(t) and t == "^"]
        if not carets:
            break
        i = carets[-1]
        if i == 0 or _is_op(tokens[i - 1]):
            raise SyntaxError("перед '^' нет операнда")
        j, negative = i + 1, False
        while j < len(tokens) and tokens[j] in ("+", "-"):
            if tokens[j] == "-":
                negative = not negative
            j += 1
        if j >= len(tokens) or _is_op(tokens[j]):
            raise SyntaxError("после '^' нет операнда")
        exponent = -tokens[j] if negative else tokens[j]
        tokens[i - 1 : j + 1] = [safe_pow(tokens[i - 1], exponent)]

    # унарные + и -: знак в начале или после другого оператора
    for i in range(len(tokens) - 1, -1, -1):
        t = tokens[i]
        if t in ("+", "-") and (i == 0 or _is_op(tokens[i - 1])):
            if i + 1 >= len(tokens) or _is_op(tokens[i + 1]):
                raise SyntaxError(f"после '{t}' нет операнда")
            if t == "-":
                tokens[i + 1] = -tokens[i + 1]
            del tokens[i]

    # умножение и деление, сложение и вычитание
    _fold(tokens, {"*": mul, "/": safe_div})
    _fold(tokens, {"+": add, "-": sub})

    if len(tokens) != 1 or _is_op(tokens[0]):
        raise SyntaxError("неверное выражение")
    return tokens[0]


def _reduce_parens(tokens):
    """Заменяет самые внутренние скобки их значением, пока скобки есть"""
    tokens = list(tokens)
    while True:
        close = next((i for i, t in enumerate(tokens) if _is_op(t) and t == ")"), None)
        if close is None:
            break
        opens = [i for i in range(close) if _is_op(tokens[i]) and tokens[i] == "("]
        if not opens:
            raise SyntaxError("лишняя ')'")
        start = opens[-1]
        tokens[start : close + 1] = [_eval_flat(tokens[start + 1 : close])]
    if any(_is_op(t) and t == "(" for t in tokens):
        raise SyntaxError("незакрытая '('")
    return tokens


class Calculator:
    def __init__(self):
        self.last_result = 0.0

    def _tokenize(self, text):
        tokens, pos = [], 0
        while text[pos:].strip():
            m = TOKEN_RE.match(text, pos)
            if m is None:
                raise SyntaxError(f"неожиданный символ: {text[pos:].strip()[0]!r}")
            pos = m.end()
            if m.group("num"):
                tokens.append(float(m.group("num")))
            elif m.group("word"):
                word = m.group("word")
                tokens.append(self.last_result if word == "_" else float(word))
            else:
                op = m.group("op")
                tokens.append("^" if op == "**" else op)
        return tokens

    def evaluate(self, text):
        tokens = _reduce_parens(self._tokenize(text))
        result = _eval_flat(tokens)
        if result == 0:      # превращает -0.0 в 0.0
            result = 0.0
        self.last_result = result
        return result


def main():
    calc = Calculator()
    while True:
        try:
            line = input("> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.strip() in ("exit", "quit"):
            break
        if not line.strip():
            continue
        try:
            print(calc.evaluate(line))
        except SyntaxError as e:
            print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()
