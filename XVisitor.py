from XVisitor import XVisitor
from abc import ABC

class MyVisitor(XVisitor):
    def visit(self, ctx):
        if ctx.getChildCount() == 1:
            return [ctx.ID().getText()]
        else:
            first_id = ctx.ID().getText()
            rest_ids = self.visit(ctx.ids())
            return [first_id] + rest_ids
    def visitIds(self, ctx):
        return [id.getText() for id in ctx.ID()]
    def visittype(self, ctx):
        if ctx.INTTYPE():
            return IntType()
        else:
            return FloatType()
    def visitIds(self, ctx):
        return [id.getText() for id in ctx.ID()]
    def visitDecl(self, ctx):
        names = self.visit(ctx.ids())
        typ = self.visit(ctx.typ())
        return [VarDecl(name, typ) for name in names]