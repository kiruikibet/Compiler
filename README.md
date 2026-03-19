# Mystral Programming Language

Mystral is a custom interpreted programming language written in Python.
It supports imperative and functional programming, a type system, classes with inheritance,
lists, lambdas, and automatic memory management.

---

## How the Language Works (Pipeline)

When you run a Mystral program, your source code goes through three stages:

```
Your .ml file
      |
   lexer.py      Breaks text into tokens (words, numbers, symbols)
      |
  parser.py      Builds a tree structure (AST) from the tokens
      |
interpreter.py   Walks the tree and executes it
      |
   Output
```

Each stage is documented in detail in the `docs/` folder:
- `docs/LEXER.md` — how the tokenizer works
- `docs/PARSER.md` — how the AST is built, all node types explained
- `docs/INTERPRETER.md` — how execution works, type system, memory manager
- `docs/MAIN.md` — how the entry point and REPL work

---

## Requirements

Python 3.6 or higher. Check with:
```
python --version
```

---

## Project Structure

```
mystral/
  main.py          entry point — run this file
  lexer.py         tokenizer
  parser.py        AST builder
  interpreter.py   executor, type system, memory manager
  example.ml       full feature showcase
docs/
  LEXER.md         deep explanation of lexer.py
  PARSER.md        deep explanation of parser.py
  INTERPRETER.md   deep explanation of interpreter.py
  MAIN.md          deep explanation of main.py
README.md          this file — language reference and how to run
```

---

## How to Run

### Option 1 — Run from inside the project folder

Open a terminal, navigate to your project folder, then run:

```
python mystral/main.py your_program.ml
```

Example:
```
python mystral/main.py mystral/example.ml
```

### Option 2 — Run from anywhere on your PC

You do NOT need to be in the project folder. Just give the full paths:

```
python C:\Users\ADMIN\Desktop\planguag\mystral\main.py C:\Users\ADMIN\Desktop\myprogram.ml
```

Or if your program file is in the same folder as main.py:
```
python C:\Users\ADMIN\Desktop\planguag\mystral\main.py C:\Users\ADMIN\Desktop\planguag\mystral\myprogram.ml
```

The rule is simple:
- The `mystral/` folder must stay intact (all 4 .py files together)
- Your `.ml` program files can be anywhere on your PC
- Always point to `main.py` as the first argument and your `.ml` file as the second

### Option 3 — Interactive REPL

Run with no file argument to get a live prompt:
```
python mystral/main.py
```

Type code line by line. Type `exit` or `quit` to leave.

---

## Writing Your Own Programs

1. Create a new file with a `.ml` extension anywhere on your PC
2. Write your Mystral code in it (see the full syntax reference below)
3. Run it: `python mystral/main.py path\to\your\program.ml`

---

## Full Syntax Reference

---

### Comments

Comments start with `#` and go to the end of the line.
They are completely ignored by the language.

```
# This is a comment
let x = 5  # this is also a comment
```

---

### Variables

Use `let` to declare a variable for the first time.
After that, reassign without `let`.

```
let name = "Alice"
let age = 30
let score = 9.5
let active = true
let nothing = nil

# reassign
age = age + 1
name = "Bob"
```

Variables can hold any type. Once declared, they can be reassigned to any value.

---

### Type Hints

You can optionally declare the expected type of a variable using `:` after the name.
If the value doesn't match, Mystral will raise a type error.

```
let x: int   = 10
let y: float = 3.14
let s: str   = "hello"
let b: bool  = true
let nums: list = [1, 2, 3]
```

Available type hints: `int`  `float`  `str`  `bool`  `list`

Type hints are enforced at assignment time. A float assigned to an `int` variable
is automatically truncated. Anything else that doesn't match raises an error.

---

### Data Types

| Type    | Example values              | Notes                          |
|---------|-----------------------------|--------------------------------|
| int     | `0`, `42`, `-7`             | whole numbers                  |
| float   | `3.14`, `-0.5`, `100.0`     | decimal numbers                |
| str     | `"hello"`, `""`             | text, always double quotes     |
| bool    | `true`, `false`             | lowercase only                 |
| list    | `[1, 2, 3]`, `[]`           | ordered collection             |
| nil     | `nil`                       | absence of value               |

---

### Math Operators

