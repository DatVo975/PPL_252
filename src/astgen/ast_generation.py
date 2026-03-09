"""
AST Generation module for TyC programming language.
This module contains the ASTGeneration class that converts parse trees
into Abstract Syntax Trees using the visitor pattern.
"""
# VO THANH DAT - 2310717
from build.TyCVisitor import TyCVisitor
from build.TyCParser import TyCParser
from src.utils.nodes import *


class ASTGeneration(TyCVisitor):
    """Lớp sinh AST cho ngôn ngữ TyC bằng cách duyệt parse tree theo mẫu Visitor."""

    # ------------------------------------------------------------------ #
    # Chương trình                                                         #
    # ------------------------------------------------------------------ #

    # Xử lý node gốc của chương trình.
    # Duyệt qua tất cả các khai báo struct và hàm ở cấp cao nhất,
    # trả về node Program chứa danh sách các khai báo đó.
    def visitProgram(self, ctx: TyCParser.ProgramContext):
        decls = []
        for child in ctx.children:
            if isinstance(child, (TyCParser.StructDeclarationContext,
                                   TyCParser.FunctionDeclarationContext)):
                decls.append(self.visit(child))
        return Program(decls)

    # ------------------------------------------------------------------ #
    # Khai báo                                                             #
    # ------------------------------------------------------------------ #

    # Xử lý khai báo struct.
    # Lấy tên struct và danh sách các thành viên (member), trả về StructDecl.
    def visitStructDeclaration(self, ctx: TyCParser.StructDeclarationContext):
        name = ctx.ID().getText()
        members = [self.visit(m) for m in ctx.structMember()]
        return StructDecl(name, members)

    # Xử lý từng thành viên trong struct.
    # Lấy kiểu dữ liệu và tên của thành viên, trả về MemberDecl.
    def visitStructMember(self, ctx: TyCParser.StructMemberContext):
        member_type = self.visit(ctx.type_())
        name = ctx.ID().getText()
        return MemberDecl(member_type, name)

    # Xử lý khai báo hàm.
    # Lấy kiểu trả về (None nếu là auto), tên hàm, danh sách tham số và thân hàm.
    # Trả về FuncDecl.
    def visitFunctionDeclaration(self, ctx: TyCParser.FunctionDeclarationContext):
        return_type = self.visit(ctx.type_()) if ctx.type_() else None
        name = ctx.ID().getText()
        params = self.visit(ctx.parameterList()) if ctx.parameterList() else []
        body = self.visit(ctx.block())
        return FuncDecl(return_type, name, params, body)

    # Xử lý danh sách tham số của hàm.
    # Trả về list các node Param.
    def visitParameterList(self, ctx: TyCParser.ParameterListContext):
        return [self.visit(p) for p in ctx.parameter()]

    # Xử lý từng tham số trong khai báo hàm.
    # Lấy kiểu dữ liệu và tên tham số, trả về Param.
    def visitParameter(self, ctx: TyCParser.ParameterContext):
        param_type = self.visit(ctx.type_())
        name = ctx.ID().getText()
        return Param(param_type, name)

    # ------------------------------------------------------------------ #
    # Khối lệnh và câu lệnh                                               #
    # ------------------------------------------------------------------ #

    # Xử lý khối lệnh được bao bởi { }.
    # Duyệt tất cả các câu lệnh bên trong và trả về BlockStmt.
    def visitBlock(self, ctx: TyCParser.BlockContext):
        stmts = [self.visit(s) for s in ctx.statement()]
        return BlockStmt(stmts)

    # Xử lý câu lệnh tổng quát.
    # Rule này chỉ là wrapper — chuyển tiếp thẳng xuống node con duy nhất.
    def visitStatement(self, ctx: TyCParser.StatementContext):
        return self.visit(ctx.getChild(0))

    # Xử lý khai báo biến cục bộ (có thể có giá trị khởi tạo hoặc không).
    # Nếu kiểu là 'auto', var_type sẽ là None (dùng type inference).
    # Giá trị khởi tạo có thể là struct literal hoặc expression thông thường.
    def visitVariableDeclaration(self, ctx: TyCParser.VariableDeclarationContext):
        var_type = self.visit(ctx.type_())
        name = ctx.ID().getText()
        init_value = None
        if ctx.structLiteral():
            init_value = self.visit(ctx.structLiteral())
        elif ctx.expression():
            init_value = self.visit(ctx.expression())
        return VarDecl(var_type, name, init_value)

    # Xử lý câu lệnh biểu thức (expression dùng như statement, kết thúc bằng ';').
    # Ví dụ: x++; hoặc f();
    def visitExpressionStatement(self, ctx: TyCParser.ExpressionStatementContext):
        return ExprStmt(self.visit(ctx.expression()))

    # Xử lý câu lệnh if-else.
    # Nếu có nhánh else thì else_stmt khác None, ngược lại là None.
    def visitIfStatement(self, ctx: TyCParser.IfStatementContext):
        cond = self.visit(ctx.expression())
        stmts = ctx.statement()
        then_stmt = self.visit(stmts[0])
        else_stmt = self.visit(stmts[1]) if len(stmts) > 1 else None
        return IfStmt(cond, then_stmt, else_stmt)

    # Xử lý câu lệnh while.
    # Lấy điều kiện lặp và thân vòng lặp, trả về WhileStmt.
    def visitWhileStatement(self, ctx: TyCParser.WhileStatementContext):
        cond = self.visit(ctx.expression())
        body = self.visit(ctx.statement())
        return WhileStmt(cond, body)

    # Xử lý câu lệnh for.
    # Cấu trúc: for (init; condition; update) body
    # init là forInit (variableDeclaration hoặc expressionStatement),
    # condition và update có thể vắng mặt (None).
    def visitForStatement(self, ctx: TyCParser.ForStatementContext):
        init = self.visit(ctx.forInit())
        exprs = ctx.expression()
        condition = self.visit(exprs[0]) if len(exprs) > 0 else None
        update = self.visit(exprs[1]) if len(exprs) > 1 else None
        body = self.visit(ctx.statement())
        return ForStmt(init, condition, update, body)

    # Xử lý phần init của for: có thể là variableDeclaration hoặc expressionStatement.
    def visitForInit(self, ctx: TyCParser.ForInitContext):
        return self.visit(ctx.getChild(0))

    # Xử lý câu lệnh switch.
    # Phân loại từng switchBody thành CaseStmt hoặc DefaultStmt.
    # Trả về SwitchStmt với danh sách case và default (nếu có).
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

    # Xử lý thân switch body — wrapper chuyển tiếp đến caseClause hoặc defaultClause.
    def visitSwitchBody(self, ctx: TyCParser.SwitchBodyContext):
        return self.visit(ctx.getChild(0))

    # Xử lý một nhánh case trong switch.
    # Lấy biểu thức so sánh và danh sách câu lệnh trong case đó.
    def visitCaseClause(self, ctx: TyCParser.CaseClauseContext):
        expr = self.visit(ctx.expression())
        stmts = [self.visit(s) for s in ctx.statement()]
        return CaseStmt(expr, stmts)

    # Xử lý nhánh default trong switch.
    # Lấy danh sách câu lệnh trong default, trả về DefaultStmt.
    def visitDefaultClause(self, ctx: TyCParser.DefaultClauseContext):
        stmts = [self.visit(s) for s in ctx.statement()]
        return DefaultStmt(stmts)

    # Xử lý câu lệnh return.
    # Nếu có biểu thức trả về thì lấy, ngược lại expr là None (return rỗng).
    def visitReturnStatement(self, ctx: TyCParser.ReturnStatementContext):
        expr = self.visit(ctx.expression()) if ctx.expression() else None
        return ReturnStmt(expr)

    # Xử lý câu lệnh break — thoát khỏi vòng lặp hoặc switch.
    def visitBreakStatement(self, ctx: TyCParser.BreakStatementContext):
        return BreakStmt()

    # Xử lý câu lệnh continue — bỏ qua phần còn lại, quay lại đầu vòng lặp.
    def visitContinueStatement(self, ctx: TyCParser.ContinueStatementContext):
        return ContinueStmt()

    # ------------------------------------------------------------------ #
    # Biểu thức                                                            #
    # ------------------------------------------------------------------ #

    # Xử lý biểu thức tổng quát.
    # Nếu có dấu '=' thì là phép gán (AssignExpr), ngược lại chuyển tiếp xuống.
    def visitExpression(self, ctx: TyCParser.ExpressionContext):
        lhs = self.visit(ctx.logicalOrExpression())
        if ctx.expression():
            rhs = self.visit(ctx.expression())
            return AssignExpr(lhs, rhs)
        return lhs

    # Xử lý biểu thức logic OR (||).
    # Kết hợp nhiều toán hạng theo kết hợp trái: a || b || c → (a || b) || c.
    def visitLogicalOrExpression(self, ctx: TyCParser.LogicalOrExpressionContext):
        children = ctx.logicalAndExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            result = BinaryOp(result, '||', self.visit(children[i]))
        return result

    # Xử lý biểu thức logic AND (&&).
    # Kết hợp nhiều toán hạng theo kết hợp trái: a && b && c → (a && b) && c.
    def visitLogicalAndExpression(self, ctx: TyCParser.LogicalAndExpressionContext):
        children = ctx.equalityExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            result = BinaryOp(result, '&&', self.visit(children[i]))
        return result

    # Xử lý biểu thức so sánh bằng/khác (==, !=).
    # Lấy operator ở vị trí giữa hai toán hạng trong cây parse.
    def visitEqualityExpression(self, ctx: TyCParser.EqualityExpressionContext):
        children = ctx.relationalExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            op = ctx.getChild(2 * i - 1).getText()  # '==' hoặc '!='
            result = BinaryOp(result, op, self.visit(children[i]))
        return result

    # Xử lý biểu thức so sánh quan hệ (<, <=, >, >=).
    # Lấy operator ở vị trí giữa hai toán hạng trong cây parse.
    def visitRelationalExpression(self, ctx: TyCParser.RelationalExpressionContext):
        children = ctx.additiveExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            op = ctx.getChild(2 * i - 1).getText()  # '<', '<=', '>', '>='
            result = BinaryOp(result, op, self.visit(children[i]))
        return result

    # Xử lý biểu thức cộng/trừ (+, -).
    # Kết hợp theo kết hợp trái: a + b - c → (a + b) - c.
    def visitAdditiveExpression(self, ctx: TyCParser.AdditiveExpressionContext):
        children = ctx.multiplicativeExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            op = ctx.getChild(2 * i - 1).getText()  # '+' hoặc '-'
            result = BinaryOp(result, op, self.visit(children[i]))
        return result

    # Xử lý biểu thức nhân/chia/chia lấy dư (*, /, %).
    # Ưu tiên cao hơn cộng/trừ, kết hợp theo kết hợp trái.
    def visitMultiplicativeExpression(self, ctx: TyCParser.MultiplicativeExpressionContext):
        children = ctx.unaryExpression()
        result = self.visit(children[0])
        for i in range(1, len(children)):
            op = ctx.getChild(2 * i - 1).getText()  # '*', '/' hoặc '%'
            result = BinaryOp(result, op, self.visit(children[i]))
        return result

    # Xử lý biểu thức unary (tiền tố).
    # Nếu không có tiền tố thì chuyển tiếp xuống postfix.
    # Ngược lại tạo PrefixOp với operator là ++, --, +, - hoặc !.
    def visitUnaryExpression(self, ctx: TyCParser.UnaryExpressionContext):
        if ctx.postfixExpression():
            return self.visit(ctx.postfixExpression())
        op = ctx.getChild(0).getText()  # '++', '--', '+', '-', '!'
        operand = self.visit(ctx.unaryExpression())
        return PrefixOp(op, operand)

    # Xử lý biểu thức postfix: x++, x--, x.field (có thể chuỗi: a.b.c, a.b++)
    # Grammar: primaryExpression (('++' | '--') | '.' ID)*
    def visitPostfixExpression(self, ctx: TyCParser.PostfixExpressionContext):
        expr = self.visit(ctx.primaryExpression())
        # Duyệt từng token hậu tố sau primary
        i = 1
        children = [ctx.getChild(j) for j in range(ctx.getChildCount())]
        dot_id_idx = 0
        ids = ctx.ID() if hasattr(ctx, 'ID') else []
        # Đếm số ID trong postfix (dùng cho member access)
        id_list = ctx.ID()
        if not isinstance(id_list, list):
            id_list = [id_list] if id_list else []
        id_iter = iter(id_list)
        while i < ctx.getChildCount():
            token_text = ctx.getChild(i).getText()
            if token_text in ('++', '--'):
                expr = PostfixOp(token_text, expr)
                i += 1
            elif token_text == '.':
                # Bỏ qua dấu '.' và lấy ID kế tiếp
                member_name = ctx.getChild(i + 1).getText()
                expr = MemberAccess(expr, member_name)
                i += 2
            else:
                i += 1
        return expr

    # Xử lý biểu thức cơ bản (primary expression).
    # Grammar mới: literal | (ID|builtin) ('(' arglist? ')')? | '(' expression ')'
    # Phân biệt: function call (có '('), identifier (chỉ có ID), literal, paren expr.
    def visitPrimaryExpression(self, ctx: TyCParser.PrimaryExpressionContext):
        if ctx.literal():
            return self.visit(ctx.literal())
        if ctx.expression():
            # Biểu thức trong ngoặc đơn
            return self.visit(ctx.expression())
        # ID hoặc built-in keyword — kiểm tra có '(' không (function call)
        name = ctx.getChild(0).getText()
        if ctx.getChildCount() > 1 and ctx.getChild(1).getText() == '(':
            # Function call: name '(' argumentList? ')'
            args = self.visit(ctx.argumentList()) if ctx.argumentList() else []
            return FuncCall(name, args)
        return Identifier(name)

    # Xử lý danh sách đối số truyền vào hàm.
    # Mỗi đối số có thể là expression thông thường hoặc struct literal.
    def visitArgumentList(self, ctx: TyCParser.ArgumentListContext):
        args = []
        for child in ctx.children:
            if isinstance(child, (TyCParser.ExpressionContext,
                                   TyCParser.StructLiteralContext)):
                args.append(self.visit(child))
        return args

    # Xử lý literal (giá trị hằng số).
    # Phân biệt 3 loại: số nguyên, số thực, chuỗi ký tự.
    def visitLiteral(self, ctx: TyCParser.LiteralContext):
        if ctx.INT_LITERAL():
            return IntLiteral(int(ctx.INT_LITERAL().getText()))
        if ctx.FLOAT_LITERAL():
            return FloatLiteral(float(ctx.FLOAT_LITERAL().getText()))
        # STRING_LITERAL: dấu nháy đầu/cuối đã được lexer action cắt bỏ
        return StringLiteral(ctx.STRING_LITERAL().getText())

    # Xử lý struct literal (giá trị khởi tạo struct dạng { ... }).
    # Các phần tử bên trong có thể là expression hoặc struct literal lồng nhau.
    def visitStructLiteral(self, ctx: TyCParser.StructLiteralContext):
        values = []
        for child in ctx.children:
            if isinstance(child, (TyCParser.ExpressionContext,
                                   TyCParser.StructLiteralContext)):
                values.append(self.visit(child))
        return StructLiteral(values)

    # ------------------------------------------------------------------ #
    # Kiểu dữ liệu                                                         #
    # ------------------------------------------------------------------ #

    # Xử lý kiểu dữ liệu trong khai báo biến, tham số, kiểu trả về.
    # Trả về None nếu là 'auto' (suy luận kiểu), trả về StructType nếu là tên struct.
    def visitType(self, ctx: TyCParser.TypeContext):
        t = ctx.getText()
        if t == 'int':    return IntType()
        if t == 'float':  return FloatType()
        if t == 'string': return StringType()
        if t == 'void':   return VoidType()
        if t == 'auto':   return None   # type inference — nơi gọi tự xử lý None
        return StructType(t)            # kiểu struct do người dùng định nghĩa
