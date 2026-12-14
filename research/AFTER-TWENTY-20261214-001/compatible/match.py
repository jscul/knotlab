"""Stream the earlier canonical descriptions through a targeted row filter."""
import argparse
import importlib.util
import io
import json
from itertools import islice
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "OFFERED-RETURNS-20261214-001"
SPEC = importlib.util.spec_from_file_location("old_sizes", OLD / "sizes/sizes.py")
SIZES = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SIZES)


def target_rows():
    targets = json.loads((OLD / "checks/obstruction.json").read_text())["tests"]
    schedules = {(s, k): rows for s, k, rows in json.loads((OLD / "sizes/through20.json").read_text())}
    return {tag: schedules[20, int(tag in "VR")][targets[tag + "20"][1]] for tag in "UVFR"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()
    with tempfile.NamedTemporaryFile(mode="w") as definitions:
        for tag, outcomes in target_rows().items():
            print(tag, len(outcomes), file=definitions)
            for (loss, old, new, rest), count in outcomes:
                print(loss, old, new, count, len(rest), *rest, file=definitions)
        definitions.flush()
        proc = subprocess.Popen([args.executable.resolve(), definitions.name], stdin=subprocess.PIPE)
        assert isinstance(proc.stdin, io.BufferedWriter)
        try:
            buf = bytearray()
            for shape in islice(SIZES.all_shapes(20), args.limit):
                SIZES.append_shape(shape, buf)
                if len(buf) >= 2**16:
                    proc.stdin.write(buf)
                    buf.clear()
            proc.stdin.write(buf)
            proc.stdin.close()
            if proc.wait() != 0:
                raise RuntimeError("native row matching failed")
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()


if __name__ == "__main__":
    main()
