"""
AST Generation module for TyC programming language.
This module contains the ASTGeneration class that converts parse trees
into Abstract Syntax Trees using the visitor pattern.
"""

from build.TyCVisitor import TyCVisitor
from build.TyCParser import TyCParser
from src.utils.nodes import *


class ASTGeneration(TyCVisitor):
    """AST Generation visitor for TyC language."""

    # ------------------------------------------------------------------ #
    # Program                                                              #
    # ------------------------------------------------------------------ #

    def visitProgram(self, ctx: TyCParser.ProgramContext):
        decls = []
        for child in ctx.children:
            if isinstance(child, (TyCParser.StructDeclarationContext,
                                   TyCParser.FunctionDeclarationContext)):
                decls.append(self.visit(child))
        return Program(decls)

    # ------------------------------------------------------------------ #
    # Declarations                                                         #
    # ------------------------------------------------------------------ #

    def visitStructDeclaration(self, ctx: TyCParser.StructDeclarationContext):
        name = ctx.ID().getText()
        members = [self.visit(m) for m in ctx.structMember()]
        return StructDecl(name, members)

    def visitStructMember(self, ctx: TyCParser.StructMemberContext):
        member_type = self.visit(ctx.type_())
        name = ctx.ID().getText()
        return MemberDecl(member_type, name)

    def visitFunctionDeclaration(self, ctx: TyCParser.FunctionDeclarationContext):
        # return_type is None when absent (auto / type-inferred)
        return_type = self.visit(ctx.type_()) if ctx.type_() else None
        name = ctx.ID().getText()
        params = self.visit(ctx.parameterList()) if ctx.parameterList() else []
        body = self.visit(ctx.block())
        return FuncDecl(return_type, name, params, body)

    def visitParameterList(self, ctx: TyCParser.ParameterListContext):
        return [self.visit(p) for p in ctx.parameter()]

    def visitParameter(self, ctx: TyCParser.ParameterContext):
        param_type = self.visit(ctx.type_())
        name = ctx.ID().getText()
        return Param(param_type, name)

    # ------------------------------------------------------------------ #
    # Block & Statements                                                   #
    # ------------------------------------------------------------------ #

    def visitBlock(self, ctx: TyCParser.BlockContext):
        stmts = [self.visit(s) for s in ctx.statement()]
        return BlockStmt(stmts)

    def visitStatement(self, ctx: TyCParser.StatementContext):
        # statement is a transparent wrapper rule — visit its only child
        return self.visit(ctx.getChild(0))

    def visitVariableDeclaration(self, ctx: TyCParser.VariableDeclarationContext):
        var_type = self.visit(ctx.type_())
        name = ctx.ID().getText()
        init_value = None
        if ctx.structLiteral():
            init_value = self.visit(ctx.structLiteral())
        elif ctx.expression():
            init_value = self.visit(ctx.expression())
        return VarDecl(var_type, name, init_value)

    def visitExpressionStatement(self, ctx: TyCParser.ExpressionStatementContext):
        return ExprStmt(self.visit(ctx.expression()))

    def visitIfStatement(self, ctx: TyCParser.IfStatementContext):
        cond = self.visit(ctx.expression())
        stmts = ctx.statement()
        then_stmt = self.visit(stmts[0])
        else_stmt = self.visit(stmts[1]) if len(stmts) > 1 else None
        return IfStmt(cond, then_stmt, else_stmt)

    def visitWhileStatement(self, ctx: TyCParser.WhileStatementContext):
        cond = self.visit(ctx.expression())
        body = self.visit(ctx.statement())
        return WhileStmt(cond, body)

    def visitForStatement(self, ctx: TyCParser.ForStatementContext):
        init = self.visit(ctx.variableDeclaration())
        exprs = ctx.expression()
        condition = self.visit(exprs[0]) if len(exprs) > 0 else None
        update = self.visit(exprs[1]) if len(exprs) > 1 else None
        body = self.visit(ctx.statement())
        return ForStmt(init, condition, update, body)

    def visitSwitchStatement(self, ctx: TyCParser.SwitchStatementContext):
        expr = self.visit(ctx.expression())
        cases = []
        default_case = None
        for body_ctx in ctx.switchBody():
            result = self.visit(body_ctx)
            if isinstance(result, CaseStmt):
                cases.append(result)
            elif isinstance(result, DefaultStmt):
                default_case = result
        return SwitchStmt(expr, cases, default_case)

    def visitSwitchBody(self, ctx: TyCParser.SwitchBodyContext):
        return self.visit(ctx.getChild(0))

    def visitCaseClause(self, ctx: TyCParser.CaseClauseContext):
        expr = self.visit(ctx.expression())
        stmts = []
        for child in ctx.children:
            if isinstance(child, (TyCParser.ExpressionStatementContext,
                                   TyCParser.StatementContext)):
                stmts.append(self.visit(child))
        return CaseStmt(expr, stmts)

    def visitDefaultClause(self, ctx: TyCParser.DefaultClauseContext):
        stmts = [self.visit(s) for s in ctx.statement()]
        return DefaultStmt(stmts)

    def visitReturnStatement(self, ctx: TyCParser.ReturnStatementContext):
        expr = self.visit(ctx.expression()) if ctx.expression() else None
        return ReturnStmt(expr)

    def visitBreakStatement(self, ctx: TyCParser.BreakStatementContext):
        return BreakStmt()

    def visitContinueStatement(self, ctx: TyCParser.ContinueStatementContext):
        return ContinueStmt()

    # ------------------------------------------------------------------ #
    # Expressions                                                          #
    # ------------------------------------------------------------------ #

    def visitExpression(self, ctx: TyCParser.ExpressionContext):
        # expression : logicalOrExpression ('=' expression)?
        lhs = self.visit(ctx.logicalOrExpression())
        if ctx.expression():
            rhs = self.visit(ctx.expression())
            return AssignExpr(lhs, rhs)
        return lhs

    def visitLogicalOrExpression(self, ctx: TyCParser.LogicalOrExpressionContext):
        children = ctx.logicalAndExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            result = BinaryOp(result, '||', self.visit(children[i]))
        return result

    def visitLogicalAndExpression(self, ctx: TyCParser.LogicalAndExpressionContext):
        children = ctx.equalityExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            result = BinaryOp(result, '&&', self.visit(children[i]))
        return result

    def visitEqualityExpression(self, ctx: TyCParser.EqualityExpressionContext):
        children = ctx.relationalExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            op = ctx.getChild(2 * i - 1).getText()  # '==' or '!='
            result = BinaryOp(result, op, self.visit(children[i]))
        return result

    def visitRelationalExpression(self, ctx: TyCParser.RelationalExpressionContext):
        children = ctx.additiveExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            op = ctx.getChild(2 * i - 1).getText()  # '<', '<=', '>', '>='
            result = BinaryOp(result, op, self.visit(children[i]))
        return result

    def visitAdditiveExpression(self, ctx: TyCParser.AdditiveExpressionContext):
        children = ctx.multiplicativeExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            op = ctx.getChild(2 * i - 1).getText()  # '+' or '-'
            result = BinaryOp(result, op, self.visit(children[i]))
        return result

    def visitMultiplicativeExpression(self, ctx: TyCParser.MultiplicativeExpressionContext):
        children = ctx.unaryExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            op = ctx.getChild(2 * i - 1).getText()  # '*', '/', '%'
            result = BinaryOp(result, op, self.visit(children[i]))
        return result

    def visitUnaryExpression(self, ctx: TyCParser.UnaryExpressionContext):
        if ctx.postfixExpression():
            return self.visit(ctx.postfixExpression())
        op = ctx.getChild(0).getText()  # '++', '--', '+', '-', '!'
        operand = self.visit(ctx.unaryExpression())
        return PrefixOp(op, operand)

    def visitPostfixExpression(self, ctx: TyCParser.PostfixExpressionContext):
        expr = self.visit(ctx.primaryExpression())
        if ctx.getChildCount() > 1:  # has '++' or '--'
            op = ctx.getChild(1).getText()
            return PostfixOp(op, expr)
        return expr

    def visitPrimaryExpression(self, ctx: TyCParser.PrimaryExpressionContext):
        # Left-recursive member access: primaryExpression '.' ID
        if ctx.primaryExpression():
            obj = self.visit(ctx.primaryExpression())
            member = ctx.ID().getText()
            return MemberAccess(obj, member)
        if ctx.literal():
            return self.visit(ctx.literal())
        if ctx.functionCall():
            return self.visit(ctx.functionCall())
        if ctx.expression():  # '(' expression ')'
            return self.visit(ctx.expression())
        # Plain identifier
        return Identifier(ctx.ID().getText())

    def visitFunctionCall(self, ctx: TyCParser.FunctionCallContext):
        name = ctx.getChild(0).getText()  # ID or built-in keyword
        args = self.visit(ctx.argumentList()) if ctx.argumentList() else []
        return FuncCall(name, args)

    def visitArgumentList(self, ctx: TyCParser.ArgumentListContext):
        args = []
        for child in ctx.children:
            if isinstance(child, (TyCParser.ExpressionContext,
                                   TyCParser.StructLiteralContext)):
                args.append(self.visit(child))
        return args

    def visitLiteral(self, ctx: TyCParser.LiteralContext):
        if ctx.INT_LITERAL():
            return IntLiteral(int(ctx.INT_LITERAL().getText()))
        if ctx.FLOAT_LITERAL():
            return FloatLiteral(float(ctx.FLOAT_LITERAL().getText()))
        # STRING_LITERAL: quotes already stripped by the lexer action
        return StringLiteral(ctx.STRING_LITERAL().getText())

    def visitStructLiteral(self, ctx: TyCParser.StructLiteralContext):
        values = []
        for child in ctx.children:
            if isinstance(child, (TyCParser.ExpressionContext,
                                   TyCParser.StructLiteralContext)):
                values.append(self.visit(child))
        return StructLiteral(values)

    # ------------------------------------------------------------------ #
    # Types                                                                #
    # ------------------------------------------------------------------ #

    def visitType(self, ctx: TyCParser.TypeContext):
        t = ctx.getText()
        if t == 'int':    return IntType()
        if t == 'float':  return FloatType()
        if t == 'string': return StringType()
        if t == 'void':   return VoidType()
        if t == 'auto':   return None   # type inference — caller handles None
        return StructType(t)            # user-defined struct type
