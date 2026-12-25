# failures in junit.xml that are not in the tests-for selection (function level), as pytest ids
import sys, json, re, os, xml.etree.ElementTree as ET
junit, sel_json = sys.argv[1:]
fails = {(tc.get("classname"), re.sub(r"\[.*", "", tc.get("name"))) for tc in ET.parse(junit).iter("testcase")
         if tc.find("failure") is not None or tc.find("error") is not None}
sel = set()
for t in json.load(open(sel_json))["tests"]:
    path, _, name = t.partition("::"); parts = name.split("::")
    sel.add((path[:-3].replace("/", ".") + ("." + ".".join(parts[:-1]) if len(parts) > 1 else ""), re.sub(r"\[.*", "", parts[-1])))
print(f"#failures={len(fails)}", file=sys.stderr)
for c, n in sorted(x for x in fails if x not in sel):
    parts = c.split(".")
    for k in range(len(parts), 0, -1):
        p = "/".join(parts[:k]) + ".py"
        if os.path.exists(p):
            print(p + "::" + "::".join(parts[k:] + [n])); break
    else:
        print(f"UNMAPPED {c}::{n}")
