import shlex


def get_tokens(line):
    # using shlex because it handles complex inputs
    # posix=True to follow posix standards like stripping quotes
    # punctuation_chars=True so standalone punctuation like pipes are separate tokens
    parser = shlex.shlex(line, posix=True, punctuation_chars=True)
    parser.whitespace_split = True
    tokens = list(parser)

    return tokens


def parse_line(line):
    """
    parse line and return an array of pipeline objects
    """

    tokens = get_tokens(line)
    if not tokens:
        return []

    cmds = get_cmds(tokens)

    pipelines = []
    for cmd in cmds:
        if cmd.prev_op == "|":
            pipelines[-1].cmds.append(cmd)
        else:
            pipelines.append(Pipeline(cmds=[cmd], prev_op=cmd.prev_op))
    
    return pipelines


def get_cmds(tokens):
    """
    parse tokens and return an array of command objects
    """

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

    def __str__(self):
        prev_op = f"\tprev_op: {self.prev_op},\n" if self.prev_op else ""
        stdin = f"\tstdin_path: {self.stdin_path},\n" if self.stdin_path else ""
        stdout = f"\tstdout_path: {self.stdout_path},\n" if self.stdout_path else ""
        append = f"\tappend: {self.append_mode},\n" if self.stdout_path else ""
        return f"{self.argv[0]}: {{\n\targv: {self.argv},\n{prev_op}{stdin}{stdout}{append}}}"


class Pipeline:
    def __init__(self, cmds, prev_op):
        self.cmds = cmds
        self.prev_op = prev_op # operator before the first command in pipeline

    def __str__(self):
        cmd_strs = ["start pipeline\n"]
        for (i, cmd) in enumerate(self.cmds):
            cmd_strs.append(f"{i}. {cmd}\n")
        cmd_strs.append("end pipeline")
        return "".join(cmd_strs)

