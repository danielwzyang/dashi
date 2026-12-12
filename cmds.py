import subprocess
import sys

from builtin_cmds import builtins_dict


def run_pipelines(dashi, pipelines):
    """
    run a list of pipelines given the shell object and an array of pipeline objects
    """

    for pipeline in pipelines:
        # && means AND so the pipeline on the left needs to be successful
        # otherwise the pipeline on the right won't run
        if pipeline.prev_op == "&&" and dashi.last_status != 0:
            continue

        # || means OR so the pipeline on the right only runs if the pipeline on the left fails
        # if the pipeline on the left is successful then the right is skipped
        if pipeline.prev_op == "||" and dashi.last_status == 0:
            continue

        run_pipeline(dashi, pipeline)


def run_pipeline(dashi, pipeline):
    # handle builtins
    if len(pipeline.cmds) == 1:
        cmd = pipeline.cmds[0]
        name = cmd.argv[0]
        if name in builtins_dict:
            dashi.last_status = builtins_dict[name](dashi, cmd.argv[1:])
            return

    # run all processes in pipeline asynchronously
    procs = get_procs(pipeline)

    dashi.last_status = wait_all(procs)


def get_procs(pipeline):
    n = len(pipeline.cmds)
    prev_out = None # first cmd reads terminal
    procs = []

    for (i, cmd) in enumerate(pipeline.cmds):
        name = cmd.argv[0]
        stdin = stdout = None
        old_out = prev_out

        try:
            if cmd.stdin_path:
                stdin = open(cmd.stdin_path)
            else:
                stdin = prev_out

            if cmd.stdout_path:
                stdout = open(cmd.stdout_path, "a" if cmd.append_mode else "w")
            elif i == n - 1:
                stdout = None # last cmd needs to print to terminal
            else:
                stdout = subprocess.PIPE # make new pipe

            proc = subprocess.Popen(cmd.argv, stdin=stdin, stdout=stdout)
            procs.append(proc)

            # if command is writing to file then proc.stdout will be None
            # this makes the next command use terminal as stdin so instead we need to use devnull (no input)
            prev_out = proc.stdout if proc.stdout else subprocess.DEVNULL
        except FileNotFoundError as err:
            print(f"dashi: {err.filename}: not found", file=sys.stderr)
            procs.append(127) # not found code
            prev_out = subprocess.DEVNULL
        except PermissionError as err:
            print(f"dashi: {err.filename}: no permission", file=sys.stderr)
            procs.append(126) # not executable code
            prev_out = subprocess.DEVNULL
        finally:
            if stdin and not isinstance(stdin, int):
                # if stdin came from pipe or `< file` then close it to prevent leak
                stdin.close()

            if stdout and not isinstance(stdout, int):
                # child has copy of stdout for redirection so close file descriptor to prevent leak
                stdout.close()

            if old_out and not isinstance(old_out, int):
                old_out.close()

    return procs


def wait_all(procs):
    last_status = 0

    for proc in procs:
        if isinstance(proc, int):
            # filenotfounderror or permissionerror
            last_status = proc
            continue

        # handle sigint by waiting for process and checking for sigint
        # when sigint happens wait will raise an exception
        # we need while True because even with the exception the process may not have exited yet
        # when proc.wait() finishes that means proc is done so we can break out of the loop
        while True:
            try:
                resultcode = proc.wait()
                break
            except KeyboardInterrupt:
                print()

        # return code can be negative if process was terminated by a signal
        # standard is 128 + signal number
        last_status = 128 - resultcode if resultcode < 0 else resultcode

    return last_status

