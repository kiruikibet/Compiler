# parser.py — The Parser and AST Builder

## What is a Parser?

The parser is the second stage of the Mystral pipeline. It takes the flat list of tokens
produced by the lexer and builds a tree structure called an Abstract Syntax Tree (AST).

The AST represents the grammatical structure of the program — not just what the tokens are,
but how they relate to each other. For example, `2 + 3 * 4` should be understood as
`2 + (3 * 4)` because multiplication has higher precedence than addition.
The parser enforces these rules and encodes them into the tree shape.

---

## Pipeline Position

```
Token List
      |
   [ Parser ]      <-- you are here
      |
     AST
      |
 [ Interpreter ]
      |
   Output
```

---

## What is an AST?

An Abstract Syntax Tree is a tree where:
- Each node represents a construct in the language
- Parent nodes contain child nodes that represent sub-expressions or sub-statements
- The tree shape encodes operator precedence and nesting

For example, `let x = 2 + 3 * 4` becomes:

```
AssignNode(name='x')
  └── BinOpNode(op='+')
        ├── NumberNode(2)
        └── BinOpNode(op='*')
              ├── NumberNode(3)
              └── NumberNode(4)
```

The interpreter then walks this tree from the bottom up to evaluate it.

---

## AST Node Classes

Every possible construct in Mystral has its own node class.
Each class is a simple data container — it just holds the pieces of that construct.

### Literal Value Nodes

**`NumberNode(value)`**
Holds an integer or float literal. Example: the `42` in `let x = 42`.

**`StringNode(value)`**
Holds a string literal. Example: the `"hello"` in `print "hello"`.

**`BoolNode(value)`**
Holds `True` or `False`. Created when the parser sees the keywords `true` or `false`.

**`NilNode()`**
Represents the absence of a value. Created when the parser sees the keyword `nil`.
Has no fields — nil is nil.

**`ListNode(elements)`**
Holds a list of expression nodes. Example: `[1, 2, 3]` becomes a ListNode
with three NumberNode children.

---

### Variable and Assignment Nodes

**`VarNode(name)`**
Represents reading a variable's value. Example: when `x` appears in an expression,
it becomes VarNode('x'). The interpreter will look up 'x' in the environment.

**`AssignNode(name, expr, type_hint=None)`**
Represents storing a value into a variable.
- `name` — the variable name as a string
- `expr` — the expression node whose value will be stored
- `type_hint` — optional string like 'int', 'float', 'str', 'bool', 'list'
  If present, the interpreter will enforce that the value matches this type.

Example: `let score: int = 100` becomes:
```
AssignNode(name='score', expr=NumberNode(100), type_hint='int')
```

---

### Expression Nodes

**`BinOpNode(left, op, right)`**
Represents a binary operation — any operation with two operands.
- `left` — the left-hand expression node
- `op` — the operator as a string: '+', '-', '*', '/', '%', '**', '==', '!=', '<', '>', '<=', '>=', 'and', 'or'
- `right` — the right-hand expression node

Example: `x + y * 2` becomes:
```
BinOpNode(left=VarNode('x'), op='+',
  right=BinOpNode(left=VarNode('y'), op='*', right=NumberNode(2)))
```

**`UnaryNode(op, node)`**
Represents a unary operation — an operation with one operand.
- `op` — either '-' (negation) or 'not' (logical negation)
- `node` — the expression being operated on

Example: `-x` becomes UnaryNode('-', VarNode('x'))
Example: `not active` becomes UnaryNode('not', VarNode('active'))

---

### Statement Nodes

**`PrintNode(expr)`**
Represents a `print` statement. Holds the expression to be printed.

**`InputNode(name, prompt)`**
Represents an `input` statement.
- `name` — the variable name to store the user's input into
- `prompt` — the optional string to display to the user

**`IfNode(branches, else_body)`**
Represents an if/elif/else chain.
- `branches` — a list of (condition_node, body_statements) tuples.
  The first tuple is the `if`, subsequent ones are `elif` branches.
