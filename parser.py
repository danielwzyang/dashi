import shlex


def parse_line(dashi, line):
    try:
        tokens = shlex.split(line)
    except ValueError as error:
        return error

    return tokens

class Command:
    def __init__(self, tokens):
        self.tokens = tokens 