| Operator | Meaning            | Example         | Result |
|----------|--------------------|-----------------|--------|
| `+`      | addition           | `5 + 3`         | `8`    |
| `-`      | subtraction        | `10 - 4`        | `6`    |
| `*`      | multiplication     | `3 * 4`         | `12`   |
| `/`      | division           | `10 / 4`        | `2.5`  |
| `%`      | remainder/modulo   | `10 % 3`        | `1`    |
| `**`     | exponentiation     | `2 ** 8`        | `256`  |

Operator precedence (highest first): `**` → `* / %` → `+ -`
Use parentheses to override: `(2 + 3) * 4` = `20`

`**` is right-associative: `2 ** 3 ** 2` = `2 ** 9` = `512`

---

### String Operations

Strings use double quotes only. Single quotes are not supported.

```
let first = "Hello"
let second = "World"
print first + " " + second    # Hello World
```

The `+` operator concatenates strings. If one side is a string and the other is a number,
the number is automatically converted to a string.

```
let age = 25
print "Age: " + age    # Age: 25
```

Access individual characters by index:
```
let word = "hello"
print word[0]    # h
print word[4]    # o
```

Get the length of a string:
```
print len("hello")    # 5
```

Escape sequences inside strings:
- `\n` — newline
- `\t` — tab
- `\"` — literal double quote
- `\\` — literal backslash

---

### Comparison Operators

| Operator | Meaning              |
|----------|----------------------|
| `==`     | equal to             |
| `!=`     | not equal to         |
| `<`      | less than            |
| `>`      | greater than         |
| `<=`     | less than or equal   |
| `>=`     | greater than or equal|

These return `true` or `false`.

```
print 5 == 5     # true
print 5 != 3     # true
print 10 > 20    # false
```

---

### Logical Operators

| Operator | Meaning                          |
|----------|----------------------------------|
| `and`    | true if both sides are true      |
| `or`     | true if at least one side is true|
| `not`    | flips true to false and vice versa|

```
print true and false    # false
print true or false     # true
print not true          # false
```

`and` and `or` use short-circuit evaluation:
- `false and expr` — `expr` is never evaluated
- `true or expr` — `expr` is never evaluated

---

### Print

Print any value to the screen.

```
print "Hello, World!"
print 42
print 3.14
print true
print nil
print x + y
print "Result: " + (a * b)
```

---

### Input

Read a value from the user. The value is stored in the named variable.
An optional prompt string is displayed to the user.

```
input name "What is your name? "
input age "Enter your age: "
input x
```

Input automatically converts to `int` if the user types a whole number,
to `float` if they type a decimal, otherwise it stays as a `str`.

---

### If / Elif / Else

```
if condition
  # statements
elif other_condition
  # statements
else
  # statements
end
```

Rules:
- Every `if` block must end with `end`
- `elif` and `else` are optional
- You can have as many `elif` branches as you want
- Only the first matching branch executes

```
if score >= 90
  print "A"
elif score >= 80
  print "B"
elif score >= 70
  print "C"
else
  print "F"
end
```

---

### While Loop

Repeats the body as long as the condition is true.

```
while condition
  # statements
end
```

```
let i = 0
while i < 5
  print i
  i = i + 1
end
```

Use `break` to exit the loop immediately:
```
while true
  input x "Enter number (0 to stop): "
  if x == 0
    break
  end
  print x * 2
end
```

Use `continue` to skip the rest of the current iteration and go back to the condition check:
```
let i = 0
while i < 10
  i = i + 1
  if i % 2 == 0
    continue
  end
  print i    # only prints odd numbers
end
```

---

### For Loop

Iterates over every element in a list or every character in a string.

```
for variable in iterable
  # statements
end
```

```
let fruits = ["apple", "banana", "cherry"]
for fruit in fruits
  print fruit
end
```

With `range()`:
```
for i in range(5)          # 0, 1, 2, 3, 4
  print i
end

for i in range(1, 6)       # 1, 2, 3, 4, 5
  print i
end

for i in range(0, 10, 2)   # 0, 2, 4, 6, 8
  print i
end
```

Over a string:
```
for ch in "hello"
  print ch    # prints each character
end
```

`break` and `continue` work inside for loops too.

---

### Functions

Define a function with `fn`. Call it by name with parentheses.

```
fn functionName(param1, param2)
  # statements
  return value
end
```

```
fn greet(name)
  print "Hello, " + name + "!"
end

greet("Alice")
```

With type hints on parameters and return type:
```
fn add(a: int, b: int) -> int
  return a + b
end

print add(3, 4)    # 7
```

Functions without a `return` statement return `nil`.
`return` with no value also returns `nil`.

Functions are first-class values — you can store them in variables:
```
fn double(x)
  return x * 2
end

let f = double
print f(5)    # 10
```

