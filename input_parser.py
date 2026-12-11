import shlex


def parse_line(line):
    """
    parse input and return an array of command objects
    """

    # using shlex because it handles complex inputs
    # posix=True to follow posix standards like stripping quotes
    # punctuation_chars=True so standalone punctuation like pipes are separate tokens
    parser = shlex.shlex(line, posix=True, punctuation_chars=True)
    parser.whitespace_split = True
    tokens = list(parser)

    if not tokens:
        return None
    
    # go through tokens and split if there's multiple commands
    cmds = []
    cur = Command(argv=[], prev_op="")
    
    i = 0
    punctuation_tokens = (";", "|", "&&", "||", ">", ">>", "<")
    while i < len(tokens):
        token = tokens[i]
        match token:
            case ";" | "|" | "&&" | "||":
                # operators need a preceding command
                if not cur.argv:
                    raise ValueError(f"syntax error near {token}") 
                cmds.append(cur)
                cur = Command(argv=[], prev_op=token)
            case ">" | ">>" | "<":
                # redirects need a file to redirect into in the next token
                # filename token can't be the special punctuation tokens
                if i + 1 >= len(tokens) or tokens[i + 1] in punctuation_tokens:
                    raise ValueError(f"syntax error near {token}")
                i += 1 # go to filename
                if token == "<":
                    cur.stdin_path = tokens[i]
                else:
                    cur.stdout_path = tokens[i]
                    cur.append_mode = (token == ">>")
            case _:
                if token[0] in "|&()<>;":
                    raise ValueError(f"syntax error: unsupported operator {token}")
                cur.argv.append(token)

        i += 1 

    if not cur.argv:
        # only way cur can end up empty is if an operator resets it and there's no command after
        # or if a redirect has no command associated with it
        # an entirely empty input is handled earlier with `if not tokens`
        if cur.prev_op:
            # trailing ; is okay
            if cur.prev_op == ";":
                return cmds

            raise ValueError(f"syntax error: missing command after {cur.prev_op}")
        else:
            raise ValueError("syntax error: missing command before redirect")

    cmds.append(cur)
    
    return cmds

class Command:
    def __init__(self, argv, prev_op):
        self.argv = argv # arguments
        self.prev_op = prev_op # previous operator e.g. |, &&, ||
        self.stdin_path = ""
        self.stdout_path = ""
        self.append_mode = False

