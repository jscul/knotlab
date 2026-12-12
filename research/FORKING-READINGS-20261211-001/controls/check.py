"""Finite queue, physical subforest, and erased-order controls."""

import argparse
import json
from pathlib import Path
from time import monotonic

from orders import census
from subforest import check_queue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--orders", type=int, choices=range(1, 8))
    args = parser.parse_args()
    start = monotonic()
    if args.orders:
        result = {"census": census(args.orders)}
    else:
        result = check_queue(args.pilot)
        if args.pilot:
            result["census"] = census(5)
    peak_line = next(x for x in Path("/proc/self/status").read_text().splitlines() if x.startswith("VmHWM:"))
    result.update(seconds=round(monotonic() - start, 6), peak_kib=int(peak_line.split()[1]))
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
