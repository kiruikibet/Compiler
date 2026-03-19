# How Mystral Runs — From `python main.py` to Just `mystral`

This document explains everything that happened behind the scenes to make Mystral
run like a real installed language on your PC. It covers why you had to type `python`
at first, what PATH is, what the shell does when you type a command, what we created
to fix it, and exactly what happens every time you now type `mystral myfile.ml`.

---

## Why You Had to Type `python` at First

When Mystral was first built, the only way to run it was:

```
python mystral/main.py myfile.ml
```

There are two parts to that command:

**`python`** — this is the Python interpreter. It's a program installed on your computer
that knows how to read and execute `.py` files. When you type `python`, your computer
finds the Python program and launches it.

**`mystral/main.py`** — this is the argument you pass to Python. You're telling Python:
"please read this file and run it." Python opens `main.py`, reads the code inside,
and executes it.

**`myfile.ml`** — this is the argument you pass to `main.py`. Inside `main.py`,
the code reads `sys.argv[1]` to get this filename, opens it, and runs it through
the Mystral pipeline.

So the full chain was:
```
You type a command
  → Shell finds Python
    → Python runs main.py
      → main.py reads your .ml file
        → Mystral executes it
```

The problem with this is that Mystral is not a recognized command on your system.
Your computer had no idea what `mystral` meant. It only knew about `python` because
Python was installed and registered as a system command. Mystral was just a folder
of Python scripts sitting on your Desktop — nothing more.

---

## What the Shell Is and How It Finds Commands

When you open a terminal (Git Bash, PowerShell, CMD) and type a command,
you are talking to a program called a shell. The shell's job is to:

1. Read what you typed
2. Figure out what program you want to run
3. Find that program on your computer
4. Launch it

The key question is step 3 — how does the shell FIND the program?

It uses something called the PATH.

---

## What PATH Is

PATH is an environment variable — a named piece of information that your operating
system keeps in memory and makes available to every program and terminal session.

PATH contains a list of folder locations on your computer, separated by semicolons
(on Windows) or colons (on Linux/Mac/Git Bash).

Example of what PATH might look like:
```
C:\Windows\System32;C:\Python311;C:\Program Files\Git\bin
```

When you type a command like `python`, the shell does this:
1. Looks in `C:\Windows\System32` — is there a file called `python.exe` here? No.
2. Looks in `C:\Python311` — is there a file called `python.exe` here? Yes! Run it.

If the shell goes through every folder in PATH and finds nothing, it says:
"command not found" — which is exactly the error you saw at first with `mystral`.

Python was already in PATH because the Python installer added it automatically.
Mystral was not in PATH because nothing had registered it yet.

---

## Why `mystral` Was Not Recognized at First

When you typed:
```
mystral myfile.ml
```

The shell searched every folder listed in PATH looking for a file called `mystral`
or `mystral.exe` or `mystral.bat`. It found nothing because the folder containing
your Mystral project was not in PATH.

That's the entire reason for the error:
```
bash: mystral: command not found
```

The shell wasn't saying Mystral is broken. It was saying: "I don't know where to
look for something called mystral."

---

## What We Created to Fix It

### The Problem with Running Python Scripts Directly

A `.py` file is not an executable program by itself. It's a text file containing
Python code. To run it, you always need to invoke Python first and hand it the file.
That's why `python main.py` works but just `main.py` doesn't.

To make `mystral` a real command, we needed to create a wrapper — a small script
that the shell CAN run directly, which then calls Python and passes it `main.py`.

### mystral.bat (for CMD and PowerShell on Windows)

```bat
@echo off
python "%~dp0mystral\main.py" %*
```

This is a Windows batch file. Here's what each part does:

- `@echo off` — stops the terminal from printing each command as it runs (keeps output clean)
- `python` — calls the Python interpreter
- `"%~dp0mystral\main.py"` — `%~dp0` is a special batch variable that expands to the
  folder where the `.bat` file itself lives. So no matter where you run it from,
  it always finds `main.py` in the right place.
- `%*` — passes ALL arguments you typed after `mystral` directly to `main.py`.
  So `mystral print.ml` becomes `python .../main.py print.ml` automatically.

### mystral.sh (for Git Bash)

```bash
#!/bin/bash
python "$(dirname "$0")/mystral/main.py" "$@"
```

This is a bash shell script. Here's what each part does:

- `#!/bin/bash` — called a "shebang". It tells the operating system which interpreter
  to use to run this script. When you execute `mystral.sh`, the OS reads this line
  first and knows to use bash to run the rest of the file.
