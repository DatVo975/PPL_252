grammar TyC;

@lexer::header {
from lexererr import *
}

@lexer::members {
def emit(self):
    tk = self.type
    if tk == self.UNCLOSE_STRING:       
        result = super().emit();
        raise UncloseString(result.text);
    elif tk == self.ILLEGAL_ESCAPE:
        result = super().emit();
        raise IllegalEscape(result.text);
    elif tk == self.ERROR_CHAR:
        result = super().emit();
        raise ErrorToken(result.text); 
    else:
        return super().emit();
}

options{
	language=Python3;
}

// Keywords
INT: 'int';
FLOAT: 'float';
STRING: 'string';
VOID: 'void';
STRUCT: 'struct';
IF: 'if';
ELSE: 'else';
WHILE: 'while';
FOR: 'for';
RETURN: 'return';
BREAK: 'break';
CONTINUE: 'continue';
AUTO: 'auto';
SWITCH: 'switch';
CASE: 'case';
DEFAULT: 'default';
READ_INT: 'readInt';
READ_FLOAT: 'readFloat';
READ_STRING: 'readString';
PRINT_INT: 'printInt';
PRINT_FLOAT: 'printFloat';
PRINT_STRING: 'printString';

// Identifiers
ID: [a-zA-Z_][a-zA-Z_0-9]*;

// Literals
INT_LITERAL: [0-9]+;
FLOAT_LITERAL
    : [0-9]+ '.' [0-9]* ([eE][+-]?[0-9]+)?  // 1.23, 1., 1.23e4
    | '.' [0-9]+ ([eE][+-]?[0-9]+)?          // .5, .5e-2
    | [0-9]+ [eE][+-]?[0-9]+                 // 1e2
    ;

// String literals with proper escape handling and error detection
// Order matters: ILLEGAL_ESCAPE first, then UNCLOSE_STRING, then valid STRING_LITERAL
fragment STR_CHAR
    : ~["\\\r\n]              // any char except ", \, \r, \n
    | '\\' [bfrnt"\\]        // valid escape sequences
    ;

ILLEGAL_ESCAPE
    : '"' STR_CHAR* '\\' ~[bfrnt"\\\r\n]  // string with illegal escape
      {
        # Strip opening quote from error token text
        self.text = self.text[1:]
      }
    ;

UNCLOSE_STRING
    : '"' STR_CHAR* ([\r\n] | EOF)  // string not closed before newline/EOF
      {
        # Strip opening quote and trailing \r\n from error token text
        txt = self.text[1:]  # remove opening quote
        # Strip trailing \r\n (handle \r\n, \n, \r)
        if txt.endswith('\r\n'):
            txt = txt[:-2]
        elif txt and txt[-1] in '\r\n':
            txt = txt[:-1]
        self.text = txt
      }
    ;

STRING_LITERAL
    : '"' STR_CHAR* '"'
      {
        # Strip opening and closing quotes from token text
        self.text = self.text[1:-1]
      }
    ;

// Operators
PLUS: '+';
MINUS: '-';
MULT: '*';
DIV: '/';
MOD: '%';
ASSIGN: '=';
EQ: '==';
NEQ: '!=';
LT: '<';
LTE: '<=';
GT: '>';
GTE: '>=';
AND: '&&';
OR: '||';
NOT: '!';
INCREMENT: '++';
DECREMENT: '--';

// Punctuation
SEMICOLON: ';';
COMMA: ',';
LBRACE: '{';
RBRACE: '}';
LPAREN: '(';
RPAREN: ')';
COLON: ':';
DOT: '.';

// Whitespace and Comments
WS: [ \t\r\n]+ -> skip;
COMMENT: '//' ~[\r\n]* -> skip;
MULTILINE_COMMENT: '/*' .*? '*/' -> skip;

// Error token - must be last to catch any remaining invalid characters
ERROR_CHAR: .;

// Parser rules

program
    : (structDeclaration | functionDeclaration)* EOF
    ;

structDeclaration
    : 'struct' ID '{' structMember* '}' ';'
    ;

structMember
    : type ID ';'
    ;

functionDeclaration
    : type? ID '(' parameterList? ')' block
    ;

parameterList
    : parameter (',' parameter)*
    ;

parameter
    : type ID
    ;

block
    : '{' statement* '}'
    ;

statement
    : variableDeclaration
    | expressionStatement
    | ifStatement
    | whileStatement
    | forStatement
    | switchStatement
    | returnStatement
    | breakStatement
    | continueStatement
    | block
    ;

variableDeclaration
    : type ID ('=' (structLiteral | expression))? ';'
    ;

expressionStatement
    : expression ';'
    ;

ifStatement
    : 'if' '(' expression ')' statement ('else' statement)?
    ;

whileStatement
    : 'while' '(' expression ')' statement
    ;

forStatement
    : 'for' '(' forInit expression? ';' expression? ')' statement
    ;

forInit
    : variableDeclaration
    | expressionStatement
    ;

switchStatement
    : 'switch' '(' expression ')' '{' switchBody* '}'
    ;

switchBody
    : caseClause
    | defaultClause
    ;

caseClause
    : 'case' expression ':' statement*
    ;

defaultClause
    : 'default' ':' statement*
    ;

returnStatement
    : 'return' expression? ';'
    ;

breakStatement
    : 'break' ';'
    ;

continueStatement
    : 'continue' ';'
    ;

// Expression rules with proper precedence (lowest to highest)
// Assignment has lowest precedence
expression
    : logicalOrExpression ('=' expression)?
    ;

logicalOrExpression
    : logicalAndExpression ('||' logicalAndExpression)*
    ;

logicalAndExpression
    : equalityExpression ('&&' equalityExpression)*
    ;

equalityExpression
    : relationalExpression (('==' | '!=') relationalExpression)*
    ;

relationalExpression
    : additiveExpression (('<' | '<=' | '>' | '>=') additiveExpression)*
    ;

additiveExpression
    : multiplicativeExpression (('+' | '-') multiplicativeExpression)*
    ;

multiplicativeExpression
    : unaryExpression (('*' | '/' | '%') unaryExpression)*
    ;

unaryExpression
    : ('++' | '--' | '+' | '-' | '!') unaryExpression
    | postfixExpression
    ;

postfixExpression
    : primaryExpression (('++' | '--') | '.' ID)*
    ;

primaryExpression
    : literal
    | (ID | READ_INT | READ_FLOAT | READ_STRING | PRINT_INT | PRINT_FLOAT | PRINT_STRING) ('(' argumentList? ')')?
    | '(' expression ')'
    ;

argumentList
    : (structLiteral | expression) (',' (structLiteral | expression))*
    ;

literal
    : INT_LITERAL
    | FLOAT_LITERAL
    | STRING_LITERAL
    ;

structLiteral
    : '{' ((structLiteral | expression) (',' (structLiteral | expression))*)? '}'
    ;

type
    : 'int'
    | 'float'
    | 'string'
    | 'void'
    | 'auto'
    | ID  // struct type
    ;
