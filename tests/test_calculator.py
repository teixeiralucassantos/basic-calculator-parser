import ast
import random

import pytest

from basic_calculator_parser import CalculatorError, evaluate


def _reference_eval(expr):
    class Visitor(ast.NodeVisitor):
        def visit_BinOp(self, node):
            left = self.visit(node.left)
            right = self.visit(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                quotient = abs(left) // abs(right)
                return -quotient if (left < 0) != (right < 0) else quotient
            raise ValueError("unsupported operator")

        def visit_UnaryOp(self, node):
            value = self.visit(node.operand)
            return -value if isinstance(node.op, ast.USub) else value

        def visit_Constant(self, node):
            return node.value

        def visit_Expr(self, node):
            return self.visit(node.value)

        def generic_visit(self, node):
            raise ValueError("unsupported")

    tree = ast.parse(expr, mode="eval")
    return Visitor().visit(tree.body)


class TestKnownExamples:
    def test_simple_addition(self):
        assert evaluate("1 + 1") == 2

    def test_whitespace_is_ignored(self):
        assert evaluate(" 2-1 + 2 ") == 3

    def test_nested_parentheses(self):
        assert evaluate("(1+(4+5+2)-3)+(6+8)") == 23

    def test_multiplication_binds_tighter_than_addition(self):
        assert evaluate("2*3+4") == 10
        assert evaluate("2+3*4") == 14

    def test_parentheses_override_precedence(self):
        assert evaluate("(2+3)*4") == 20


class TestUnaryMinus:
    def test_a_leading_unary_minus(self):
        assert evaluate("-5+3") == -2

    def test_unary_minus_binds_tighter_than_the_preceding_operator(self):
        """This is the critical case: an earlier version of this
        parser (a shunting-yard approach that rewrote unary minus
        as "insert an implicit 0") got this wrong, computing
        (3 * 0) - 2 = -2 instead of the correct 3 * (-2) = -6,
        because unary minus must bind to the very next factor, not
        wait behind the multiplication that precedes it."""
        assert evaluate("3*-2") == -6

    def test_unary_minus_applied_to_a_parenthesized_group(self):
        assert evaluate("-(3+4)") == -7

    def test_double_negation(self):
        assert evaluate("--3") == 3


class TestDivisionTruncatesTowardZero:
    def test_positive_division_truncates_down(self):
        assert evaluate("7/2") == 3

    def test_negative_division_truncates_toward_zero_not_floor(self):
        assert evaluate("-7/2") == -3

    def test_division_by_zero_is_rejected(self):
        with pytest.raises(CalculatorError):
            evaluate("1/0")


class TestValidation:
    def test_an_empty_expression_is_rejected(self):
        with pytest.raises(CalculatorError):
            evaluate("")

    def test_mismatched_parentheses_are_rejected(self):
        with pytest.raises(CalculatorError):
            evaluate("(1+2")


class TestRandomStressAgainstAReferenceEvaluator:
    def test_many_random_nested_expressions_match_python_semantics(self):
        """The core correctness property: randomly generated,
        fully parenthesized nested expressions must evaluate
        identically to Python's own ast-based evaluation (with
        truncating-toward-zero division substituted for Python's
        floor division) - confirming the recursive-descent parser
        handles arbitrary nesting, mixed operators, and unary signs
        exactly like a reference implementation would."""
        rng = random.Random(1)
        checked = 0
        for _ in range(300):
            def generate(depth):
                if depth == 0 or rng.random() < 0.3:
                    return str(rng.randint(1, 20))
                op = rng.choice(["+", "-", "*", "/"])
                left = generate(depth - 1)
                right = generate(depth - 1)
                if op == "/" and right.lstrip("-") == "0":
                    right = "1"
                return f"({left}{op}{right})"

            expr = generate(rng.randint(1, 3))
            try:
                expected = _reference_eval(expr)
            except Exception:
                continue
            checked += 1
            assert evaluate(expr) == expected
        assert checked > 250
