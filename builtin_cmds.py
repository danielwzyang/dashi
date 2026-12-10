import os


def handle_exit(dashi, args):
    """
    handle builtin command
    $ exit [code]
    """

    n = len(args)
    if n > 1:
        print("too many arguments")
        return 
    
    code = 0
    if args:
        try:
            code = int(args[0])
        except ValueError:
            print("exit: argument must be an integer (exit code)")
            return
    
    dashi.alive = False
    dashi.exit_code = code

def handle_cd(dashi, args):
    """
    handle builtin command
    $ cd [destination]
    """

    n = len(args)
    if n > 1:
        print("too many arguments")
        return

    path = args[0] if args else "~"
    try:
        os.chdir(os.path.expanduser(path))
    except FileNotFoundError:
        print(f"cd: no such file or directory: {path}")
    except NotADirectoryError:
        print(f"cd: not a directory: {path}")
    except PermissionError:
        print(f"cd: permission denied: {path}")

builtins_dict = {
    "exit": handle_exit,
    "cd": handle_cd,
}


