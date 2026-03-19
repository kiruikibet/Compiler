# lexer.py — The Tokenizer

## What is a Lexer?

The lexer (also called a tokenizer or scanner) is the very first stage of the Mystral language pipeline.
Its job is to take raw source code — which is just a plain string of characters — and break it down
into a flat list of meaningful units called tokens.

Think of it like reading a sentence word by word. Before you can understand "let x = 5 + 3",
you need to recognize that it contains the word "let", then an identifier "x", then an equals sign,
then the number 5, then a plus sign, then the number 3. That recognition process is exactly what
the lexer does.

The lexer does NOT understand grammar or meaning. It only identifies what each piece of text IS,
not what it means in context. That job belongs to the parser.

---

## Pipeline Position

```
Source Code (text)
      |
   [ Lexer ]       <-- you are here
      |
  Token List
      |
   [ Parser ]
      |
     AST
      |
 [ Interpreter ]
      |
   Output
```

---

## Token Type Constants

At the top of the file, every possible token type is defined as a string constant.
These constants are used throughout the lexer, parser, and interpreter to identify
what kind of token something is without comparing raw strings everywhere.

```python
TT_INT      = 'INT'       # a whole number like 42
TT_FLOAT    = 'FLOAT'     # a decimal number like 3.14
TT_STRING   = 'STRING'    # text in double quotes like "hello"
TT_IDENT    = 'IDENT'     # a variable or function name like myVar
TT_PLUS     = 'PLUS'      # the + operator
TT_MINUS    = 'MINUS'     # the - operator
TT_MUL      = 'MUL'       # the * operator
TT_DIV      = 'DIV'       # the / operator
TT_MOD      = 'MOD'       # the % remainder operator
TT_POW      = 'POW'       # the ** exponent operator
TT_EQ       = 'EQ'        # single = used for assignment
TT_EQEQ     = 'EQEQ'      # double == used for comparison
TT_NEQ      = 'NEQ'       # != not equal
TT_LT       = 'LT'        # < less than
TT_GT       = 'GT'        # > greater than
TT_LTE      = 'LTE'       # <= less than or equal
TT_GTE      = 'GTE'       # >= greater than or equal
TT_LPAREN   = 'LPAREN'    # opening parenthesis (
TT_RPAREN   = 'RPAREN'    # closing parenthesis )
TT_LBRACKET = 'LBRACKET'  # opening square bracket [
TT_RBRACKET = 'RBRACKET'  # closing square bracket ]
TT_COMMA    = 'COMMA'     # comma , used to separate items
TT_DOT      = 'DOT'       # dot . used for attribute access like obj.name
TT_COLON    = 'COLON'     # colon : used for type hints like x: int
TT_ARROW    = 'ARROW'     # -> used for function return type like fn f() -> int
TT_NEWLINE  = 'NEWLINE'   # end of a line, used as statement separator
TT_EOF      = 'EOF'       # end of file, signals the parser to stop
TT_KEYWORD  = 'KEYWORD'   # a reserved word like if, while, fn, class
```

Why use string constants instead of just comparing the raw text?
Because it makes the code cleaner, avoids typos, and lets the parser
check token types without caring about the actual characters.

---

## The KEYWORDS Set

```python
KEYWORDS = {
    'let', 'print', 'input', 'if', 'else', 'elif', 'while', 'for', 'in',
    'end', 'and', 'or', 'not', 'fn', 'return', 'class', 'new', 'self',
    'true', 'false', 'nil', 'lambda', 'map', 'filter', 'reduce',
    'int', 'float', 'str', 'bool', 'list', 'type', 'break', 'continue'
}
```

This is a Python set containing every reserved word in Mystral.
When the lexer reads a word like "if" or "while", it checks this set.
If the word is in KEYWORDS, it gets the token type TT_KEYWORD.
If not, it gets TT_IDENT (a user-defined name like a variable or function name).

This distinction is critical — it prevents users from naming a variable "if" or "while",
which would break the language's grammar.

---

## The Token Class

```python
class Token:
    def __init__(self, type_, value=None):
        self.type = type_
        self.value = value
```

A Token is a simple container with two fields:

- `type` — what kind of token it is (one of the TT_ constants above)
- `value` — the actual content, if relevant

Examples of tokens and their values:
- The number 42 becomes Token(TT_INT, 42)
- The text "hello" becomes Token(TT_STRING, "hello")
- The word "if" becomes Token(TT_KEYWORD, "if")
- The + sign becomes Token(TT_PLUS, "+")
- A newline becomes Token(TT_NEWLINE) with no value
- End of file becomes Token(TT_EOF) with no value

The `__repr__` method makes tokens print nicely for debugging:
Token(INT, 42) or Token(KEYWORD, 'if')

---

## The Lexer Class

```python
class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
```

The Lexer takes the full source code as a string.
`self.pos` is a cursor — an integer index that tracks where in the string we currently are.
It starts at 0 (the first character) and moves forward one character at a time.

