"""Find closure histories whose remaining words can all have one parity after common uses."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import argparse
from itertools import combinations_with_replacement
import json
import numpy as np


def shortened(table, a, b):
    """Both paid orientations must pass. Index each surviving issue by its number of ones."""
    dims = list(table.shape)
    dims[a] -= 1
    dims[b] -= 1
    if min(dims) < 1:
        return None
    def view(x, y):
        starts = [0] * len(dims)
        starts[a] += x
        starts[b] += y
        return table[tuple(slice(k, k+d) for k, d in zip(starts, dims))]
    fresh = np.zeros(tuple(dims) + (7,), dtype=bool)
    fresh[..., 1:6:2] = (view(0, 0) & view(1, 1))[..., None]
    fresh[..., 2:5:2] = (view(0, 1) & view(1, 0))[..., None]
    return fresh


def forced(table, counts, start=0):
    # Antitone universal projections: in any nonempty fixed-parity relation every further
    # one-name universal projection is empty. Visit deletion vectors in increasing issue order.
    further = False
    for i, width in enumerate(table.shape):
        if width <= 1:
            continue
        axis = np.moveaxis(table, i, 0)
        child = np.moveaxis(axis[:-1] & axis[1:], 0, i)
        if not child.any():
            continue
        further = True
        if i >= start:
            counts[i] += 1
            yield from forced(child, counts, i)
            counts[i] -= 1
    if not further:
        words = np.nonzero(table)
        parity = np.add.reduce(words, axis=0) % 2
        if parity.size and np.all(parity == parity[0]):
            yield list(counts), int(parity[0])


def browse(limit):
    entries = {}
    def visit(table, tape):
        for dropped, bit in forced(table, [0]*table.ndim):
            cell = entries.setdefault((len(tape),sum(dropped)), {})
            cell.setdefault(bit, {"inside_origin_pairs": tape, "crossings_by_origin": dropped,
                                  "survivors_before_crossings": [d-1 for d in table.shape]})
            if len(cell) == 2:
                return {"inside_births": len(tape), "outside_payments": sum(dropped),
                        "examples": cell}
        if len(tape) == limit:
            return None
        for a,b in combinations_with_replacement(range(table.ndim),2):
            child = shortened(table,a,b)
            if child is not None and child.any():
                hit = visit(child,tape+[(a,b)])
                if hit is not None:
                    return hit
    result = visit(np.array([0,1,1,1,1,1,0],dtype=bool), [])
    return {"first_opposite_parities":result,"observed_table": {str(k): sorted(v) for k,v in entries.items()}}


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("depth", type=int)
    print(json.dumps(browse(args.parse_args().depth), indent=2))
