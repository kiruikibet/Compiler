# main.py — The Entry Point

## What Does main.py Do?

`main.py` is the front door of Mystral. It is the only file you ever run directly.
It connects the lexer, parser, and interpreter together and provides two ways to use the language:

1. Run a `.ml` script file
2. Use the interactive REPL (Read-Eval-Print Loop)

---

## sys.path Setup

```python
sys.path.insert(0, os.path.dirname(__file__))
```

This line adds the `mystral/` folder to Python's module search path.
Without it, Python wouldn't know where to find `lexer.py`, `parser.py`, and `interpreter.py`
when you run the script from a different directory.

`os.path.dirname(__file__)` gets the folder that `main.py` lives in.
`sys.path.insert(0, ...)` puts it at the front of the search path so it's checked first.

This is what allows you to run `python mystral/main.py` from any directory
and have the imports work correctly.

---

## The run() Function

```python
def run(source, interpreter):
    try:
        tokens = Lexer(source).tokenize()
        ast    = Parser(tokens).parse()
        return interpreter.run(ast)
    except (...) as e:
        print(f"Error: {e}")
```

This is the core pipeline function. It takes a string of source code and an Interpreter instance.

Step by step:
1. `Lexer(source).tokenize()` — converts the source string into a list of tokens
2. `Parser(tokens).parse()` — converts the token list into an AST
3. `interpreter.run(ast)` — walks the AST and executes it

The same `interpreter` instance is reused across multiple calls (especially in the REPL).
This is important — it means variables defined in one line persist to the next.

All common errors are caught and printed with a clean "Error: ..." message
instead of a Python traceback. This gives users a friendly experience.

---

## The run_file() Function

```python
def run_file(path):
    with open(path, 'r') as f:
        source = f.read()
    interp = Interpreter()
    run(source, interp)
```

Opens a `.ml` file, reads its entire contents as a string, creates a fresh Interpreter,
and runs the source through the pipeline.

If the file doesn't exist, it prints a helpful message and exits with code 1
(the standard Unix convention for "something went wrong").

---

## The repl() Function

The REPL (Read-Eval-Print Loop) is the interactive mode.
It lets you type Mystral code one line at a time and see results immediately.

### How the REPL Works

```python
interp = Interpreter()
buffer = []
depth  = 0
```

A single Interpreter is created and reused for the entire session.
This means all variables, functions, and classes you define persist
until you type `exit`.

`buffer` accumulates lines for multi-line blocks.
`depth` tracks how many open blocks are currently pending.

### Block Detection

```python
BLOCK_OPEN  = {'if', 'while', 'for', 'fn', 'class'}
BLOCK_CLOSE = {'end'}
```

When you type a line starting with `if`, `while`, `for`, `fn`, or `class`,
the depth counter increases and the REPL switches to `...` prompt,
showing you that it's waiting for more lines.

When you type `end`, the depth decreases. When depth reaches 0,
the entire buffered block is sent to `run()` as one complete piece of source code.

### The Prompts

- `>>>` — ready for a new statement
- `...` — inside a multi-line block, waiting for more lines

### Auto-Print

In the REPL, if an expression produces a value and the line doesn't start with
`print`, `let`, `input`, `fn`, or `class`, the value is automatically printed.
This lets you use the REPL like a calculator:
```
>>> 2 + 2
4
>>> "hello"
hello
```

### Exiting

Type `exit` or `quit` to leave the REPL.
Pressing Ctrl+C or Ctrl+D (EOF) also exits cleanly.

---

## The Entry Point

```python
if __name__ == '__main__':
    if len(sys.argv) > 1:
        run_file(sys.argv[1])
    else:
        repl()
```

`sys.argv` is the list of command-line arguments.
`sys.argv[0]` is always the script name itself (`main.py`).
`sys.argv[1]` (if it exists) is the first argument — the file path.

So:
- `python mystral/main.py` → no extra argument → starts the REPL
- `python mystral/main.py myprogram.ml` → has an argument → runs the file
