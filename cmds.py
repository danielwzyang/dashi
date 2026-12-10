
def run_cmd(dashi, cmd):
    name = cmd.argv[0]
    if name in builtins_dict:
        builtins_dict[name](dashi, cmd.argv[1:])

def handle_exit(dashi, args):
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

builtins_dict = {
    "exit": handle_exit
}