Recursive functions work naturally:
```
fn factorial(n: int) -> int
  if n <= 1
    return 1
  end
  return n * factorial(n - 1)
end

print factorial(10)    # 3628800
```

---

### Lambda (Anonymous Functions)

A lambda is a short, unnamed function defined in a single expression.

```
lambda param1, param2: expression
```

```
let double = lambda x: x * 2
print double(5)    # 10

let add = lambda a, b: a + b
print add(3, 4)    # 7

let always42 = lambda: 42
print always42()   # 42
```

Lambdas are most useful when passed directly to `map`, `filter`, or `reduce`.

---

### Lists

An ordered collection of values. Values can be of any type and can be mixed.

```
let nums = [1, 2, 3, 4, 5]
let mixed = [1, "hello", true, nil]
let empty = []
```

Access by index (zero-based):
```
print nums[0]    # 1
print nums[4]    # 5
```

Assign by index:
```
nums[0] = 99
```

Concatenate two lists with `+`:
```
let a = [1, 2, 3]
let b = [4, 5, 6]
let c = a + b    # [1, 2, 3, 4, 5, 6]
```

Built-in list functions:

| Function          | What it does                                      |
|-------------------|---------------------------------------------------|
| `len(list)`       | returns the number of elements                    |
| `push(list, val)` | appends val to the end, returns the list          |
| `pop(list)`       | removes and returns the last element              |
| `get(list, i)`    | returns element at index i (same as list[i])      |
| `set(list, i, v)` | sets element at index i to v (same as list[i]=v)  |

Or use dot syntax:
```
nums.push(6)
let last = nums.pop()
print nums.len()
```

---

### Functional Programming

#### map(fn, list)

Applies a function to every element and returns a new list.
The original list is not modified.

```
let nums = [1, 2, 3, 4, 5]
let doubled = map(lambda x: x * 2, nums)
print doubled    # [2, 4, 6, 8, 10]
```

#### filter(fn, list)

Returns a new list containing only elements for which the function returns true.

```
let evens = filter(lambda x: x % 2 == 0, nums)
print evens    # [2, 4]
```

#### reduce(fn, list)

Combines all elements into a single value.
The function takes two arguments: the accumulated result and the current element.

```
let total = reduce(lambda a, b: a + b, nums)
print total    # 15

let product = reduce(lambda a, b: a * b, nums)
print product  # 120
```

You can use named functions too:
```
fn multiply(a, b)
  return a * b
end

let product = reduce(multiply, [1, 2, 3, 4, 5])
print product    # 120
```

---

### Classes

Define a class with `class`. Create instances with `new`.

```
class ClassName
  fn init(self, param1, param2)
    self.field1 = param1
    self.field2 = param2
  end

  fn methodName(self)
    # use self.field1, self.field2
  end
end

let obj = new ClassName(arg1, arg2)
obj.methodName()
print obj.field1
```

Rules for classes:
- `self` must be the first parameter of every method
- `init` is the constructor — called automatically when you use `new`
- `init` is optional — if not defined, the object is created with no attributes
- Set attributes with `self.name = value` inside methods
- Read attributes with `self.name` or `obj.name` from outside

```
class Dog
  fn init(self, name: str, breed: str)
    self.name = name
    self.breed = breed
    self.tricks = []
  end

  fn learn(self, trick: str)
    push(self.tricks, trick)
    print self.name + " learned " + trick
  end

  fn perform(self)
    for trick in self.tricks
      print self.name + " performs: " + trick
    end
  end
end

let rex = new Dog("Rex", "Labrador")
rex.learn("sit")
rex.learn("shake")
rex.perform()
print rex.name
```

---

### Inheritance

A class can inherit from another class using parentheses after the class name.

```
class Parent
  fn greet(self)
    print "Hello from Parent"
  end
end

class Child(Parent)
  fn greet(self)
    print "Hello from Child"
  end

  fn extra(self)
    print "Child-only method"
  end
end

let c = new Child()
c.greet()    # Hello from Child
c.extra()    # Child-only method
```

If a method is not found in the child class, Mystral automatically looks in the parent class.
This is method inheritance.

```
class Animal
  fn init(self, name: str)
    self.name = name
  end

  fn speak(self)
    print self.name + " makes a sound"
  end
end

class Cat(Animal)
  fn speak(self)
    print self.name + " says Meow"
  end
end

class Dog(Animal)
  fn speak(self)
    print self.name + " says Woof"
  end

  fn fetch(self)
    print self.name + " fetches the ball"
  end
end

let cat = new Cat("Whiskers")
let dog = new Dog("Rex")

cat.speak()    # Whiskers says Meow
dog.speak()    # Rex says Woof
dog.fetch()    # Rex fetches the ball
```

