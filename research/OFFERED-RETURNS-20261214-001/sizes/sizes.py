"""Stream the reduced shape generator and emit the exact size-outcome rows."""

import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REDUCED = HERE.parents[1] / "TWO-COUNTS-20261212-001/reduced"
sys.path.insert(0, str(REDUCED))
from shapes import all_shapes


def append_shape(shape, buffer):
    body = bytearray()

    def visit(node, parent):
        _, kind, exposed, children = node
        position = len(body)//3 + 1
        body.extend((parent, kind, exposed))
        for child in children:
            visit(child, position)

    visit(shape, 0)
    buffer.append(len(body)//3)
    buffer.extend(body)


def compute(executable, width, audit, literal, require_intact, limit):
    command = [str(executable), str(width)] + (["audit"] if audit else []) + (["literal"] if literal else [])
    if require_intact:
        command.append("intact")
    if literal:
        from test import missing
    proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    assert proc.stdin is not None and proc.stdout is not None
    try:
        pending = bytearray()
        for index, shape in enumerate(all_shapes(width)):
            if limit is not None and index >= limit:
                break
            append_shape(shape, pending)
            if literal:
                pending.extend(missing(shape, range(width)).to_bytes(1<<(width-3), "little"))
            if len(pending) >= 2**20:
                proc.stdin.write(pending)
                pending.clear()
        proc.stdin.write(pending)
        proc.stdin.close()
        rows = json.load(proc.stdout)
        code = proc.wait()
        if code:
            raise subprocess.CalledProcessError(code, command)
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait()
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stop", type=int)
    parser.add_argument("--start", type=int, default=6)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--audit-through", type=int, default=0)
    parser.add_argument("--literal-through", type=int, choices=(0, 6, 8, 10, 12), default=0)
    parser.add_argument("--require-intact-six", action="store_true",
                        help="Require an intact six in addition to the protected six, if any.")
    parser.add_argument("--executable", type=Path, default=HERE/"support")
    options = parser.parse_args()
    rows = [entry for n in range(options.start, options.stop+1, 2)
            for entry in compute(options.executable.resolve(), n, n <= options.audit_through,
                                 n <= options.literal_through, options.require_intact_six, options.limit)]
    print(json.dumps(rows, separators=(",", ":")))


if __name__ == "__main__":
    main()
