import os

from parser import parse_line


class Dashi:
    """the main class that handles the entire shell
    start the shell with the start_repl() method
    """

    def __init__(self):
        self.alive = True
        self.history = []
        self.cwd = os.getcwd()

    def prompt(self):
        return f"{self.cwd} $ "

    def run(self):
        while self.alive:
            line = input(self.prompt()).strip()
            parsed = parse_line(self, line)  
            print(parsed)


if __name__ == "__main__":
    dashi = Dashi()
    dashi.run()
