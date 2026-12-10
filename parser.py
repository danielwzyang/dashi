import shlex


def parse_line(line):
    """
    parse input and return a command object
    """

    tokens = shlex.split(line)
    if not tokens:
        return

    return Command(tokens)

class Command:
    def __init__(self, argv):
        self.argv = argv 
