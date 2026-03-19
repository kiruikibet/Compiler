# interpreter.py — The Interpreter, Type System, and Memory Manager

## What is an Interpreter?

The interpreter is the final stage of the Mystral pipeline. It takes the AST built by the parser
and actually executes it — evaluating expressions, running statements, managing variables,
calling functions, creating objects, and producing output.

Mystral uses a tree-walking interpreter. This means it literally walks the AST node by node,
visiting each node and computing its value or performing its action.

---

## Pipeline Position

```
AST
  |
[ Interpreter ]   <-- you are here
  |
Output / Side Effects
```

---

## Control Flow Signals

Python exceptions are used as a clean mechanism to implement non-local control flow.
These are not errors — they are intentional signals that bubble up through the call stack.

**`ReturnSignal(value)`**
Raised by `visit_ReturnNode` when a `return` statement is executed inside a function.
It carries the return value. The function call handler catches it and extracts the value.
Without this mechanism, returning from a deeply nested if/while inside a function
would be very complicated.

**`BreakSignal`**
Raised by `visit_BreakNode` when `break` is executed inside a loop.
The while and for loop handlers catch it and exit the loop.

**`ContinueSignal`**
Raised by `visit_ContinueNode` when `continue` is executed inside a loop.
The while and for loop handlers catch it and skip to the next iteration.

---

## The Type System

### MYSTRAL_TYPES Dictionary

```python
MYSTRAL_TYPES = {
    int:   'int',
    float: 'float',
    str:   'str',
    bool:  'bool',
    list:  'list',
    type(None): 'nil',
}
```

Maps Python's built-in types to Mystral's type name strings.
Used by `mystral_type()` to report what type a value is.

### mystral_type(val)

Returns the Mystral type name of any value as a string.
Special cases:
- If the value is a MystralInstance, returns the class name (e.g., 'Dog', 'Animal')
- If the value is a MystralFunction or Python callable, returns 'fn'
- If the value is a MystralList, returns 'list'
- Otherwise looks up the Python type in MYSTRAL_TYPES

This is what powers the `type()` built-in function in Mystral.

### type_coerce(value, hint)

This function enforces type hints. When a variable is declared with a type hint
like `let x: int = 5.9`, this function is called with the value and the hint.

What it does for each type:
- `int` — rejects booleans (bool is a subtype of int in Python, so we explicitly block it),
  converts floats to int by truncation, rejects anything else
- `float` — converts int to float, rejects booleans and other types
- `str` — only accepts strings, rejects everything else
- `bool` — only accepts booleans, rejects everything else
- `list` — only accepts MystralList instances

If the value doesn't match and can't be coerced, a TypeError is raised with a clear message.

---

## The Memory Manager

```python
class MemoryManager:
    def __init__(self):
        self._heap = {}      # maps object ID -> [object, reference_count]
        self._next_id = 1    # auto-incrementing ID counter
```

The MemoryManager implements reference-counting garbage collection.
Every MystralList and MystralInstance is registered on the heap when created.

### How Reference Counting Works

Every object on the heap has a reference count — a number that tracks how many
things are currently pointing to it. When that count drops to zero, the object
is no longer reachable and is deleted from the heap.

**`alloc(obj)`**
Registers a new object on the heap with a reference count of 1.
Returns the object's unique ID (oid). Called when a list or instance is created.

**`retain(oid)`**
Increments the reference count of an object.
Called when a new reference to the object is created (e.g., assigning it to another variable).

**`release(oid)`**
Decrements the reference count. If it reaches 0, the object is deleted from the heap.
This is automatic garbage collection — memory is freed as soon as nothing references it.

**`get(oid)`**
Retrieves an object from the heap by its ID.

**`stats()`**
Returns a string showing how many objects are currently on the heap.
Useful for debugging memory usage.

---

## Runtime Value Classes

These are the classes that represent Mystral values at runtime.

### MystralList

