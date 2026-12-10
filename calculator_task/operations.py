import math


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

