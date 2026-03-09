"""Lexer test cases for TyC compiler.

This suite uses the provided `tests.utils.Tokenizer`, which runs the generated
ANTLR lexer in `build/` and returns tokens as a comma-separated string:
    TOKEN_NAME,token_text,TOKEN_NAME,token_text,...,EOF

Notes:
- The build step (python run.py build) should run before tests.
- String literal token text is expected to be the string *content* (quotes stripped)
  if you implement the lexer actions per spec.
"""

from __future__ import annotations

import pytest

from tests.utils import Tokenizer


def _exp(*pairs: tuple[str, str]) -> str:
    parts: list[str] = []
    for token_name, token_text in pairs:
        parts.append(token_name)
        parts.append(token_text)
    parts.append("EOF")
    return ",".join(parts)


def _error_classes():
    # `run.py build` copies src/grammar/lexererr.py into build/lexererr.py
    from lexererr import ErrorToken, IllegalEscape, UncloseString

    return {
        "ErrorToken": ErrorToken,
        "IllegalEscape": IllegalEscape,
        "UncloseString": UncloseString,
    }


# Build 100 cases (valid + error) to cover most lexer behaviors.
VALID_CASES: list[tuple[str, str, str]] = []
ERROR_CASES: list[tuple[str, str, str, str]] = []

# 1) Keywords (per spec)
for kw_name, kw_text in [
    ("AUTO", "auto"),
    ("BREAK", "break"),
    ("CASE", "case"),
    ("CONTINUE", "continue"),
    ("DEFAULT", "default"),
    ("ELSE", "else"),
    ("FLOAT", "float"),
    ("FOR", "for"),
    ("IF", "if"),
    ("INT", "int"),
    ("RETURN", "return"),
    ("STRING", "string"),
    ("STRUCT", "struct"),
    ("SWITCH", "switch"),
    ("VOID", "void"),
    ("WHILE", "while"),
]:
    VALID_CASES.append((f"kw_{kw_text}", kw_text, _exp((kw_name, kw_text))))

# 2) Built-in I/O functions (lexed as keywords/tokens in many templates)
for fn_name, fn_text in [
    ("READ_INT", "readInt"),
    ("READ_FLOAT", "readFloat"),
    ("READ_STRING", "readString"),
    ("PRINT_INT", "printInt"),
    ("PRINT_FLOAT", "printFloat"),
    ("PRINT_STRING", "printString"),
]:
    VALID_CASES.append((f"builtin_{fn_text}", fn_text, _exp((fn_name, fn_text))))

# 3) Identifiers
for ident in [
    "x",
    "y",
    "_underscore",
    "snake_case",
    "camelCase",
    "PascalCase",
    "with123",
    "A1_b2_C3",
]:
    VALID_CASES.append((f"id_{ident}", ident, _exp(("ID", ident))))

# 4) Integer literals
for lit in [
    "0",
    "1",
    "9",
    "10",
    "99",
    "100",
    "255",
    "000123",  # still digits => INT_LITERAL
]:
    VALID_CASES.append((f"int_{lit}", lit, _exp(("INT_LITERAL", lit))))

# 5) Float literals (decimal + scientific, plus edge forms in spec: 1. and .5)
for lit in [
    "0.0",
    "3.14",
    "123.456",
    "1.",
    ".5",
    "1e2",
    "1E2",
    "1.23e4",
    "5.67E-2",
    "9e-1",
]:
    VALID_CASES.append((f"float_{lit}", lit, _exp(("FLOAT_LITERAL", lit))))

# 6) String literals (expect quotes stripped in token text once lexer is correct)
for raw, content_id, content in [
    ('""', "empty", ""),
    ('"a"', "a", "a"),
    ('"Hello"', "hello", "Hello"),
    ('"Hello, World!"', "hello_world", "Hello, World!"),
    ('"\\t"', "tab_escape", "\\t"),
    ('"This is a string containing tab \\t"', "tab_in_text", "This is a string containing tab \\t"),
    ('"He asked me: \\"Where is John?\\""', "quote_escape", 'He asked me: \\"Where is John?\\"'),
    ('"Backslash: \\\\"', "backslash", "Backslash: \\\\"),
    ('"Line\\nBreak"', "newline_escape", "Line\\nBreak"),
    ('"Carriage\\rReturn"', "cr_escape", "Carriage\\rReturn"),
    ('"Bell?\\b"', "bs_escape", "Bell?\\b"),
    ('"Formfeed\\f"', "ff_escape", "Formfeed\\f"),
    ('"Tab\\tEnd"', "tab_escape2", "Tab\\tEnd"),
    ('"Spaces   inside"', "spaces", "Spaces   inside"),
]:
    VALID_CASES.append((f"str_{content_id}", raw, _exp(("STRING_LITERAL", content))))

