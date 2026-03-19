TT_INT      = 'INT'
TT_FLOAT    = 'FLOAT'
TT_STRING   = 'STRING'
TT_IDENT    = 'IDENT'
TT_PLUS     = 'PLUS'
TT_MINUS    = 'MINUS'
TT_MUL      = 'MUL'
TT_DIV      = 'DIV'
TT_MOD      = 'MOD'
TT_POW      = 'POW'
TT_EQ       = 'EQ'
TT_EQEQ     = 'EQEQ'
TT_NEQ      = 'NEQ'
TT_LT       = 'LT'
TT_GT       = 'GT'
TT_LTE      = 'LTE'
TT_GTE      = 'GTE'
TT_LPAREN   = 'LPAREN'
TT_RPAREN   = 'RPAREN'
TT_LBRACKET = 'LBRACKET'
TT_RBRACKET = 'RBRACKET'
TT_COMMA    = 'COMMA'
TT_DOT      = 'DOT'
TT_COLON    = 'COLON'
TT_ARROW    = 'ARROW'
TT_NEWLINE  = 'NEWLINE'
TT_EOF      = 'EOF'
TT_KEYWORD  = 'KEYWORD'

KEYWORDS = {
    'let', 'print', 'input', 'if', 'else', 'elif', 'while', 'for', 'in',
    'end', 'and', 'or', 'not', 'fn', 'return', 'class', 'new', 'self',
    'true', 'false', 'nil', 'lambda', 'map', 'filter', 'reduce',
    'int', 'float', 'str', 'bool', 'list', 'type', 'break', 'continue'
}

class Token:
    def __init__(self, type_, value=None):
        self.type = type_
        self.value = value
    def __repr__(self):
        return f'Token({self.type}, {self.value!r})'


class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0

    def error(self, ch):
        raise SyntaxError(f"Unknown character: {ch!r}")

    def advance(self):
        self.pos += 1

    def current(self):
        return self.text[self.pos] if self.pos < len(self.text) else None

    def peek(self, offset=1):
        p = self.pos + offset
        return self.text[p] if p < len(self.text) else None

    def tokenize(self):
        tokens = []
        while self.pos < len(self.text):
            ch = self.current()
            if ch in ' \t\r':
                self.advance()
            elif ch == '#':
                while self.current() and self.current() != '\n':
                    self.advance()
            elif ch == '\n':
                tokens.append(Token(TT_NEWLINE)); self.advance()
            elif ch.isdigit():
                tokens.append(self._number())
            elif ch == '"':
                tokens.append(self._string())
            elif ch.isalpha() or ch == '_':
                tokens.append(self._ident())
            elif ch == '+':
                tokens.append(Token(TT_PLUS, '+')); self.advance()
            elif ch == '-':
                if self.peek() == '>':
                    tokens.append(Token(TT_ARROW, '->')); self.advance(); self.advance()
                else:
                    tokens.append(Token(TT_MINUS, '-')); self.advance()
            elif ch == '*':
                if self.peek() == '*':
                    tokens.append(Token(TT_POW, '**')); self.advance(); self.advance()
                else:
                    tokens.append(Token(TT_MUL, '*')); self.advance()
            elif ch == '/':
                tokens.append(Token(TT_DIV, '/')); self.advance()
            elif ch == '%':
                tokens.append(Token(TT_MOD, '%')); self.advance()
            elif ch == '(':
                tokens.append(Token(TT_LPAREN)); self.advance()
            elif ch == ')':
                tokens.append(Token(TT_RPAREN)); self.advance()
            elif ch == '[':
                tokens.append(Token(TT_LBRACKET)); self.advance()
            elif ch == ']':
                tokens.append(Token(TT_RBRACKET)); self.advance()
            elif ch == ',':
                tokens.append(Token(TT_COMMA)); self.advance()
            elif ch == '.':
                tokens.append(Token(TT_DOT)); self.advance()
            elif ch == ':':
                tokens.append(Token(TT_COLON)); self.advance()
            elif ch == '=':
                if self.peek() == '=':
                    tokens.append(Token(TT_EQEQ, '==')); self.advance(); self.advance()
                else:
                    tokens.append(Token(TT_EQ, '=')); self.advance()
            elif ch == '!':
                if self.peek() == '=':
                    tokens.append(Token(TT_NEQ, '!=')); self.advance(); self.advance()
                else:
                    self.error(ch)
            elif ch == '<':
                if self.peek() == '=':
                    tokens.append(Token(TT_LTE, '<=')); self.advance(); self.advance()
                else:
                    tokens.append(Token(TT_LT, '<')); self.advance()
            elif ch == '>':
                if self.peek() == '=':
                    tokens.append(Token(TT_GTE, '>=')); self.advance(); self.advance()
                else:
                    tokens.append(Token(TT_GT, '>')); self.advance()
            else:
                self.error(ch)
        tokens.append(Token(TT_EOF))
        return tokens

    def _number(self):
        num = ''
        dot = False
        while self.current() and (self.current().isdigit() or self.current() == '.'):
            if self.current() == '.':
                if dot: break
                dot = True
            num += self.current(); self.advance()
        return Token(TT_FLOAT, float(num)) if dot else Token(TT_INT, int(num))

    def _string(self):
        self.advance()
        s = ''
        while self.current() and self.current() != '"':
            if self.current() == '\\' and self.pos + 1 < len(self.text):
                self.advance()
                esc = {'n': '\n', 't': '\t', '"': '"', '\\': '\\'}
                s += esc.get(self.current(), self.current())
            else:
                s += self.current()
            self.advance()
        self.advance()
        return Token(TT_STRING, s)

    def _ident(self):
        name = ''
        while self.current() and (self.current().isalnum() or self.current() == '_'):
            name += self.current(); self.advance()
        ttype = TT_KEYWORD if name in KEYWORDS else TT_IDENT
        return Token(ttype, name)
