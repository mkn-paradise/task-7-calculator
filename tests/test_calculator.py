import math
import pytest
from calculator_task import Calculator


def test_simple():
    c = Calculator()
    assert c.evaluate("2 + 3") == 5
    assert c.evaluate("10 - 4") == 6
    assert c.evaluate("6 * 7") == 42
    assert c.evaluate("7 / 2") == 3.5
    assert c.evaluate("2 ^ 10") == 1024


def test_priority():
    c = Calculator()
    assert c.evaluate("2 + 3 * 4") == 14
    assert c.evaluate("(2 + 3) * 4") == 20
    assert c.evaluate("10 * (2 + (3 - 1)) ^ 2") == 160
    assert c.evaluate("10 - 3 - 2") == 5
    assert c.evaluate("8 / 4 / 2") == 1
    assert c.evaluate("2 ^ 3 ^ 2") == 512


def test_minus():
    c = Calculator()
    assert c.evaluate("-5") == -5
    assert c.evaluate("--5") == 5
    assert c.evaluate("3 - -5") == 8
    assert c.evaluate("-2 ^ 2") == -4
    assert c.evaluate("(-2) ^ 2") == 4
    assert c.evaluate("2 ^ -2") == 0.25


def test_prev():
    c = Calculator()
    c.evaluate("2 + 3")
    assert c.evaluate("_ * 2") == 10


def test_inf():
    c = Calculator()
    assert c.evaluate("inf") == math.inf
    assert c.evaluate("-inf") == -math.inf
    assert c.evaluate("inf + 1") == math.inf
    assert c.evaluate("inf * -inf") == -math.inf
    assert c.evaluate("1 / inf") == 0
    assert c.evaluate("inf ^ inf") == math.inf


def test_zero_div():
    c = Calculator()
    assert c.evaluate("1 / 0") == math.inf
    assert c.evaluate("-1 / 0") == -math.inf
    assert c.evaluate("0 ^ -1") == math.inf
    assert math.isnan(c.evaluate("0 / 0"))


def test_nan():
    c = Calculator()
    for s in ["nan", "nan + 1", "inf - inf", "inf * 0", "inf / inf",
              "0 ^ 0", "inf ^ 0", "1 ^ inf", "(-8) ^ 0.5"]:
        assert math.isnan(c.evaluate(s)), s


def test_minus_zero():
    c = Calculator()
    r = c.evaluate("-1 * 0")
    assert r == 0
    assert math.copysign(1, r) == 1


def test_errors():
    c = Calculator()
    for s in ["", "2 3", "(2 + 3", "2 + 3)", "2 +", "* 3", "2 $ 3"]:
        with pytest.raises(SyntaxError):
            c.evaluate(s)
