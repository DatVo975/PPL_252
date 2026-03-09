"""Parser test cases for TyC compiler.

This suite tests 100 parser cases covering all TyC language constructs:
- Struct declarations
- Function declarations (various signatures)
- Variable declarations (primitive, struct, auto)
- Statements (if/else, while, for, switch-case, return, break, continue)
- Expressions (operators, precedence, function calls, member access)
- Error cases

The Parser wrapper returns "success" if parsing succeeds, or an error message if it fails.
"""

from __future__ import annotations

import pytest

from tests.utils import Parser


# Valid parser test cases (source_code, expected_result)
VALID_CASES: list[tuple[str, str, str]] = []

# Error parser test cases (source_code, description, should contain error substring)
ERROR_CASES: list[tuple[str, str]] = []

# ===== 1. Struct Declarations =====
VALID_CASES += [
    ("struct_empty", "struct Point { };", "success"),
    ("struct_one_member", "struct Point { int x; };", "success"),
    ("struct_multi_members", "struct Point { int x; int y; };", "success"),
    ("struct_mixed_types", "struct Data { int id; float value; string name; };", "success"),
    ("struct_nested_type", "struct Node { int data; Node next; };", "success"),
]

# ===== 2. Function Declarations - Basic =====
VALID_CASES += [
    ("func_void_no_params", "void main() { }", "success"),
    ("func_int_no_params", "int getValue() { return 0; }", "success"),
    ("func_float_no_params", "float getPI() { return 3.14; }", "success"),
    ("func_string_no_params", "string getName() { return \"test\"; }", "success"),
    ("func_one_param", "int add(int x) { return x; }", "success"),
    ("func_multi_params", "int add(int x, int y) { return x; }", "success"),
    ("func_struct_return", "Point getPoint() { return p; }", "success"),
    ("func_struct_param", "void setPoint(Point p) { }", "success"),
]

# ===== 3. Variable Declarations =====
VALID_CASES += [
    ("var_int", "void main() { int x; }", "success"),
    ("var_int_init", "void main() { int x = 10; }", "success"),
    ("var_float", "void main() { float y = 3.14; }", "success"),
    ("var_string", "void main() { string s = \"hello\"; }", "success"),
    ("var_auto", "void main() { auto x = 5; }", "success"),
    ("var_auto_no_init", "void main() { auto x; }", "success"),
    ("var_struct", "void main() { Point p; }", "success"),
    ("var_multiple", "void main() { int x; int y; }", "success"),
]

# ===== 4. If/Else Statements =====
VALID_CASES += [
    ("if_simple", "void main() { if (x) return; }", "success"),
    ("if_block", "void main() { if (x) { return; } }", "success"),
    ("if_else", "void main() { if (x) return; else return; }", "success"),
    ("if_else_block", "void main() { if (x) { } else { } }", "success"),
    ("if_nested", "void main() { if (x) if (y) return; }", "success"),
    ("if_relational", "void main() { if (x < 5) return; }", "success"),
    ("if_logical_and", "void main() { if (x && y) return; }", "success"),
    ("if_logical_or", "void main() { if (x || y) return; }", "success"),
]

# ===== 5. While Statements =====
VALID_CASES += [
    ("while_simple", "void main() { while (x) return; }", "success"),
    ("while_block", "void main() { while (x) { } }", "success"),
    ("while_nested", "void main() { while (x) while (y) return; }", "success"),
]

# ===== 6. For Statements =====
VALID_CASES += [
    ("for_full", "void main() { for (int i = 0; i < 10; ++i) { } }", "success"),
    ("for_no_update", "void main() { for (int i = 0; i < 10; ) { } }", "success"),
    ("for_no_condition", "void main() { for (int i = 0; ; ++i) { } }", "success"),
    ("for_minimal", "void main() { for (int i = 0; ; ) { } }", "success"),
]

# ===== 7. Switch Statements =====
VALID_CASES += [
    ("switch_one_case", "void main() { switch (x) { case 1: break; } }", "success"),
    ("switch_multi_case", "void main() { switch (x) { case 1: break; case 2: break; } }", "success"),
    ("switch_default", "void main() { switch (x) { default: break; } }", "success"),
    ("switch_case_default", "void main() { switch (x) { case 1: break; default: break; } }", "success"),
    ("switch_neg_case", "void main() { switch (x) { case -1: break; } }", "success"),
    ("switch_pos_case", "void main() { switch (x) { case +5: break; } }", "success"),
]

# ===== 8. Break/Continue/Return =====
VALID_CASES += [
    ("break_stmt", "void main() { while (x) break; }", "success"),
    ("continue_stmt", "void main() { while (x) continue; }", "success"),
    ("return_void", "void main() { return; }", "success"),
    ("return_value", "int main() { return 5; }", "success"),
    ("return_expr", "int main() { return x + 1; }", "success"),
]