- `else_body` — a list of statements for the `else` block (empty list if no else)

**`WhileNode(condition, body)`**
Represents a while loop.
- `condition` — expression node evaluated before each iteration
- `body` — list of statement nodes executed each iteration

**`ForNode(var, iterable, body)`**
Represents a for loop.
- `var` — the loop variable name as a string
- `iterable` — expression node that produces the list or string to iterate over
- `body` — list of statement nodes

**`BreakNode()`**
Represents the `break` keyword. No fields. Signals the interpreter to exit the current loop.

**`ContinueNode()`**
Represents the `continue` keyword. No fields. Signals the interpreter to skip to the next iteration.

---

### Function Nodes

**`FnDefNode(name, params, body, return_type=None)`**
Represents a function definition.
- `name` — the function name
- `params` — list of (param_name, type_hint) tuples
- `body` — list of statement nodes that make up the function body
- `return_type` — optional string type hint for the return value

**`ReturnNode(expr)`**
Represents a `return` statement inside a function.
Holds the expression whose value will be returned.
If `return` is written with nothing after it, the expr is NilNode().

**`CallNode(callee, args)`**
Represents calling a function or method.
- `callee` — an expression node that evaluates to the function (could be VarNode, GetAttrNode, etc.)
- `args` — list of expression nodes for the arguments

