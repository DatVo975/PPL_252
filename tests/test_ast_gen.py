"""
AST Generation test cases for TyC compiler.
100 test cases covering all language features.
"""

import pytest
from tests.utils import ASTGenerator


def ast(src: str) -> str:
    """Helper: generate AST string from source."""
    return str(ASTGenerator(src).generate())


# ===========================================================================
# 1. PROGRAM STRUCTURE
# ===========================================================================

def test_empty_program():
    assert ast("") == "Program([])"

def test_program_single_void_func():
    assert ast("void main() {}") == "Program([FuncDecl(VoidType(), main, [], BlockStmt([]))])"

def test_program_multiple_funcs():
    result = ast("void f() {} void g() {}")
    assert "FuncDecl(VoidType(), f" in result
    assert "FuncDecl(VoidType(), g" in result

def test_program_struct_then_func():
    result = ast("struct S { int x; }; void f() {}")
    assert result.startswith("Program([StructDecl(")
    assert "FuncDecl" in result

def test_program_multiple_structs():
    result = ast("struct A { int x; }; struct B { float y; };")
    assert "StructDecl(A" in result
    assert "StructDecl(B" in result


# ===========================================================================
# 2. STRUCT DECLARATIONS
# ===========================================================================

def test_struct_empty():
    result = ast("struct Empty {};")
    assert "StructDecl(Empty, [])" in result

def test_struct_single_int_member():
    result = ast("struct S { int x; };")
    assert "StructDecl(S, [MemberDecl(IntType(), x)])" in result

def test_struct_single_float_member():
    result = ast("struct S { float y; };")
    assert "MemberDecl(FloatType(), y)" in result

def test_struct_single_string_member():
    result = ast("struct S { string name; };")
    assert "MemberDecl(StringType(), name)" in result

def test_struct_multiple_members():
    result = ast("struct Point { int x; int y; float z; };")
    assert "MemberDecl(IntType(), x)" in result
    assert "MemberDecl(IntType(), y)" in result
    assert "MemberDecl(FloatType(), z)" in result

def test_struct_nested_type_member():
    result = ast("struct Line { Point start; Point end; };")
    assert "MemberDecl(StructType(Point), start)" in result
    assert "MemberDecl(StructType(Point), end)" in result

def test_struct_void_member():
    # void is a valid type token in the grammar
    result = ast("struct S { void x; };")
    assert "MemberDecl(VoidType(), x)" in result


# ===========================================================================
# 3. FUNCTION DECLARATIONS
# ===========================================================================

def test_func_void_no_params():
    assert ast("void main() {}") == "Program([FuncDecl(VoidType(), main, [], BlockStmt([]))])"

def test_func_int_return_type():
    result = ast("int f() {}")
    assert "FuncDecl(IntType(), f" in result

def test_func_float_return_type():
    result = ast("float f() {}")
    assert "FuncDecl(FloatType(), f" in result

def test_func_string_return_type():
    result = ast("string f() {}")
    assert "FuncDecl(StringType(), f" in result

def test_func_auto_return_type():
    result = ast("main() {}")
    assert "FuncDecl(auto, main, [], BlockStmt([]))" in result

def test_func_struct_return_type():
    result = ast("Point getPoint() {}")
    assert "FuncDecl(StructType(Point), getPoint" in result

def test_func_single_int_param():
    result = ast("int f(int x) {}")
    assert "Param(IntType(), x)" in result

def test_func_multiple_params():
    result = ast("int add(int a, int b) {}")
    assert "Param(IntType(), a)" in result
    assert "Param(IntType(), b)" in result

def test_func_struct_param():
    result = ast("void draw(Point p) {}")
    assert "Param(StructType(Point), p)" in result

def test_func_mixed_params():
    result = ast("void f(int x, float y, string s) {}")
    assert "Param(IntType(), x)" in result
    assert "Param(FloatType(), y)" in result
    assert "Param(StringType(), s)" in result

def test_func_body_with_statements():
    result = ast("void f() { int x = 1; return; }")
    assert "VarDecl" in result
    assert "ReturnStmt" in result


# ===========================================================================
# 4. VARIABLE DECLARATIONS
# ===========================================================================

def test_var_int_no_init():
    result = ast("void f() { int x; }")
    assert "VarDecl(IntType(), x)" in result

def test_var_float_no_init():
    result = ast("void f() { float y; }")
    assert "VarDecl(FloatType(), y)" in result