# ===== 9. Expressions - Arithmetic =====
VALID_CASES += [
    ("expr_add", "void main() { x = a + b; }", "success"),
    ("expr_sub", "void main() { x = a - b; }", "success"),
    ("expr_mul", "void main() { x = a * b; }", "success"),
    ("expr_div", "void main() { x = a / b; }", "success"),
    ("expr_mod", "void main() { x = a % b; }", "success"),
    ("expr_precedence", "void main() { x = a + b * c; }", "success"),
    ("expr_parens", "void main() { x = (a + b) * c; }", "success"),
]

# ===== 10. Expressions - Relational =====
VALID_CASES += [
    ("expr_lt", "void main() { x = a < b; }", "success"),
    ("expr_lte", "void main() { x = a <= b; }", "success"),
    ("expr_gt", "void main() { x = a > b; }", "success"),
    ("expr_gte", "void main() { x = a >= b; }", "success"),
    ("expr_eq", "void main() { x = a == b; }", "success"),
    ("expr_neq", "void main() { x = a != b; }", "success"),
]

# ===== 11. Expressions - Logical =====
VALID_CASES += [
    ("expr_and", "void main() { x = a && b; }", "success"),
    ("expr_or", "void main() { x = a || b; }", "success"),
    ("expr_not", "void main() { x = !a; }", "success"),
    ("expr_complex_logic", "void main() { x = a && b || c; }", "success"),
]

# ===== 12. Expressions - Unary =====
VALID_CASES += [
    ("expr_neg", "void main() { x = -a; }", "success"),
    ("expr_pos", "void main() { x = +a; }", "success"),
    ("expr_pre_inc", "void main() { x = ++a; }", "success"),
    ("expr_pre_dec", "void main() { x = --a; }", "success"),
    ("expr_post_inc", "void main() { x = a++; }", "success"),
    ("expr_post_dec", "void main() { x = a--; }", "success"),
]

# ===== 13. Function Calls =====
VALID_CASES += [
    ("call_no_args", "void main() { foo(); }", "success"),
    ("call_one_arg", "void main() { foo(x); }", "success"),
    ("call_multi_args", "void main() { foo(x, y, z); }", "success"),
    ("call_nested", "void main() { foo(bar(x)); }", "success"),
    ("call_in_expr", "void main() { x = foo() + bar(); }", "success"),
]

# ===== 14. Member Access =====
VALID_CASES += [
    ("member_simple", "void main() { x = p.x; }", "success"),
    ("member_chain", "void main() { x = p.q.r; }", "success"),
    ("member_assign", "void main() { p.x = 5; }", "success"),
    ("member_call", "void main() { p.x = foo(); }", "success"),
]

# ===== 15. Mixed Programs =====
VALID_CASES += [
    ("prog_empty", "", "success"),
    ("prog_only_struct", "struct P { int x; };", "success"),
    ("prog_struct_func", "struct P { int x; }; void main() { }", "success"),
    ("prog_multi_funcs", "int f() { return 0; } void main() { }", "success"),
    ("prog_complex", """
        struct Point { int x; int y; };
        int add(int a, int b) { return a + b; }
        void main() {
            Point p;
            p.x = 10;
            p.y = 20;
            int sum = add(p.x, p.y);
        }
    """, "success"),
    ("prog_comments", "// comment\\nvoid main() { /* block */ }", "success"),
    ("prog_multi_structs", "struct A { int x; }; struct B { int y; }; void main() { }", "success"),
    ("prog_all_types", "void main() { int i; float f; string s; auto a; }", "success"),
    ("assignment_chain", "void main() { x = y = z; }", "success"),
    ("expr_all_ops", "void main() { x = a + b - c * d / e % f; }", "success"),
    ("nested_blocks", "void main() { { { int x; } } }", "success"),
]

# ===== 16. Error Cases =====
ERROR_CASES += [
    ("err_no_semicolon", "void main() { int x }"),
    ("err_missing_brace", "void main() { int x;"),
    ("err_missing_paren", "void main( { }"),
    ("err_incomplete_if", "void main() { if }"),
    ("err_incomplete_while", "void main() { while }"),
    ("err_incomplete_for", "void main() { for }"),
    ("err_bad_case", "void main() { switch(x) { case: break; } }"),
    ("err_missing_colon", "void main() { switch(x) { case 1 break; } }"),
    ("err_missing_struct_semicolon", "struct P { int x; }"),
    ("err_missing_return_semicolon", "void main() { return }"),
]


@pytest.mark.parametrize(
    "name,source,expected",
    VALID_CASES,
    ids=[c[0] for c in VALID_CASES],
)
def test_parser_valid(name: str, source: str, expected: str):
    parser = Parser(source)
    result = parser.parse()
    assert result == expected, f"Expected '{expected}' but got '{result}'"


@pytest.mark.parametrize(
    "name,source",
    ERROR_CASES,
    ids=[c[0] for c in ERROR_CASES],
)
def test_parser_errors(name: str, source: str):
    parser = Parser(source)
    result = parser.parse()
    assert result != "success", f"Expected parsing to fail but got success"


def test_parser_case_count_is_100():
    # Ensure we have exactly 100 test cases covering all major TyC constructs
    total = len(VALID_CASES) + len(ERROR_CASES)
    assert total == 100, f"Expected exactly 100 test cases, got {total}"