```python
class MystralList:
    def __init__(self, elements, memory):
        self.memory = memory
        self.oid = memory.alloc(self)   # register on heap
        self.elements = list(elements)  # Python list of values
```

Wraps a Python list and registers it with the memory manager.
The `oid` is the heap ID assigned by the memory manager.
`__repr__` formats the list for printing: `[1, 2, 3]`

### MystralFunction

```python
class MystralFunction:
    def __init__(self, name, params, body, closure, return_type=None):
        self.name = name
        self.params = params         # list of (name, type_hint) tuples
        self.body = body             # list of AST statement nodes
        self.closure = closure       # the Environment at the time of definition
        self.return_type = return_type
```

Represents a function value. Functions are first-class in Mystral — they can be
stored in variables, passed as arguments, and returned from other functions.

The `closure` field is the key to closures and lexical scoping. When a function is
defined, it captures a reference to the current environment. When it's called later,
it creates a new environment with the closure as its parent. This means the function
can access variables from the scope where it was defined, even if that scope no longer
exists on the call stack.

### MystralClass

```python
class MystralClass:
    def __init__(self, name, parent, methods, fields):
        self.name = name
        self.parent = parent     # another MystralClass or None
        self.methods = methods   # dict: method_name -> MystralFunction
        self.fields = fields     # dict: field_name -> default_value
```

Represents a class definition. Not an instance — the class itself.
Stored in the environment under the class name.
`parent` enables inheritance — when looking up a method, if it's not found
in this class, the search continues up the parent chain.

### MystralInstance

```python
class MystralInstance:
    def __init__(self, class_def, memory):
        self.class_def = class_def
        self.oid = memory.alloc(self)        # register on heap
        self.attrs = dict(class_def.fields)  # copy default fields
```

Represents a specific object created from a class with `new`.
`attrs` is a dictionary of the instance's attribute values, initialized
from the class's default fields and then populated by `init`.

**`get_method(name)`**
Walks up the inheritance chain to find a method by name.
Checks the instance's class first, then the parent class, then the grandparent, etc.
This is how method inheritance works.

---

## mystral_repr(val)

Converts any Mystral value to its string representation for printing.

- `None` → `'nil'`
- `True` → `'true'`
- `False` → `'false'`
- Floats that are whole numbers (like 2.0) → `'2'` (no unnecessary decimal point)
- Everything else → Python's str()

---

## The Environment Class

```python
class Environment:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent
```

The Environment is a scoped variable store — a dictionary of name → value mappings.
Environments are chained: each one has an optional parent environment.
This chain implements lexical scoping.

### Scope Chain

When you look up a variable, the environment first checks its own `vars` dict.
If not found, it asks its parent. The parent asks its parent, and so on.
This chain continues until either the variable is found or we run out of parents
(which means the variable is undefined).

```
Global Environment
  └── Function Environment (created when fn is called)
        └── Loop Environment (created for each for-loop iteration)
```

**`get(name)`**
Looks up a variable by walking up the scope chain.
Raises NameError if not found anywhere.

**`set(name, value)`**
Updates an existing variable. Walks up the chain to find where it was defined,
then updates it there. If not found anywhere, defines it in the current scope.
This is how reassignment works — `x = x + 1` updates the existing `x` wherever it lives.

**`define(name, value)`**
Always creates the variable in the current scope, regardless of whether it exists
in a parent scope. Used for function parameters, loop variables, and `let` declarations.

**`has(name)`**
Returns True if the variable exists anywhere in the scope chain.

---

## The Interpreter Class

```python
class Interpreter:
    def __init__(self):
        self.memory = MemoryManager()
        self.global_env = Environment()
        self._register_builtins()
```

Creates the memory manager, the global environment, and registers all built-in functions.

### Visitor Pattern

The interpreter uses the Visitor design pattern. Every AST node type has a corresponding
`visit_NodeTypeName` method. The `visit()` dispatcher uses Python's `getattr` to find
and call the right method dynamically:

