import subprocess
import sys

from input_parser import Command, Pipeline
from builtin_cmds import builtins_dict


def run_pipelines(dashi, cmds):
    """
    run a command given the shell object and an array of pipeline objects
    """

    for pipeline in cmds:
        print(pipeline)


def run_cmd(dashi, cmd):
    """
    run a command given the shell object and a command objects
    """

    name = cmd.argv[0]
    if name in builtins_dict:
        dashi.last_status = builtins_dict[name](dashi, cmd.argv[1:])
    else:
        try:
            # check=False means that a nonzero return code doesn't raise an error
            res = subprocess.run(cmd.argv, check=False)
            # return code can be negative if process was terminated by a signal
            # standard is 128 - code
            code = res.returncode
            dashi.last_status = 128 - code if code < 0 else code
        except FileNotFoundError:
            print(f"{name}: no such cmd")
            dashi.last_status = 127 # not found code
        except PermissionError:
            print(f"{name}: no permission")
            dashi.last_status = 126 # not executable code
        except KeyboardInterrupt:
            print()
            dashi.last_status = 130 # 128 + sigint code (2)