---

### Type Checking at Runtime

Use `type(value)` to get the type name of any value as a string.

```
print type(42)          # int
print type(3.14)        # float
print type("hello")     # str
print type(true)        # bool
print type([1,2,3])     # list
print type(nil)         # nil
print type(myDog)       # Dog  (the class name)
```

---

### Type Conversion

Convert between types using built-in functions:

```
let n = int("42")        # string to int -> 42
let f = float(10)        # int to float -> 10.0
let s = str(3.14)        # float to string -> "3.14"
let b = bool(0)          # 0 -> false, anything else -> true
```

---

### Built-in Functions Summary

| Function              | Description                                      |
|-----------------------|--------------------------------------------------|
| `print expr`          | print a value (statement, not a function)        |
| `input var "prompt"`  | read user input into var (statement)             |
| `len(x)`              | length of list or string                         |
| `push(list, val)`     | append to list                                   |
| `pop(list)`           | remove and return last element                   |
| `get(list, i)`        | get element at index                             |
| `set(list, i, val)`   | set element at index                             |
| `range(n)`            | list of ints from 0 to n-1                       |
| `range(a, b)`         | list of ints from a to b-1                       |
| `range(a, b, step)`   | list of ints from a to b-1 stepping by step      |
| `map(fn, list)`       | apply fn to each element, return new list        |
| `filter(fn, list)`    | keep elements where fn returns true              |
| `reduce(fn, list)`    | fold list into single value using fn             |
| `int(x)`              | convert to integer                               |
| `float(x)`            | convert to float                                 |
| `str(x)`              | convert to string                                |
| `bool(x)`             | convert to boolean                               |
| `type(x)`             | return type name as string                       |

---

### Reserved Keywords

These words cannot be used as variable or function names:

```
let      print    input    if       else     elif
while    for      in       end      and      or
not      fn       return   class    new      self
true     false    nil      lambda   map      filter
reduce   int      float    str      bool     list
type     break    continue
```

---

## Common Rules and Mistakes

- Every `if`, `while`, `for`, `fn`, and `class` block MUST end with `end`
- Use `let` the first time you create a variable. After that, just assign directly.
- Strings MUST use double quotes `"hello"` — single quotes are not supported
- `self` must be the first parameter in every class method
- `input` is a statement, not a function: `input x "prompt"` not `x = input("prompt")`
- `print` is a statement, not a function: `print x` not `print(x)`
- List indexes start at 0, not 1
- You cannot use a variable before declaring it with `let`
- Division by zero raises an error
- `break` and `continue` only work inside loops

---

## Example Programs

### FizzBuzz
```
for i in range(1, 31)
  if i % 15 == 0
    print "FizzBuzz"
  elif i % 3 == 0
    print "Fizz"
  elif i % 5 == 0
    print "Buzz"
  else
    print i
  end
end
```

### Fibonacci
```
fn fib(n: int) -> int
  if n <= 1
    return n
  end
  return fib(n - 1) + fib(n - 2)
end

for i in range(10)
  print fib(i)
end
```

### Simple Calculator
```
input a "First number: "
input b "Second number: "
input op "Operation (+, -, *, /): "

if op == "+"
  print a + b
elif op == "-"
  print a - b
elif op == "*"
  print a * b
elif op == "/"
  if b == 0
    print "Cannot divide by zero"
  else
    print a / b
  end
else
  print "Unknown operation"
end
```

### Stack using a Class
```
class Stack
  fn init(self)
    self.data = []
  end

  fn push(self, val)
    push(self.data, val)
  end

  fn pop(self)
    return pop(self.data)
  end

  fn peek(self)
    let n = len(self.data)
    return self.data[n - 1]
  end

  fn size(self)
    return len(self.data)
  end
end

let s = new Stack()
s.push(10)
s.push(20)
s.push(30)
print s.peek()    # 30
print s.pop()     # 30
print s.size()    # 2
```

### Functional Pipeline
```
let numbers = range(1, 11)

let result = map(
  lambda x: x * x,
  filter(lambda x: x % 2 != 0, numbers)
)

print result    # squares of odd numbers: [1, 9, 25, 49, 81]

let sum = reduce(lambda a, b: a + b, result)
print "Sum of odd squares: " + sum    # 165
```