```python
def visit(self, node, env):
    method = 'visit_' + type(node).__name__
    return getattr(self, method, self.no_visit)(node, env)
```

For example, visiting a `NumberNode` calls `visit_NumberNode`.
Visiting a `BinOpNode` calls `visit_BinOpNode`.
If no method exists for a node type, `no_visit` raises a RuntimeError.

---

## Built-in Functions

All built-in functions are registered in the global environment as Python callables.
They all receive a single `args` list parameter.

**`map(fn, list)`**
Applies `fn` to every element of `list` and returns a new list with the results.
Does not modify the original list.

**`filter(fn, list)`**
Returns a new list containing only elements for which `fn` returns a truthy value.

**`reduce(fn, list)`**
Combines all elements of `list` into a single value by repeatedly applying `fn`.
`fn` takes two arguments: the accumulated value and the current element.
Starts with the first element as the initial accumulator.

**`push(list, value)`**
Appends `value` to the end of `list`. Modifies the list in place and returns it.

**`pop(list)`**
Removes and returns the last element of `list`. Raises IndexError if empty.

**`len(list_or_string)`**
Returns the number of elements in a list, or the number of characters in a string.

**`get(list, index)`**
Returns the element at `index` in `list`. Same as `list[index]`.

**`set(list, index, value)`**
Sets the element at `index` in `list` to `value`. Same as `list[index] = value`.

**`range(stop)` / `range(start, stop)` / `range(start, stop, step)`**
Returns a MystralList of integers. Works like Python's range().

**`int(value)`** / **`float(value)`** / **`str(value)`** / **`bool(value)`**
Type conversion functions. Convert a value to the specified type.

**`type(value)`**
Returns the Mystral type name of `value` as a string.

---

## Key Visitor Methods Explained

### visit_AssignNode
Evaluates the right-hand expression, applies type coercion if a hint is present,
then stores the result in the environment.

### visit_BinOpNode
Evaluates both sides, then applies the operator.
Special cases:
- `and` and `or` short-circuit (right side not evaluated if result is determined by left)
- `+` on two lists concatenates them into a new list
- `+` where either side is a string converts both to strings and concatenates
- `/` checks for division by zero

### visit_IfNode
Iterates through the branches list. For each (condition, body) pair, evaluates the condition.
The first branch whose condition is truthy has its body executed.
If no branch matches, the else_body is executed.

### visit_WhileNode
Evaluates the condition before each iteration. If true, executes the body.
Catches BreakSignal to exit early, ContinueSignal to skip to the next iteration.

### visit_ForNode
Creates a new child environment for each iteration so the loop variable
doesn't leak into the outer scope. Iterates over MystralList elements or string characters.

### visit_FnDefNode
Creates a MystralFunction object capturing the current environment as the closure.
Stores it in the environment under the function name.
The function is not called here — it's just defined.

### visit_CallNode
Evaluates the callee expression to get the function value.
Evaluates all argument expressions.
Calls `_call_fn` with the function and arguments.

### _call_fn
The core function call mechanism:
1. If the callee is a Python callable (built-in), calls it directly with the args list.
2. If it's a MystralFunction, creates a new environment with the closure as parent,
   binds parameters to arguments (with type checking), executes the body,
   catches ReturnSignal to get the return value, applies return type coercion.

### visit_NewNode
Looks up the class in the environment.
Creates a MystralInstance (which registers it on the heap).
Evaluates constructor arguments.
Looks for an `init` method and calls it with `self` bound to the new instance.

### visit_GetAttrNode
For instances: checks `attrs` dict first, then walks the method chain.
For methods: returns a bound method — a Python closure that automatically
passes `self` as the first argument when called.
For lists: returns list method functions (push, pop, len, get, set, append).

### visit_SetAttrNode
For instances: directly sets the key in the instance's `attrs` dict.
This is how `self.name = "Rex"` works inside `init`.