### Helper Methods

**`current()`**
Returns the character at the current position, or None if we've reached the end.
This is used constantly throughout the tokenizer to look at what character we're on.

**`peek(offset=1)`**
Returns the character at position + offset without moving the cursor.
This is used for two-character operators like `**`, `->`, `==`, `!=`, `<=`, `>=`.
For example, when we see `*`, we peek ahead to check if the next character is also `*`.
If it is, we produce a TT_POW token. If not, just TT_MUL.

**`advance()`**
Moves the cursor forward by one position.
Called after we've consumed a character and are ready to move on.

**`error(ch)`**
Raises a SyntaxError when an unrecognized character is encountered.
For example, if someone writes `@` or `$` in their code, this fires.

---

## The tokenize() Method

This is the main loop. It runs until every character in the source has been consumed.
At each step it looks at the current character and decides what to do.

### Whitespace and Comments

```python
if ch in ' \t\r':
    self.advance()
```
Spaces, tabs, and carriage returns are silently skipped. They have no meaning in Mystral
(unlike Python where indentation matters).

```python
elif ch == '#':
    while self.current() and self.current() != '\n':
        self.advance()
```
When a `#` is found, everything from that point to the end of the line is a comment.
The lexer skips all those characters without producing any tokens.

### Newlines

```python
elif ch == '\n':
    tokens.append(Token(TT_NEWLINE)); self.advance()
```
Newlines ARE significant in Mystral — they act as statement separators.
Unlike whitespace, they produce a real token that the parser uses to know
when one statement ends and another begins.

### Numbers

Delegated to `_number()`. The lexer reads digits and optionally a decimal point.

### Strings

Delegated to `_string()`. Reads everything between double quotes.

### Identifiers and Keywords

Delegated to `_ident()`. Reads letters, digits, and underscores, then checks
if the result is a keyword.

### Two-Character Operators

The lexer uses `peek()` to handle operators that are two characters long:

- `**` — exponent (peek checks for second `*`)
- `->` — return type arrow (peek checks for `>` after `-`)
- `==` — equality comparison (peek checks for second `=`)
- `!=` — not equal (peek checks for `=` after `!`)
- `<=` — less than or equal (peek checks for `=` after `<`)
- `>=` — greater than or equal (peek checks for `=` after `>`)

If the second character doesn't match, the single-character version is used instead.

---

## The _number() Method

```python
def _number(self):
    num = ''
    dot = False
    while self.current() and (self.current().isdigit() or self.current() == '.'):
        if self.current() == '.':
            if dot: break   # second dot means stop — it's not part of the number
            dot = True
        num += self.current(); self.advance()
    return Token(TT_FLOAT, float(num)) if dot else Token(TT_INT, int(num))
```

Reads consecutive digit characters into a string.
If a `.` is encountered, it sets a flag and continues reading (it's a float).
If a second `.` appears, it stops — that dot belongs to something else (like attribute access).
At the end, if a dot was seen, the value is converted to a Python float.
Otherwise it becomes a Python int.

---

## The _string() Method

```python
def _string(self):
    self.advance()  # skip the opening "
    s = ''
    while self.current() and self.current() != '"':
        if self.current() == '\\':
            self.advance()
            esc = {'n': '\n', 't': '\t', '"': '"', '\\': '\\'}
            s += esc.get(self.current(), self.current())
        else:
            s += self.current()
        self.advance()
    self.advance()  # skip the closing "
    return Token(TT_STRING, s)
```

Reads everything between the opening and closing double quotes.
Handles escape sequences:
- `\n` becomes a real newline character
- `\t` becomes a real tab character
- `\"` becomes a literal double quote inside the string
- `\\` becomes a literal backslash

---

## The _ident() Method

```python
def _ident(self):
    name = ''
    while self.current() and (self.current().isalnum() or self.current() == '_'):
        name += self.current(); self.advance()
    ttype = TT_KEYWORD if name in KEYWORDS else TT_IDENT
    return Token(ttype, name)
```

Reads a sequence of letters, digits, and underscores.
After collecting the full word, checks if it's in the KEYWORDS set.
If yes: TT_KEYWORD. If no: TT_IDENT.

This is how `if` becomes a keyword token but `myVariable` becomes an identifier token.

---

## End of File

After the main loop finishes, one final token is always appended:
```python
tokens.append(Token(TT_EOF))
```
This signals to the parser that there is nothing more to read.
Without it, the parser would have to constantly check for list bounds.

---

## Example

Given the source code:
```
let x = 10 + 5
```

The lexer produces:
```
Token(KEYWORD, 'let')
Token(IDENT, 'x')
Token(EQ, '=')
Token(INT, 10)
Token(PLUS, '+')
Token(INT, 5)
Token(NEWLINE)
Token(EOF)
```

This flat list is then handed to the parser.
