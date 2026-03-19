# ── AST Nodes ────────────────────────────────────────────────────────────────

class NumberNode:
    def __init__(self, value): self.value = value

class StringNode:
    def __init__(self, value): self.value = value

class BoolNode:
    def __init__(self, value): self.value = value

class NilNode:
    pass

class ListNode:
    def __init__(self, elements): self.elements = elements

class VarNode:
    def __init__(self, name): self.name = name

class AssignNode:
    def __init__(self, name, expr, type_hint=None):
        self.name = name; self.expr = expr; self.type_hint = type_hint

class BinOpNode:
    def __init__(self, left, op, right): self.left = left; self.op = op; self.right = right

class UnaryNode:
    def __init__(self, op, node): self.op = op; self.node = node

class PrintNode:
    def __init__(self, expr): self.expr = expr

class InputNode:
    def __init__(self, name, prompt): self.name = name; self.prompt = prompt

class IfNode:
    def __init__(self, branches, else_body):
        # branches = list of (condition, body) tuples
        self.branches = branches; self.else_body = else_body

class WhileNode:
    def __init__(self, condition, body): self.condition = condition; self.body = body

class ForNode:
    def __init__(self, var, iterable, body): self.var = var; self.iterable = iterable; self.body = body

class BreakNode:
    pass

class ContinueNode:
    pass

class FnDefNode:
    def __init__(self, name, params, body, return_type=None):
        self.name = name; self.params = params; self.body = body; self.return_type = return_type

class ReturnNode:
    def __init__(self, expr): self.expr = expr

class CallNode:
    def __init__(self, callee, args): self.callee = callee; self.args = args

class LambdaNode:
    def __init__(self, params, body): self.params = params; self.body = body

class ClassDefNode:
    def __init__(self, name, parent, methods, fields):
        self.name = name; self.parent = parent; self.methods = methods; self.fields = fields

class NewNode:
    def __init__(self, class_name, args): self.class_name = class_name; self.args = args

class GetAttrNode:
    def __init__(self, obj, attr): self.obj = obj; self.attr = attr

class SetAttrNode:
    def __init__(self, obj, attr, expr): self.obj = obj; self.attr = attr; self.expr = expr

class IndexNode:
    def __init__(self, obj, index): self.obj = obj; self.index = index

class IndexAssignNode:
    def __init__(self, obj, index, expr): self.obj = obj; self.index = index; self.expr = expr

class TypeCheckNode:
    def __init__(self, expr, type_name): self.expr = expr; self.type_name = type_name

class ProgramNode:
    def __init__(self, statements): self.statements = statements


# ── Parser ────────────────────────────────────────────────────────────────────

from lexer import (TT_INT, TT_FLOAT, TT_STRING, TT_IDENT, TT_KEYWORD,
                   TT_PLUS, TT_MINUS, TT_MUL, TT_DIV, TT_MOD, TT_POW,
                   TT_EQ, TT_EQEQ, TT_NEQ, TT_LT, TT_GT, TT_LTE, TT_GTE,
                   TT_LPAREN, TT_RPAREN, TT_LBRACKET, TT_RBRACKET,
                   TT_COMMA, TT_DOT, TT_COLON, TT_ARROW, TT_NEWLINE, TT_EOF)