- `python` — calls the Python interpreter
- `"$(dirname "$0")"` — `$0` is the path to the script itself. `dirname` strips the
  filename and gives just the folder. So this always resolves to the folder where
  `mystral.sh` lives, regardless of where you run it from.
- `"/mystral/main.py"` — appended to the folder path to get the full path to `main.py`
- `"$@"` — passes ALL arguments you typed after `mystral` to `main.py`.
  `$@` in bash means "all arguments". So `mystral print.ml` becomes
  `python .../main.py print.ml`.

---

## How We Made It Work from Anywhere — The Alias

In Git Bash, we added this line to `~/.bashrc`:

```bash
alias mystral="~/Desktop/planguag/mystral.sh"
```

### What ~/.bashrc Is

`.bashrc` is a configuration file that Git Bash reads and executes every time
you open a new terminal. It's a bash script that runs automatically in the background
before you see the prompt. It's used to set up your environment — defining aliases,
setting environment variables, customizing the prompt, etc.

The `~` means your home directory (`C:\Users\ADMIN` on your PC).
So `~/.bashrc` is at `C:\Users\ADMIN\.bashrc`.

### What an Alias Is

An alias is a shortcut — a custom command name that maps to a longer command.

```bash
alias mystral="~/Desktop/planguag/mystral.sh"
```

This tells bash: "whenever I type `mystral`, replace it with `~/Desktop/planguag/mystral.sh`".

So when you type:
```
mystral print.ml
```

Bash internally expands it to:
```
~/Desktop/planguag/mystral.sh print.ml
```

Which then runs the shell script, which calls Python, which runs `main.py`,
which runs your `.ml` file.

### Why `source ~/.bashrc` Was Needed

After editing `.bashrc`, the change only takes effect in NEW terminal sessions.
The currently open terminal already loaded `.bashrc` when it started and won't
re-read it automatically.

`source ~/.bashrc` forces the current terminal to re-read and re-execute `.bashrc`
right now, making the alias available immediately without reopening the terminal.

---

## The Full Chain — What Happens When You Type `mystral print.ml`

Here is the complete sequence of events, step by step:

```
1. You type: mystral print.ml
   └── Bash reads the command

2. Bash checks its alias table
   └── Finds: mystral = ~/Desktop/planguag/mystral.sh
   └── Expands to: ~/Desktop/planguag/mystral.sh print.ml

3. Bash executes mystral.sh
   └── Reads the shebang: #!/bin/bash
   └── Runs the script with bash

4. mystral.sh runs:
   python "~/Desktop/planguag/mystral/main.py" "print.ml"
   └── $@ expands to: print.ml
   └── dirname resolves the script's folder

5. Python launches and reads main.py
   └── sys.path.insert(0, ...) adds the mystral/ folder to Python's module path
   └── Imports Lexer, Parser, Interpreter

6. main.py reads sys.argv
   └── sys.argv[1] = "print.ml"
   └── Calls run_file("print.ml")

7. run_file() opens print.ml and reads its contents as a string

8. run() is called with the source code string
   └── Lexer tokenizes the source → list of tokens
   └── Parser builds the AST → tree of nodes
   └── Interpreter walks the AST → executes your program

9. Output appears in your terminal
```

---

## Why `cd` into the Folder Makes It Easier

When you `cd ~/Desktop/project` and then type `mystral print.ml`,
you don't need to type the full path to `print.ml` because the shell
automatically looks for files relative to your current working directory.

`print.ml` is shorthand for `./print.ml` — the file called `print.ml`
in whatever folder you're currently in.

If you didn't `cd` first, you'd have to type the full path:
```
mystral ~/Desktop/project/print.ml
```

`cd` just saves you from typing the folder path every time.

---

## Summary of What Changed

| Before | After |
|--------|-------|
| Had to type `python mystral/main.py file.ml` | Just type `mystral file.ml` |
| Had to be in the project folder | Can be anywhere |
| Python was the entry point | `mystral` is the entry point |
| No wrapper script existed | `mystral.sh` wraps the Python call |
| `.bashrc` had no alias | `.bashrc` defines `mystral` as an alias |
| Shell didn't know what `mystral` meant | Shell resolves `mystral` via the alias |

The language itself didn't change at all. The Mystral pipeline (lexer → parser → interpreter)
is identical. What changed is the layer between you and the pipeline — we added a wrapper
script and an alias so the shell can find and launch Mystral without you having to
manually invoke Python every time.

This is exactly how every real programming language works. When you type `python`,
`node`, `ruby`, or `go`, you're doing the same thing — calling a wrapper or executable
that was registered during installation. We just did the same thing manually for Mystral.