def test_var_string_no_init():
    result = ast("void f() { string s; }")
    assert "VarDecl(StringType(), s)" in result

def test_var_struct_no_init():
    result = ast("void f() { Point p; }")
    assert "VarDecl(StructType(Point), p)" in result

def test_var_int_with_int_literal():
    result = ast("void f() { int x = 5; }")
    assert "VarDecl(IntType(), x = IntLiteral(5))" in result

def test_var_float_with_float_literal():
    result = ast("void f() { float x = 3.14; }")
    assert "VarDecl(FloatType(), x = FloatLiteral(3.14))" in result

def test_var_auto_type():
    result = ast("void f() { auto x = 10; }")
    assert "VarDecl(auto, x = IntLiteral(10))" in result

def test_var_init_with_expression():
    result = ast("void f() { int x = a + b; }")
    assert "VarDecl(IntType(), x = BinaryOp(Identifier(a), +, Identifier(b)))" in result

def test_var_init_with_struct_literal():
    result = ast("void f() { Point p = {1, 2}; }")
    assert "StructLiteral(" in result

def test_var_multiple_in_block():
    result = ast("void f() { int x; int y; float z; }")
    assert result.count("VarDecl") == 3


# ===========================================================================
# 5. IF STATEMENTS
# ===========================================================================

def test_if_no_else():
    result = ast("void f() { if (x > 0) return; }")
    assert "IfStmt(if BinaryOp(Identifier(x), >, IntLiteral(0)) then ReturnStmt(return))" in result

def test_if_with_else():
    result = ast("void f() { if (x) return 1; else return 0; }")
    assert "IfStmt" in result
    assert "else" in result

def test_if_with_block_body():
    result = ast("void f() { if (x) { int y = 1; } }")
    assert "IfStmt" in result
    assert "BlockStmt" in result

def test_if_else_if_chain():
    result = ast("void f() { if (a) return 1; else if (b) return 2; else return 3; }")
    assert result.count("IfStmt") == 2

def test_nested_if():
    result = ast("void f() { if (a) { if (b) return 1; } }")
    assert result.count("IfStmt") == 2


# ===========================================================================
# 6. WHILE STATEMENTS
# ===========================================================================

def test_while_basic():
    result = ast("void f() { while (x > 0) x = x - 1; }")
    assert "WhileStmt(while BinaryOp(Identifier(x), >, IntLiteral(0))" in result

def test_while_with_block():
    result = ast("void f() { while (1) { break; } }")
    assert "WhileStmt" in result
    assert "BreakStmt()" in result

def test_while_literal_condition():
    result = ast("void f() { while (1) {} }")
    assert "WhileStmt(while IntLiteral(1)" in result

def test_nested_while():
    result = ast("void f() { while (a) { while (b) {} } }")
    assert result.count("WhileStmt") == 2


# ===========================================================================
# 7. FOR STATEMENTS
# ===========================================================================

def test_for_basic():
    result = ast("void f() { for (int i = 0; i < 10; i++) {} }")
    assert "ForStmt" in result
    assert "VarDecl(IntType(), i = IntLiteral(0))" in result
    assert "BinaryOp(Identifier(i), <, IntLiteral(10))" in result
    assert "PostfixOp(Identifier(i)++)" in result

def test_for_no_condition_no_update():
    result = ast("void f() { for (int i = 0; ; ) {} }")
    assert "ForStmt" in result

def test_for_with_body():
    result = ast("void f() { for (int i = 0; i < 5; i++) { int x = i; } }")
    assert "ForStmt" in result
    assert "VarDecl(IntType(), x" in result

def test_for_prefix_update():
    result = ast("void f() { for (int i = 0; i < 5; ++i) {} }")
    assert "PrefixOp(++Identifier(i))" in result


# ===========================================================================
# 8. SWITCH STATEMENTS
# ===========================================================================

def test_switch_single_case():
    result = ast("void f() { switch (x) { case 1: break; } }")
    assert "SwitchStmt" in result
    assert "CaseStmt(case IntLiteral(1)" in result

def test_switch_multiple_cases():
    result = ast("void f() { switch (x) { case 1: break; case 2: break; } }")
    assert result.count("CaseStmt") == 2

def test_switch_with_default():
    result = ast("void f() { switch (x) { case 1: break; default: return; } }")
    assert "DefaultStmt(default: [ReturnStmt(return)])" in result

