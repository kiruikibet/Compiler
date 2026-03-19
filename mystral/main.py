#!/usr/bin/env python3
"""
Mystral - A simple programming language
Usage:
  python main.py           # interactive REPL
  python main.py file.ml   # run a .ml script file
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from lexer import Lexer
from parser import Parser
from interpreter import Interpreter


def run(source, interpreter):
    try:
        tokens = Lexer(source).tokenize()
        ast    = Parser(tokens).parse()
        return interpreter.run(ast)
    except (SyntaxError, NameError, TypeError, AttributeError,
            ZeroDivisionError, IndexError, ValueError, RuntimeError) as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")


def repl():
    print("Mystral v2.0  |  type 'exit' or 'quit' to leave")
    print("─" * 48)
    interp = Interpreter()
    buffer = []
    depth  = 0  # track open blocks

    BLOCK_OPEN  = {'if', 'while', 'for', 'fn', 'class'}
    BLOCK_CLOSE = {'end'}

    while True:
        try:
            prompt = "... " if buffer else ">>> "
            line   = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if line.strip() in ('exit', 'quit'):
            print("Bye!")
            break

        first_word = line.strip().split()[0] if line.strip() else ''

        if first_word in BLOCK_OPEN:
            depth += 1

        buffer.append(line)

        if first_word in BLOCK_CLOSE:
            depth -= 1

        if depth <= 0 and buffer:
            source = '\n'.join(buffer)
            buffer = []
            depth  = 0
            result = run(source, interp)
            if result is not None and not any(
                source.strip().startswith(k) for k in ('print', 'let', 'input', 'fn', 'class')
            ):
                from interpreter import mystral_repr
                print(mystral_repr(result))
        elif depth <= 0:
            if line.strip():
                result = run(line, interp)
                if result is not None and not any(
                    line.strip().startswith(k) for k in ('print', 'let', 'input', 'fn', 'class')
                ):
                    from interpreter import mystral_repr
                    print(mystral_repr(result))


def run_file(path):
    try:
        with open(path, 'r') as f:
            source = f.read()
    except FileNotFoundError:
        print(f"File not found: {path}")
        sys.exit(1)

    interp = Interpreter()
    run(source, interp)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        run_file(sys.argv[1])
    else:
        repl()
