# Each DDP helper waits for its peer before tearing the process group down
import glob, re
for fn in glob.glob("tests/**/*.py", recursive=True):
    s = open(fn).read()
    if "destroy_process_group" not in s:
        continue
    lines = s.split("\n"); out = []; n = 0
    for i, line in enumerate(lines):
        m = re.match(r"^(\s*)finally:\s*$", line)
        nxt = "\n".join(lines[i + 1:i + 3])
        if m and "destroy_process_group" in nxt:
            ind = m.group(1) + "    "
            out.append(ind + "# the other rank may still be using the connections: tear them down only once both are done")
            out.append(ind + "dist.barrier()")
            n += 1
        out.append(line)
    open(fn, "w").write("\n".join(out)); print("patched", fn, n)
