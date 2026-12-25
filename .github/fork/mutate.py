# Plant a bug in every function a PR changed (non-test .py files): `raise RuntimeError` as its
# first statement. Usage: mutate.py REPO BASE -> prints the mutated functions.
import ast, subprocess, sys, re, os
repo, base = sys.argv[1:]
diff = subprocess.check_output(["git", "-C", repo, "diff", "-U0", base, "HEAD", "--", "*.py"], text=True)
changed = {}
cur = None
for l in diff.splitlines():
    if l.startswith("+++ "):
        p = l[6:] if l.startswith("+++ b/") else None
        cur = p if p and not p.startswith("tests/") else None
    elif l.startswith("@@") and cur:
        m = re.search(r"\+(\d+)(?:,(\d+))?", l)
        a, n = int(m.group(1)), int(m.group(2) or 1)
        changed.setdefault(cur, set()).update(range(a, a + max(n, 1)))
for path, lines in changed.items():
    full = os.path.join(repo, path)
    src = open(full).read().split("\n")
    tree = ast.parse("\n".join(src))
    targets = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            span = set(range(node.lineno, node.end_lineno + 1))
            if span & lines:
                inner = [c for c in ast.walk(node) if c is not node and isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef)) and set(range(c.lineno, c.end_lineno + 1)) & lines]
                if inner:
                    continue  # the innermost changed function gets it
                first = node.body[0]
                if first.lineno == node.lineno:
                    continue  # one-line def
                targets[first.lineno] = (first.col_offset, node.name)
    for ln in sorted(targets, reverse=True):
        col, name = targets[ln]
        src.insert(ln - 1, " " * col + f'raise RuntimeError("planted bug")  # {name}')
        print(f"{path}::{name}")
    open(full, "w").write("\n".join(src))
