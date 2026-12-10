import os
import sys

from cmds import run_cmd
from parser import parse_line


class Dashi:
    """the main class that handles the entire shell
    start the shell with the start_repl() method
    """

    def __init__(self):
        self.alive = True
        self.exit_code = 0
        self.history = []

    def prompt(self):
        return f"{os.getcwd()} $ "

    def start_repl(self):
        while self.alive:
            try:
                line = input(self.prompt()).strip()
            except EOFError:
                print()
                return
            except KeyboardInterrupt:
                print()
                continue
            
            self.history.append(line)

            try:
                cmd = parse_line(line)  
            except ValueError as value_e:
                print(value_e)
                continue

            if cmd is None:
                continue

            run_cmd(self, cmd)

        sys.exit(self.exit_code)
            

if __name__ == "__main__":
    dashi = Dashi()
    dashi.start_repl()
