# FORK ONLY: every DDP child dumps all its thread stacks to stderr after 120 s, then exits
import glob, re
for fn in glob.glob("tests/**/*.py", recursive=True):
    s = open(fn).read()
    t = re.sub(r"^(\s+)dist\.init_process_group\(",
               r"\1import faulthandler, sys; faulthandler.dump_traceback_later(120, exit=True, file=sys.stderr)\n\1dist.init_process_group(",
               s, flags=re.M)
    if t != s:
        open(fn, "w").write(t); print("patched", fn)
