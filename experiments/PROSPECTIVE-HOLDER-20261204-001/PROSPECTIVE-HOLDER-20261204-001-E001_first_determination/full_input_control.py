"""Check what an original-knot deletion can change when the two copies share all 27 names."""

import argparse
import json

from continuation import OUT, read_committed
from intervention import ORIGINALS, archived_controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first_use_commit")
    args = parser.parse_args()
    history, digest = read_committed(OUT / "continuation/first_use.json", args.first_use_commit)
    if history["use"] is None:
        raise ValueError("there is no binding to test")
    reader = archived_controls()
    base = list(map(tuple, history["base"]))
    previous = list(map(tuple, history["births"][:-1]))
    join = tuple(history["using_knot"])
    record = reader._project_panel(base, previous, join, history["holder"], ORIGINALS, base + previous)
    if (record["deletions_checked"] != len(base) or record["equal_word_checks"] != 2 * len(base)
            or record["needed_start"] or tuple(record["before"]) != reader.WORDS
            or tuple(record["after"]) != reader.NAE):
        raise ValueError("fixing every original value gave an unexpected deletion result")
    result = {"first_use_sha256": digest, "shared_names": ORIGINALS, "panel": record,
              "reason": "Every lower law uses only the 27 original names. When the tested and intact states share all 27 values, the intact copy enforces even the removed law on those same values."}
    (OUT / "inputs/full_input_control.json").write_text(json.dumps(result, indent=2) + "\n")
    print(record["deletions_checked"], "full-input deletions,", len(record["needed_start"]), "released")


if __name__ == "__main__":
    main()