# 7) Operators and separators
for op_name, op_text in [
    ("INCREMENT", "++"),
    ("DECREMENT", "--"),
    ("PLUS", "+"),
    ("MINUS", "-"),
    ("MULT", "*"),
    ("DIV", "/"),
    ("MOD", "%"),
    ("EQ", "=="),
    ("NEQ", "!="),
    ("LTE", "<="),
    ("GTE", ">="),
    ("LT", "<"),
    ("GT", ">"),
    ("AND", "&&"),
    ("OR", "||"),
    ("NOT", "!"),
    ("ASSIGN", "="),
]:
    VALID_CASES.append((f"op_{op_name}", op_text, _exp((op_name, op_text))))

for sep_name, sep_text in [
    ("SEMICOLON", ";"),
    ("COMMA", ","),
    ("LBRACE", "{"),
    ("RBRACE", "}"),
    ("LPAREN", "("),
    ("RPAREN", ")"),
    ("COLON", ":"),
    ("DOT", "."),
]:
    VALID_CASES.append((f"sep_{sep_name}", sep_text, _exp((sep_name, sep_text))))

# 8) Mixed snippets (more realistic)
VALID_CASES += [
    (
        "decl_int_assign",
        "int x = 10;",
        _exp(("INT", "int"), ("ID", "x"), ("ASSIGN", "="), ("INT_LITERAL", "10"), ("SEMICOLON", ";")),
    ),
    (
        "comments_and_ws",
        "\n\t// comment\nint/*x*/y;\n",
        _exp(("INT", "int"), ("ID", "y"), ("SEMICOLON", ";")),
    ),
    (
        "switch_skeleton",
        "switch(x){case 1: break; default: break;}",
        _exp(
            ("SWITCH", "switch"),
            ("LPAREN", "("),
            ("ID", "x"),
            ("RPAREN", ")"),
            ("LBRACE", "{"),
            ("CASE", "case"),
            ("INT_LITERAL", "1"),
            ("COLON", ":"),
            ("BREAK", "break"),
            ("SEMICOLON", ";"),
            ("DEFAULT", "default"),
            ("COLON", ":"),
            ("BREAK", "break"),
            ("SEMICOLON", ";"),
            ("RBRACE", "}"),
        ),
    ),
    (
        "func_decl",
        "void main() { }",
        _exp(("VOID", "void"), ("ID", "main"), ("LPAREN", "("), ("RPAREN", ")"), ("LBRACE", "{"), ("RBRACE", "}")),
    ),
]

# 9) Error cases (per spec)
ERROR_CASES += [
    ("err_error_char_at", "@", "ErrorToken", "Error Token @"),
    ("err_error_char_hash", "#", "ErrorToken", "Error Token #"),
    ("err_error_char_dollar", "$", "ErrorToken", "Error Token $"),
    # '.' alone must be DOT; if DOT is not implemented, it should error.
    # This case expects DOT (valid) is handled in VALID_CASES.
    # Unclosed string (stop at EOF)
    ("err_unclosed_eof", '"abc', "UncloseString", "Unclosed String: abc"),
    # Unclosed string (stop at newline)
    ("err_unclosed_newline", '"abc\n', "UncloseString", "Unclosed String: abc"),
    # Illegal escape (include backslash + illegal char)
    ("err_illegal_escape_a", '"ab\\a"', "IllegalEscape", "Illegal Escape In String: ab\\a"),
    ("err_illegal_escape_q", '"\\q"', "IllegalEscape", "Illegal Escape In String: \\q"),
    # Note: '1e' tokenizes as INT_LITERAL(1) + ID(e), not a lexer error
    # Bare backslash outside string should be error
    ("err_backslash", "\\", "ErrorToken", "Error Token \\"),
    # Unrecognized character in between tokens
    ("err_infix_unknown", "int @ x;", "ErrorToken", "Error Token @"),
]


@pytest.mark.parametrize(
    "name,source,expected",
    VALID_CASES,
    ids=[c[0] for c in VALID_CASES],
)
def test_lexer_valid(name: str, source: str, expected: str):
    tokenizer = Tokenizer(source)
    assert tokenizer.get_tokens_as_string() == expected


@pytest.mark.parametrize(
    "name,source,exc_name,exc_message",
    ERROR_CASES,
    ids=[c[0] for c in ERROR_CASES],
)
def test_lexer_errors(name: str, source: str, exc_name: str, exc_message: str):
    exc_cls = _error_classes()[exc_name]
    with pytest.raises(exc_cls) as excinfo:
        Tokenizer(source).get_tokens_as_string()
    assert str(excinfo.value) == exc_message


def test_lexer_case_count_is_100():
    # Guardrail: ensure we really have 100 parameterized cases.
    assert len(VALID_CASES) + len(ERROR_CASES) == 100
