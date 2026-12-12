import getpass
import os
import readline
import socket
import sys

from cmds import run_cmd, run_pipelines
from input_parser import parse_line


class Dashi:
    """
    the main class that handles the entire shell
    start the shell with the start_repl() method
    """

    def __init__(self):
        """
        initialize shell state
        """

        self.alive = True # controls the repl loop
        self.exit_code = 0 # exit code that returns
        self.history = [] # command history
        self.last_status = 0

        # readline keeps a separate history than dashi by default; update manually to match
        readline.set_auto_history(False) 

    def prompt(self):
        """
        returns the prompt string at the start of every line
        """

        user = getpass.getuser()
        hostname = socket.gethostname()
        cwd = os.getcwd()
        home = os.path.expanduser("~")

        # replace /home/<user> with ~ and /home/<user>/... with ~/...
        # only the two cases above to avoid case of /home/<user>.../ e.g. /home/daniel123/
        if cwd == home:
            cwd = "~"
        elif cwd.startswith(home + os.sep):
            cwd = "~" + cwd[len(home):]

        return f"{user}@{hostname} {cwd} $ "

    def start_repl(self):
        """
        starts main repl loop that handles all input
        """

        while self.alive:
            try:
                line = input(self.prompt()).strip()
            except EOFError: # ctrl d
                print()
                sys.exit(self.last_status) # bash exits on last command's status
            except KeyboardInterrupt: # ctrl c (not for child processes)
                print()
                dashi.last_status = 130 # see cmds.py for code info
                continue
            
            try:
                pipelines = parse_line(line)  
            except ValueError as value_e: # quote open or trailing backslash
                print(value_e)
                continue

            if not pipelines:
                continue

            self.history.append(line)
            readline.add_history(line)

            run_pipelines(self, pipelines)

        sys.exit(self.exit_code)
            

if __name__ == "__main__":
    dashi = Dashi()
    dashi.start_repl()

