import re

from .operations import add, mul, safe_div, safe_pow, sub

TOKEN_RE = re.compile(
    r"\s*(?:(?P<num>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)"
    r"|(?P<word>inf|nan|_)"
    r"|(?P<op>\*\*|[-+*/^()]))"
)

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


def tokenize(text, last_result):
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
            tokens.append(last_result if word == "_" else float(word))
        else:
            op = m.group("op")
            tokens.append("^" if op == "**" else op)
    return tokens


def evaluate_tokens(tokens):
    return _eval_flat(_reduce_parens(tokens))



