import os
import sys


def handle_exit(dashi, args):
    """
    handle builtin command
    $ exit [code]
    """

    if len(args) > 1:
        print("exit: too many arguments", file=sys.stderr)
        return 1
    
    code = 0
    if args:
        try:
            code = int(args[0])
        except ValueError:
            print("exit: argument must be an integer (exit code)", file=sys.stderr)
            return 1
    
    dashi.alive = False
    dashi.exit_code = code

    return 0

def handle_cd(dashi, args):
    """
    handle builtin command
    $ cd [destination]
    """

    if len(args) > 1:
        print("cd: too many arguments", file=sys.stderr)
        return 1

    path = args[0] if args else "~"
    try:
        os.chdir(os.path.expanduser(path))
        return 0
    except FileNotFoundError:
        print(f"cd: no such file or directory: {path}", file=sys.stderr)
    except NotADirectoryError:
        print(f"cd: not a directory: {path}", file=sys.stderr)
    except PermissionError:
        print(f"cd: permission denied: {path}", file=sys.stderr)

    return 1

def handle_history(dashi, args):
    """
    handle history
    $ history [count]
    """

    if len(args) > 1:
        print("history: too many arguments", file=sys.stderr)
        return 1

    start = 0
    if args:
        try:
            # show args[0] latest logs or all logs
            count = int(args[0])
            if count < 0:
                print("history: argument must be non-negative (count)", file=sys.stderr)
                return 1

            start = max(0, len(dashi.history) - count)
        except ValueError:
            print("history: argument must be an integer (count)", file=sys.stderr)
            return 1

    for i in range(start, len(dashi.history)):
        print(f"{i + 1:>5} {dashi.history[i]}" )

    return 0
    
builtins_dict = {
    "exit": handle_exit,
    "cd": handle_cd,
    "history": handle_history,
}