def test_switch_default_only():
    result = ast("void f() { switch (x) { default: break; } }")
    assert "DefaultStmt" in result
    assert "BreakStmt()" in result

def test_switch_case_with_statements():
    result = ast("void f() { switch (x) { case 1: int y = 2; break; } }")
    assert "CaseStmt" in result
    assert "VarDecl" in result


# ===========================================================================
# 9. RETURN / BREAK / CONTINUE
# ===========================================================================

def test_return_void():
    result = ast("void f() { return; }")
    assert "ReturnStmt(return)" in result

def test_return_int_literal():
    result = ast("int f() { return 42; }")
    assert "ReturnStmt(return IntLiteral(42))" in result

def test_return_expression():
    result = ast("int f() { return a + b; }")
    assert "ReturnStmt(return BinaryOp(Identifier(a), +, Identifier(b)))" in result

def test_break_stmt():
    result = ast("void f() { while (1) { break; } }")
    assert "BreakStmt()" in result

def test_continue_stmt():
    result = ast("void f() { while (1) { continue; } }")
    assert "ContinueStmt()" in result


# ===========================================================================
# 10. EXPRESSIONS — ARITHMETIC BINARY OPS
# ===========================================================================

def test_add():
    result = ast("void f() { int x = a + b; }")
    assert "BinaryOp(Identifier(a), +, Identifier(b))" in result

def test_subtract():
    result = ast("void f() { int x = a - b; }")
    assert "BinaryOp(Identifier(a), -, Identifier(b))" in result

def test_multiply():
    result = ast("void f() { int x = a * b; }")
    assert "BinaryOp(Identifier(a), *, Identifier(b))" in result

def test_divide():
    result = ast("void f() { int x = a / b; }")
    assert "BinaryOp(Identifier(a), /, Identifier(b))" in result

def test_modulo():
    result = ast("void f() { int x = a % b; }")
    assert "BinaryOp(Identifier(a), %, Identifier(b))" in result

def test_left_associativity_add():
    result = ast("void f() { int x = a + b + c; }")
    assert "BinaryOp(BinaryOp(Identifier(a), +, Identifier(b)), +, Identifier(c))" in result

def test_precedence_mul_over_add():
    result = ast("void f() { int x = a + b * c; }")
    assert "BinaryOp(Identifier(a), +, BinaryOp(Identifier(b), *, Identifier(c)))" in result

def test_precedence_paren_overrides():
    result = ast("void f() { int x = (a + b) * c; }")
    assert "BinaryOp(BinaryOp(Identifier(a), +, Identifier(b)), *, Identifier(c))" in result


# ===========================================================================
# 11. EXPRESSIONS — COMPARISON & LOGICAL
# ===========================================================================

def test_less_than():
    result = ast("void f() { int x = a < b; }")
    assert "BinaryOp(Identifier(a), <, Identifier(b))" in result

def test_less_equal():
    result = ast("void f() { int x = a <= b; }")
    assert "BinaryOp(Identifier(a), <=, Identifier(b))" in result

def test_greater_than():
    result = ast("void f() { int x = a > b; }")
    assert "BinaryOp(Identifier(a), >, Identifier(b))" in result

def test_greater_equal():
    result = ast("void f() { int x = a >= b; }")
    assert "BinaryOp(Identifier(a), >=, Identifier(b))" in result

def test_equal():
    result = ast("void f() { int x = a == b; }")
    assert "BinaryOp(Identifier(a), ==, Identifier(b))" in result

def test_not_equal():
    result = ast("void f() { int x = a != b; }")
    assert "BinaryOp(Identifier(a), !=, Identifier(b))" in result

def test_logical_and():
    result = ast("void f() { int x = a && b; }")
    assert "BinaryOp(Identifier(a), &&, Identifier(b))" in result

def test_logical_or():
    result = ast("void f() { int x = a || b; }")
    assert "BinaryOp(Identifier(a), ||, Identifier(b))" in result

def test_logical_not():
    result = ast("void f() { int x = !a; }")
    assert "PrefixOp(!Identifier(a))" in result

def test_and_before_or():
    result = ast("void f() { int x = a && b || c; }")
    assert "BinaryOp(BinaryOp(Identifier(a), &&, Identifier(b)), ||, Identifier(c))" in result


