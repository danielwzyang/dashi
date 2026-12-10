from builtin_cmds import builtins_dict


def run_cmd(dashi, cmd):
    """
    run a command given the shell object and command object
    """

    name = cmd.argv[0]
    if name in builtins_dict:
        builtins_dict[name](dashi, cmd.argv[1:])