**`LambdaNode(params, body)`**
Represents an anonymous function created with `lambda`.
- `params` — list of (param_name, None) tuples (lambdas don't support type hints)
- `body` — a single expression node (lambdas are single-expression)

---

### Class Nodes

**`ClassDefNode(name, parent, methods, fields)`**
Represents a class definition.
- `name` — the class name
- `parent` — optional parent class name string (for inheritance)
- `methods` — list of FnDefNode objects
- `fields` — list of AssignNode objects for default field values

**`NewNode(class_name, args)`**
Represents creating a new instance with `new ClassName(args)`.
- `class_name` — the class name string
- `args` — list of expression nodes passed to `init`

**`GetAttrNode(obj, attr)`**
Represents reading an attribute: `obj.attr`
- `obj` — expression node for the object
- `attr` — the attribute name string

**`SetAttrNode(obj, attr, expr)`**
Represents writing to an attribute: `obj.attr = value`
- `obj` — expression node for the object
- `attr` — the attribute name string
- `expr` — expression node for the value to assign

---

### List Access Nodes

**`IndexNode(obj, index)`**
Represents reading from a list by index: `myList[0]`
- `obj` — expression node for the list
- `index` — expression node for the index

**`IndexAssignNode(obj, index, expr)`**
Represents writing to a list by index: `myList[0] = 99`
- `obj` — expression node for the list
- `index` — expression node for the index
- `expr` — expression node for the new value

---

### Utility Nodes

**`TypeCheckNode(expr, type_name)`**
Represents the `type(value)` call. Holds the expression to inspect.
The interpreter evaluates it and returns the type name as a string.

**`ProgramNode(statements)`**
The root node of every AST. Holds the list of all top-level statements.
The interpreter starts here and visits each statement in order.

---

## The Parser Class

```python
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
```

The parser holds the token list and a position cursor, just like the lexer held the source string.

### Helper Methods

**`current()`**
Returns the token at the current position.

**`advance()`**
Returns the current token and moves the cursor forward.
This is how the parser "consumes" a token.

**`peek(offset=1)`**
Returns a token ahead of the current position without consuming it.
Used to look ahead and decide which parsing path to take.
For example, when we see an identifier, we peek at the next token:
if it's `=`, this is an assignment. If it's `(`, it's a function call.

**`skip_newlines()`**
Consumes all NEWLINE tokens at the current position.
Used between statements and at the start of blocks where blank lines are allowed.

**`expect(type_, value=None)`**
Asserts that the current token has the expected type (and optionally value).
If it does, consumes and returns it.
If it doesn't, raises a SyntaxError with a helpful message.
This is how the parser enforces grammar rules.

---

## The parse() Method

The entry point. Calls `statement()` repeatedly until EOF is reached,
collecting all top-level statements into a ProgramNode.

---

## Statement Parsing

The `statement()` method is the dispatcher. It looks at the current token
and decides which specific parsing method to call:

- `let` keyword → `let_stmt()` — variable declaration
- `print` keyword → `print_stmt()` — print statement
- `input` keyword → `input_stmt()` — user input
- `if` keyword → `if_stmt()` — conditional
- `while` keyword → `while_stmt()` — while loop
- `for` keyword → `for_stmt()` — for loop
- `fn` keyword → `fn_def()` — function definition
- `return` keyword → `return_stmt()` — return from function
- `class` keyword → `class_def()` — class definition
- `break` keyword → BreakNode
- `continue` keyword → ContinueNode
- identifier followed by `=` → assignment
- identifier followed by `.` → possible dotted assignment
- `self` keyword → possible self.attr assignment
- anything else → expression

---

## Expression Parsing and Operator Precedence

Mystral uses a technique called recursive descent parsing with precedence climbing.
Each level of precedence has its own method, and each method calls the next higher
precedence level. This naturally enforces the correct order of operations.

The precedence levels from lowest to highest:

```
1. lambda          (lowest precedence — parsed first, binds loosest)
2. or
3. and
4. not
5. == != < > <= >= (comparisons)
6. + -             (addition and subtraction)
7. * / %           (multiplication, division, remainder)
8. **              (exponentiation — right-associative)
9. unary -         (negation)
10. postfix        (function calls, attribute access, indexing)
11. primary        (literals, variables, parenthesized expressions)
```

Why does this work? Because each method only calls methods of higher precedence
for its operands. So `add_expr` calls `mul_expr` for its left and right sides,
meaning multiplication is always grouped before addition.

### Right-Associativity of **

Most operators are left-associative: `2 - 3 - 4` = `(2 - 3) - 4`.
But `**` is right-associative: `2 ** 3 ** 2` = `2 ** (3 ** 2)` = `2 ** 9` = 512.
This is achieved in `pow_expr` by calling itself recursively for the right operand
instead of looping.

### Short-Circuit Evaluation

`and` and `or` use short-circuit evaluation. This means:
- `false and something` — `something` is never evaluated
- `true or something` — `something` is never evaluated

This is handled in the interpreter (not the parser), but the parser correctly
builds the tree so the interpreter can implement it.

---

## The postfix() Method

This handles chained operations that come after a primary expression:

- `obj.attr` — attribute access, produces GetAttrNode
- `obj.method(args)` — method call, produces CallNode wrapping GetAttrNode
- `list[index]` — index access, produces IndexNode
- `list[index] = val` — index assignment, produces IndexAssignNode
- `fn(args)` — function call, produces CallNode

The `while True` loop means these can be chained indefinitely:
`obj.method(x)[0].name` is parsed correctly as nested postfix operations.

---

## Block Parsing

The `block(stop_at=('end',))` method parses a sequence of statements
until it hits one of the stop keywords. This is used for:
- Function bodies (stops at 'end')
- If branches (stops at 'end', 'else', or 'elif')
- While and for bodies (stops at 'end')

The `stop_at` parameter is what makes if/elif/else work correctly —
the if branch stops when it sees 'elif' or 'else', not just 'end'.

---

## Class Body Parsing

The `class_def()` method has its own loop that only accepts `fn` and `let`
inside the class body. Anything else is skipped. The loop ends when `end` is found.
This is stricter than a regular block — you can't put arbitrary statements inside a class.

---

## Lambda Parsing

```
lambda x: x * 2
lambda a, b: a + b
lambda: 42
```

The lambda parser reads optional parameter names separated by commas,
then expects a `:`, then parses a single expression as the body.
Lambdas are single-expression — they cannot contain statements or multiple lines.
