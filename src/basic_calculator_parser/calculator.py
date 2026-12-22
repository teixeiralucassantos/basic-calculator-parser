"""Arithmetic expression evaluator, built from scratch via
recursive descent: tokenizes a string expression containing
integers, +, -, *, /, parentheses, unary signs, and whitespace,
then evaluates it with one recursive function per precedence
level, from loosest (addition/subtraction) to tightest (unary
sign and parenthesized groups)."""

from __future__ import annotations

__all__ = ["evaluate", "CalculatorError"]


class CalculatorError(ValueError):
    pass


def _tokenize(expression: str) -> list[str]:
    """Splits `expression` into a flat list of tokens: integers
    (as strings of digits), the operators `+ - * /`, and
    parentheses. Whitespace is skipped entirely.
    """
    tokens: list[str] = []
    i = 0
    n = len(expression)
    while i < n:
        ch = expression[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit():
            start = i
            while i < n and expression[i].isdigit():
                i += 1
            tokens.append(expression[start:i])
        elif ch in "+-*/()":
            tokens.append(ch)
            i += 1
        else:
            raise CalculatorError(f"unexpected character {ch!r} at position {i}")
    return tokens


def _truncating_divide(left: int, right: int) -> int:
    """Integer division that truncates toward zero - standard
    calculator semantics - rather than Python's own `//`, which
    floors toward negative infinity and would give `-7 // 2 == -4`
    instead of the `-3` a calculator produces.
    """
    if right == 0:
        raise CalculatorError("division by zero")
    quotient = abs(left) // abs(right)
    return -quotient if (left < 0) != (right < 0) else quotient


class _Parser:
    """Recursive-descent parser, one method per precedence level
    (loosest to tightest): `_expression` handles + and -,
    `_term` handles * and /, and `_factor` handles a number, a
    parenthesized sub-expression, or a unary sign applied to
    another factor - which is what lets unary minus correctly bind
    tighter than any binary operator, including one that comes
    right before it (`3 * -2` is `3 * (-2)`, not `(3 * 0) - 2`).
    """

    def __init__(self, tokens: list[str]) -> None:
        self.tokens = tokens
        self.pos = 0

    def _peek(self) -> str | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _advance(self) -> str:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse(self) -> int:
        if not self.tokens:
            raise CalculatorError("empty expression")
        value = self._expression()
        if self.pos != len(self.tokens):
            raise CalculatorError(f"unexpected token {self._peek()!r}")
        return value

    def _expression(self) -> int:
        value = self._term()
        while self._peek() in ("+", "-"):
            op = self._advance()
            rhs = self._term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def _term(self) -> int:
        value = self._factor()
        while self._peek() in ("*", "/"):
            op = self._advance()
            rhs = self._factor()
            value = value * rhs if op == "*" else _truncating_divide(value, rhs)
        return value

    def _factor(self) -> int:
        tok = self._peek()
        if tok in ("+", "-"):
            self._advance()
            value = self._factor()
            return value if tok == "+" else -value
        if tok == "(":
            self._advance()
            value = self._expression()
            if self._peek() != ")":
                raise CalculatorError("mismatched parentheses")
            self._advance()
            return value
        if tok is not None and tok.isdigit():
            self._advance()
            return int(tok)
        raise CalculatorError(f"unexpected token {tok!r}")


def evaluate(expression: str) -> int:
    """Evaluates `expression`, an arithmetic string containing
    non-negative integers, the operators `+ - * /`, parentheses,
    unary signs, and arbitrary whitespace, and returns the integer
    result. Division truncates toward zero.
    """
    tokens = _tokenize(expression)
    return _Parser(tokens).parse()