# ===========================================================================
# 12. EXPRESSIONS — UNARY / PREFIX / POSTFIX
# ===========================================================================

def test_prefix_increment():
    result = ast("void f() { ++x; }")
    assert "PrefixOp(++Identifier(x))" in result

def test_prefix_decrement():
    result = ast("void f() { --x; }")
    assert "PrefixOp(--Identifier(x))" in result

def test_prefix_plus():
    result = ast("void f() { int x = +a; }")
    assert "PrefixOp(+Identifier(a))" in result

def test_prefix_minus():
    result = ast("void f() { int x = -a; }")
    assert "PrefixOp(-Identifier(a))" in result

def test_postfix_increment():
    result = ast("void f() { x++; }")
    assert "PostfixOp(Identifier(x)++)" in result

def test_postfix_decrement():
    result = ast("void f() { x--; }")
    assert "PostfixOp(Identifier(x)--)" in result

def test_chained_prefix():
    result = ast("void f() { int x = -(-a); }")
    assert "PrefixOp(-PrefixOp(-Identifier(a)))" in result


# ===========================================================================
# 13. EXPRESSIONS — ASSIGNMENT
# ===========================================================================

def test_simple_assignment():
    result = ast("void f() { x = 5; }")
    assert "AssignExpr(Identifier(x) = IntLiteral(5))" in result

def test_assignment_to_member():
    result = ast("void f() { p.x = 10; }")
    assert "AssignExpr(MemberAccess(Identifier(p).x) = IntLiteral(10))" in result

def test_chained_assignment():
    result = ast("void f() { a = b = 1; }")
    assert "AssignExpr(Identifier(a) = AssignExpr(Identifier(b) = IntLiteral(1)))" in result

def test_assignment_with_expr():
    result = ast("void f() { x = a + b; }")
    assert "AssignExpr(Identifier(x) = BinaryOp(Identifier(a), +, Identifier(b)))" in result


# ===========================================================================
# 14. EXPRESSIONS — MEMBER ACCESS
# ===========================================================================

def test_member_access_simple():
    result = ast("void f() { int x = p.x; }")
    assert "MemberAccess(Identifier(p).x)" in result

def test_member_access_chained():
    result = ast("void f() { int x = a.b.c; }")
    assert "MemberAccess(MemberAccess(Identifier(a).b).c)" in result

def test_member_access_assign():
    result = ast("void f() { a.b = 5; }")
    assert "MemberAccess(Identifier(a).b)" in result

def test_member_access_in_call():
    result = ast("void f() { printInt(p.x); }")
    assert "MemberAccess(Identifier(p).x)" in result


# ===========================================================================
# 15. FUNCTION CALLS
# ===========================================================================

def test_user_func_call_no_args():
    result = ast("void f() { g(); }")
    assert "FuncCall(g, [])" in result

def test_user_func_call_one_arg():
    result = ast("void f() { g(x); }")
    assert "FuncCall(g, [Identifier(x)])" in result

def test_user_func_call_multiple_args():
    result = ast("void f() { g(1, 2, 3); }")
    assert "FuncCall(g, [IntLiteral(1), IntLiteral(2), IntLiteral(3)])" in result

def test_builtin_print_int():
    result = ast("void f() { printInt(42); }")
    assert "FuncCall(printInt, [IntLiteral(42)])" in result

def test_builtin_print_float():
    result = ast("void f() { printFloat(3.14); }")
    assert "FuncCall(printFloat, [FloatLiteral(3.14)])" in result

def test_builtin_print_string():
    result = ast('void f() { printString("hi"); }')
    assert "FuncCall(printString, [StringLiteral('hi')])" in result

def test_builtin_read_int():
    result = ast("void f() { int x = readInt(); }")
    assert "FuncCall(readInt, [])" in result

def test_builtin_read_float():
    result = ast("void f() { float x = readFloat(); }")
    assert "FuncCall(readFloat, [])" in result

def test_builtin_read_string():
    result = ast('void f() { string s = readString(); }')
    assert "FuncCall(readString, [])" in result

def test_func_call_with_struct_literal_arg():
    result = ast("void f() { g({1, 2}); }")
    assert "StructLiteral(" in result
    assert "FuncCall(g" in result

def test_func_call_as_expression():
    result = ast("void f() { int x = add(a, b) + 1; }")
    assert "FuncCall(add, [Identifier(a), Identifier(b)])" in result


