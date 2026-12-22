# basic-calculator-parser

Arithmetic expression evaluator, built entirely from scratch via
recursive descent: integers, `+ - * /`, parentheses, unary signs,
and arbitrary whitespace, with one recursive function per
precedence level.

## Decisions worth knowing

- **A genuine bug was found and fixed during development**: the
  first implementation used a shunting-yard approach with unary
  minus rewritten as "insert an implicit `0` before it" (so `-5`
  became `0 - 5`). This breaks whenever a unary sign follows
  another operator - `3*-2` was incorrectly rewritten as
  `3*0-2`, which evaluates left-to-right by precedence to
  `(3*0)-2 = -2` instead of the correct `3*(-2) = -6`, because the
  implicit `0` insertion doesn't make the multiplication bind to
  the signed value. The fix was switching to recursive descent,
  where `_factor` handles unary sign directly as "apply the sign
  to the very next factor," so it always binds tighter than any
  binary operator regardless of what precedes it.
- **One recursive function per precedence level** - `_expression`
  (loosest: `+`/`-`), `_term` (`*`/`/`), `_factor` (tightest: a
  number, a parenthesized group, or a unary sign) - is what makes
  correct operator precedence and unary-sign binding fall out
  naturally from the grammar structure, with no explicit
  precedence table needed.
- **Division truncates toward zero**, not Python's own floor-
  toward-negative-infinity `//` - `-7/2` is `-3`, not `-4` - which
  matches how most calculators and C-family languages define
  integer division.

## Usage

```python
from basic_calculator_parser import evaluate

evaluate("(1+(4+5+2)-3)+(6+8)")  # 23
evaluate("3*-2")                 # -6
evaluate("-7/2")                 # -3
```

## Tests

`pytest` (15 tests) plus an end-to-end demo: a budgeting-formula
scenario, the unary-minus-after-operator regression case, nested
parentheses, truncating division, validation, and 300 randomly
generated nested expressions matched against Python's own
`ast`-based evaluation (with truncating division substituted).

- `test_unary_minus_binds_tighter_than_the_preceding_operator` is
  the regression test for the real bug found above, and is also
  documented directly in the demo output.
- `test_many_random_nested_expressions_match_python_semantics` is
  the strongest available correctness check - confirming the
  recursive-descent parser's behavior matches a reference
  evaluator across many combinations of nesting and operators.

## Known limitations

- Only integers are supported, not decimal numbers.
- Exponentiation and modulo are not supported, only `+ - * /`.
