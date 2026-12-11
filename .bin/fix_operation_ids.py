"""Give the merged spec's clashing ``get`` operations stable names.

Several input specs name an operation ``get``. openapi-merge-cli keeps the
first one and renames the others ``get1``, ``get2``, ... in input order, so the
generated client's method names would depend on the order of the files in
``api/``. This sets each of those operations' ``operationId`` by path and
method instead, whatever the merge produced.

It edits ``wordliftApiSpec.yaml`` line by line, so the rest of the file keeps
its formatting, and fails if an operation is missing.
"""

import re
import sys

SPEC = "./wordliftApiSpec.yaml"

# (path, method) -> operationId
OPERATION_IDS = {
    ("/autocomplete", "get"): "get",
    ("/webasyncs/{id}", "get"): "getWebAsync",
    ("/data-uri", "get"): "getDataUri",
    ("/inspect", "get"): "getInspect",
}

PATH_LINE = re.compile(r"^  (['\"]?)(/[^'\"]*)\1:\s*$")
METHOD_LINE = re.compile(r"^    (get|put|post|delete|patch|options|head|trace):\s*$")
OPERATION_ID_LINE = re.compile(r"^(\s+operationId:\s*)(\S+)\s*$")


def fix(lines):
    in_paths = False
    path = method = None
    done = set()
    out = []
    for line in lines:
        if re.match(r"^\S", line):
            in_paths = line.rstrip() == "paths:"
            path = method = None
        elif in_paths:
            m = PATH_LINE.match(line)
            if m:
                path, method = m.group(2), None
            else:
                m = METHOD_LINE.match(line)
                if m:
                    method = m.group(1)
                else:
                    m = OPERATION_ID_LINE.match(line)
                    key = (path, method)
                    if m and key in OPERATION_IDS:
                        line = f"{m.group(1)}{OPERATION_IDS[key]}\n"
                        done.add(key)
        out.append(line)
    missing = set(OPERATION_IDS) - done
    if missing:
        sys.exit(f"operations not found in {SPEC}: {sorted(missing)}")
    return out


def main():
    with open(SPEC) as f:
        lines = f.readlines()
    with open(SPEC, "w") as f:
        f.writelines(fix(lines))
    print(f"operationIds set for {len(OPERATION_IDS)} operations in {SPEC}")


if __name__ == "__main__":
    main()