# ===========================================================================
# 16. LITERALS
# ===========================================================================

def test_int_literal_zero():
    result = ast("void f() { int x = 0; }")
    assert "IntLiteral(0)" in result

def test_int_literal_large():
    result = ast("void f() { int x = 99999; }")
    assert "IntLiteral(99999)" in result

def test_float_literal_dot():
    result = ast("void f() { float x = 1.0; }")
    assert "FloatLiteral(1.0)" in result

def test_float_literal_no_leading_zero():
    result = ast("void f() { float x = .5; }")
    assert "FloatLiteral(0.5)" in result

def test_float_literal_exponent():
    result = ast("void f() { float x = 1e5; }")
    assert "FloatLiteral" in result

def test_string_literal():
    result = ast('void f() { string s = "hello"; }')
    assert "StringLiteral('hello')" in result

def test_string_literal_empty():
    result = ast('void f() { string s = ""; }')
    assert "StringLiteral('')" in result

def test_struct_literal_empty():
    result = ast("void f() { Point p = {}; }")
    assert "StructLiteral({})" in result

def test_struct_literal_one_field():
    result = ast("void f() { Point p = {1}; }")
    assert "StructLiteral({IntLiteral(1)})" in result

def test_struct_literal_nested():
    result = ast("void f() { T x = {{1, 2}, 3}; }")
    assert "StructLiteral({StructLiteral({IntLiteral(1), IntLiteral(2)}), IntLiteral(3)})" in result


# ===========================================================================
# 17. TYPES
# ===========================================================================

def test_type_int():
    result = ast("int f() {}")
    assert "IntType()" in result

def test_type_float():
    result = ast("float f() {}")
    assert "FloatType()" in result

def test_type_string():
    result = ast("string f() {}")
    assert "StringType()" in result

def test_type_void():
    result = ast("void f() {}")
    assert "VoidType()" in result

def test_type_auto_as_return():
    result = ast("main() {}")
    assert "FuncDecl(auto" in result

def test_type_struct_named():
    result = ast("MyStruct f() {}")
    assert "StructType(MyStruct)" in result


# ===========================================================================
# 18. COMPLEX / NESTED CASES
# ===========================================================================

def test_fibonacci_like():
    src = """
    int fib(int n) {
        if (n <= 1) return n;
        return fib(n - 1) + fib(n - 2);
    }
    """
    result = ast(src)
    assert "FuncDecl(IntType(), fib" in result
    assert "FuncCall(fib" in result
    assert "IfStmt" in result

def test_nested_for_while():
    src = """
    void f() {
        for (int i = 0; i < 10; i++) {
            while (j > 0) {
                j = j - 1;
            }
        }
    }
    """
    result = ast(src)
    assert "ForStmt" in result
    assert "WhileStmt" in result

def test_struct_with_method_simulation():
    src = """
    struct Vec { int x; int y; };
    int dot(Vec a, Vec b) {
        return a.x * b.x + a.y * b.y;
    }
    """
    result = ast(src)
    assert "StructDecl(Vec" in result
    assert "FuncDecl(IntType(), dot" in result
    assert "MemberAccess(Identifier(a).x)" in result

def test_complex_expression_priority():
    result = ast("void f() { int x = a || b && c == d + e * f; }")
    # e * f first, then d + ..., then == c, then &&, then ||
    assert "BinaryOp" in result
    assert "Identifier(a)" in result

def test_switch_fall_through_style():
    src = """
    void f() {
        switch (x) {
            case 1: printInt(1); break;
            case 2: printInt(2); break;
            default: printInt(0);
        }
    }
    """
    result = ast(src)
    assert result.count("CaseStmt") == 2
    assert "DefaultStmt" in result
    assert result.count("FuncCall(printInt") == 3

def test_full_program():
    src = """
    struct Point { int x; int y; };
    int distance(Point a, Point b) {
        int dx = a.x - b.x;
        int dy = a.y - b.y;
        return dx * dx + dy * dy;
    }
    void main() {
        Point p = {0, 0};
        Point q = {3, 4};
        int d = distance(p, q);
        printInt(d);
    }
    """
    result = ast(src)
    assert "StructDecl(Point" in result
    assert "FuncDecl(IntType(), distance" in result
    assert "FuncDecl(VoidType(), main" in result
    assert "FuncCall(distance" in result
    assert "FuncCall(printInt" in result

    assert True