TYPE_KEYWORDS = {'int', 'float', 'str', 'bool', 'list'}

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return tok

    def peek(self, offset=1):
        p = self.pos + offset
        return self.tokens[p] if p < len(self.tokens) else self.tokens[-1]

    def skip_newlines(self):
        while self.current().type == TT_NEWLINE:
            self.advance()

    def expect(self, type_, value=None):
        tok = self.current()
        if tok.type != type_:
            raise SyntaxError(f"Expected {type_}, got {tok.type} ({tok.value!r})")
        if value and tok.value != value:
            raise SyntaxError(f"Expected '{value}', got '{tok.value}'")
        return self.advance()

    def parse(self):
        self.skip_newlines()
        stmts = []
        while self.current().type != TT_EOF:
            stmts.append(self.statement())
            while self.current().type == TT_NEWLINE:
                self.advance()
        return ProgramNode(stmts)

    def statement(self):
        tok = self.current()

        if tok.type == TT_KEYWORD:
            v = tok.value
            if v == 'let':    return self.let_stmt()
            if v == 'print':  return self.print_stmt()
            if v == 'input':  return self.input_stmt()
            if v == 'if':     return self.if_stmt()
            if v == 'while':  return self.while_stmt()
            if v == 'for':    return self.for_stmt()
            if v == 'fn':     return self.fn_def()
            if v == 'return': return self.return_stmt()
            if v == 'class':  return self.class_def()
            if v == 'break':  self.advance(); return BreakNode()
            if v == 'continue': self.advance(); return ContinueNode()

        # assignment or expression
        if tok.type == TT_IDENT:
            # look ahead for assignment patterns
            next_tok = self.peek()
            if next_tok.type == TT_EQ:
                name = self.advance().value
                self.advance()  # skip =
                return AssignNode(name, self.expr())
            # obj.attr = expr
            if next_tok.type == TT_DOT:
                return self.assign_or_expr()

        # self.attr = expr
        if tok.type == TT_KEYWORD and tok.value == 'self':
            return self.assign_or_expr()

        return self.expr()

    def assign_or_expr(self):
        """Handle dotted assignment like obj.x = val or index assign a[0] = val"""
        node = self.expr()
        if self.current().type == TT_EQ:
            self.advance()
            val = self.expr()
            if isinstance(node, GetAttrNode):
                return SetAttrNode(node.obj, node.attr, val)
            if isinstance(node, IndexNode):
                return IndexAssignNode(node.obj, node.index, val)
        return node

    def let_stmt(self):
        self.advance()  # skip 'let'
        name = self.expect(TT_IDENT).value
        type_hint = None
        if self.current().type == TT_COLON:
            self.advance()
            type_hint = self.expect(TT_KEYWORD).value
        self.expect(TT_EQ)
        return AssignNode(name, self.expr(), type_hint)

    def print_stmt(self):
        self.advance()
        return PrintNode(self.expr())

    def input_stmt(self):
        self.advance()
        name = self.expect(TT_IDENT).value
        prompt = ''
        if self.current().type == TT_STRING:
            prompt = self.advance().value
        return InputNode(name, prompt)

    def if_stmt(self):
        self.advance()  # skip 'if'
        branches = []
        cond = self.expr()
        self.skip_newlines()
        body = self.block(stop_at=('end', 'else', 'elif'))
        branches.append((cond, body))

        while self.current().type == TT_KEYWORD and self.current().value == 'elif':
            self.advance()
            cond = self.expr()
            self.skip_newlines()
            body = self.block(stop_at=('end', 'else', 'elif'))
            branches.append((cond, body))

        else_body = []
        if self.current().type == TT_KEYWORD and self.current().value == 'else':
            self.advance()
            self.skip_newlines()
            else_body = self.block(stop_at=('end',))
        return IfNode(branches, else_body)

    def while_stmt(self):
        self.advance()
        cond = self.expr()
        self.skip_newlines()
        body = self.block()
        return WhileNode(cond, body)

    def for_stmt(self):
        self.advance()  # skip 'for'
        var = self.expect(TT_IDENT).value
        self.expect(TT_KEYWORD, 'in')
        iterable = self.expr()
        self.skip_newlines()
        body = self.block()
        return ForNode(var, iterable, body)

    def fn_def(self):
        self.advance()  # skip 'fn'
        name = self.expect(TT_IDENT).value
        self.expect(TT_LPAREN)
        params = self._param_list()
        self.expect(TT_RPAREN)
        return_type = None
        if self.current().type == TT_ARROW:
            self.advance()
            return_type = self.expect(TT_KEYWORD).value
        self.skip_newlines()
        body = self.block()
        return FnDefNode(name, params, body, return_type)

    def _param_list(self):
        params = []
        if self.current().type == TT_RPAREN:
            return params
        params.append(self._param())
        while self.current().type == TT_COMMA:
            self.advance()
            params.append(self._param())
        return params

    def _param(self):
        # allow 'self' keyword as a parameter name
        tok = self.current()
        if tok.type == TT_KEYWORD and tok.value == 'self':
            name = self.advance().value
        else:
            name = self.expect(TT_IDENT).value
        type_hint = None
        if self.current().type == TT_COLON:
            self.advance()
            type_hint = self.expect(TT_KEYWORD).value
        return (name, type_hint)

    def return_stmt(self):
        self.advance()
        if self.current().type in (TT_NEWLINE, TT_EOF):
            return ReturnNode(NilNode())
        return ReturnNode(self.expr())

    def class_def(self):
        self.advance()  # skip 'class'
        name = self.expect(TT_IDENT).value
        parent = None
        if self.current().type == TT_LPAREN:
            self.advance()
            parent = self.expect(TT_IDENT).value
            self.expect(TT_RPAREN)
        self.skip_newlines()
        methods = []
        fields = []
        while True:
            self.skip_newlines()
            if self.current().type == TT_EOF:
                break
            if self.current().type == TT_KEYWORD and self.current().value == 'end':
                self.advance()
                break
            if self.current().type == TT_KEYWORD and self.current().value == 'fn':
                methods.append(self.fn_def())
            elif self.current().type == TT_KEYWORD and self.current().value == 'let':
                fields.append(self.let_stmt())
            else:
                self.advance()  # skip unexpected tokens
        return ClassDefNode(name, parent, methods, fields)

    def block(self, stop_at=('end',)):
        stmts = []
        while True:
            self.skip_newlines()
            tok = self.current()
            if tok.type == TT_EOF:
                break
            if tok.type == TT_KEYWORD and tok.value in stop_at:
                if tok.value == 'end':
                    self.advance()
                break
            stmts.append(self.statement())
            while self.current().type == TT_NEWLINE:
                self.advance()
        return stmts

    # ── Expressions ──────────────────────────────────────────────────────────

    def expr(self):
        # lambda expression
        if self.current().type == TT_KEYWORD and self.current().value == 'lambda':
            return self.lambda_expr()
        return self.or_expr()

    def lambda_expr(self):
        self.advance()  # skip 'lambda'
        params = []
        if self.current().type != TT_COLON:
            params.append((self.expect(TT_IDENT).value, None))
            while self.current().type == TT_COMMA:
                self.advance()
                params.append((self.expect(TT_IDENT).value, None))
        self.expect(TT_COLON)
        body = self.expr()
        return LambdaNode(params, body)

    def or_expr(self):
        left = self.and_expr()
        while self.current().type == TT_KEYWORD and self.current().value == 'or':
            op = self.advance().value
            left = BinOpNode(left, op, self.and_expr())
        return left

    def and_expr(self):
        left = self.not_expr()
        while self.current().type == TT_KEYWORD and self.current().value == 'and':
            op = self.advance().value
            left = BinOpNode(left, op, self.not_expr())
        return left

    def not_expr(self):
        if self.current().type == TT_KEYWORD and self.current().value == 'not':
            op = self.advance().value
            return UnaryNode(op, self.not_expr())
        return self.comparison()

    def comparison(self):
        left = self.add_expr()
        while self.current().type in (TT_EQEQ, TT_NEQ, TT_LT, TT_GT, TT_LTE, TT_GTE):
            op = self.advance().value
            left = BinOpNode(left, op, self.add_expr())
        return left

    def add_expr(self):
        left = self.mul_expr()
        while self.current().type in (TT_PLUS, TT_MINUS):
            op = self.advance().value
            left = BinOpNode(left, op, self.mul_expr())
        return left

    def mul_expr(self):
        left = self.pow_expr()
        while self.current().type in (TT_MUL, TT_DIV, TT_MOD):
            op = self.advance().value
            left = BinOpNode(left, op, self.pow_expr())
        return left

    def pow_expr(self):
        left = self.unary()
        if self.current().type == TT_POW:
            op = self.advance().value
            return BinOpNode(left, op, self.pow_expr())
        return left

    def unary(self):
        if self.current().type == TT_MINUS:
            op = self.advance().value
            return UnaryNode(op, self.unary())
        return self.postfix()

    def postfix(self):
        node = self.primary()
        while True:
            if self.current().type == TT_DOT:
                self.advance()
                attr = self.expect(TT_IDENT).value
                if self.current().type == TT_LPAREN:
                    self.advance()
                    args = self._arg_list()
                    self.expect(TT_RPAREN)
                    node = CallNode(GetAttrNode(node, attr), args)
                else:
                    node = GetAttrNode(node, attr)
            elif self.current().type == TT_LBRACKET:
                self.advance()
                index = self.expr()
                self.expect(TT_RBRACKET)
                # check for assignment
                if self.current().type == TT_EQ:
                    self.advance()
                    val = self.expr()
                    node = IndexAssignNode(node, index, val)
                else:
                    node = IndexNode(node, index)
            elif self.current().type == TT_LPAREN:
                self.advance()
                args = self._arg_list()
                self.expect(TT_RPAREN)
                node = CallNode(node, args)
            else:
                break
        return node

    def _arg_list(self):
        args = []
        if self.current().type == TT_RPAREN:
            return args
        args.append(self.expr())
        while self.current().type == TT_COMMA:
            self.advance()
            args.append(self.expr())
        return args

    def primary(self):
        tok = self.current()

        if tok.type == TT_INT:
            self.advance(); return NumberNode(tok.value)
        if tok.type == TT_FLOAT:
            self.advance(); return NumberNode(tok.value)
        if tok.type == TT_STRING:
            self.advance(); return StringNode(tok.value)
        if tok.type == TT_KEYWORD and tok.value == 'true':
            self.advance(); return BoolNode(True)
        if tok.type == TT_KEYWORD and tok.value == 'false':
            self.advance(); return BoolNode(False)
        if tok.type == TT_KEYWORD and tok.value == 'nil':
            self.advance(); return NilNode()
        if tok.type == TT_KEYWORD and tok.value == 'self':
            self.advance(); return VarNode('self')
        if tok.type == TT_KEYWORD and tok.value == 'new':
            return self.new_expr()
        if tok.type == TT_KEYWORD and tok.value == 'type':
            self.advance()
            self.expect(TT_LPAREN)
            e = self.expr()
            self.expect(TT_RPAREN)
            return TypeCheckNode(e, None)
        if tok.type == TT_KEYWORD and tok.value in ('map', 'filter', 'reduce'):
            return self.builtin_functional()
        if tok.type == TT_IDENT:
            self.advance(); return VarNode(tok.value)
        if tok.type == TT_LBRACKET:
            return self.list_literal()
        if tok.type == TT_LPAREN:
            self.advance()
            node = self.expr()
            self.expect(TT_RPAREN)
            return node
        raise SyntaxError(f"Unexpected token: {tok.type} ({tok.value!r})")

    def new_expr(self):
        self.advance()  # skip 'new'
        name = self.expect(TT_IDENT).value
        self.expect(TT_LPAREN)
        args = self._arg_list()
        self.expect(TT_RPAREN)
        return NewNode(name, args)

    def list_literal(self):
        self.expect(TT_LBRACKET)
        elements = []
        if self.current().type != TT_RBRACKET:
            elements.append(self.expr())
            while self.current().type == TT_COMMA:
                self.advance()
                elements.append(self.expr())
        self.expect(TT_RBRACKET)
        return ListNode(elements)

    def builtin_functional(self):
        name = self.advance().value
        self.expect(TT_LPAREN)
        args = self._arg_list()
        self.expect(TT_RPAREN)
        return CallNode(VarNode(name), args)
