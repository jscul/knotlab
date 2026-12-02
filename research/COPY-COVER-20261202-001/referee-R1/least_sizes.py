"""Count every inclusion-minimal cover binding the three block majorities."""
import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path
from time import perf_counter

from coverage import orbit

import numpy as np

HERE = Path(__file__).resolve().parent


def extension_check(masks, laws, pilot):
    # A faithful extension whose held laws can each be broken alone has
    # faithful subsets. Its extra law must pass whenever it is first legal.
    all_laws = list(product(range(3), repeat=3))
    index = {t:i for i,t in enumerate(all_laws)}
    full = (1 << 512) - 1
    unequal = {t:sum(1 << s for s in range(512) if
                     len({(s >> (3*g+t[g])) & 1 for g in range(3)}) == 2) for t in all_laws}

    def allowed(R):
        allowed_states = full
        for law in R:
            allowed_states &= unequal[law]
        return allowed_states

    def faithful(R):
        states = allowed(R)
        return all(states & ~unequal[t] for t in all_laws if t not in R)

    pending = set(map(int,masks))
    classes = []
    while pending:
        mask = min(pending)
        R = {t for i,t in enumerate(laws) if (mask >> i) & 1}
        copies = {sum(1 << index[t] for t in image) for image in orbit(R)}
        pending.difference_update(copies)
        is_faithful = faithful(R)
        extra = None
        if is_faithful:
            for e in all_laws:
                if e in R or not any(any(t[g] == e[g] for g in range(3)) for t in R):
                    continue
                extended = R | {e}
                if faithful(extended) and all(allowed(extended - {t}) & ~unequal[t] for t in extended):
                    extra = e
                    break
        classes.append({"least cover":sorted(R), "images":len(copies),
                        "faithful":is_faithful, "extra giving faithful irredundant extension":extra})
        if pilot and len(classes) == 3:
            break
    return {"classes inspected":len(classes), "faithful":sum(c["faithful"] for c in classes),
            "faithful with extension":sum(c["extra giving faithful irredundant extension"] is not None for c in classes),
            "details":classes}


def count(laws):
    # Complement exchanges the two equal-majority outcomes. A zero majority
    # lets a group have no ones or one one, in any of its three slots.
    groups = range(3)
    law_count = len(laws)
    bound = np.ones(1 << law_count, dtype=bool)
    for ones in product((-1,0,1,2), repeat=3):
        # All subsets of the laws satisfied by this assignment are unbound.
        subsets = np.array([0], dtype=np.int32)
        for i, law in enumerate(laws):
            if len({law[g] == ones[g] for g in groups}) == 2:
                subsets = np.concatenate((subsets, subsets | (1 << i)))
        bound[subsets] = False
    least = bound.copy()
    for i in range(law_count):
        groups_of_masks = (-1, 2, 1 << i)
        selected = least.reshape(groups_of_masks)[:, 1, :]
        # A selected law must have an unbound immediate deletion.
        selected &= ~bound.reshape(groups_of_masks)[:, 0, :]
    masks = np.flatnonzero(least)
    histogram = Counter(int(mask).bit_count() for mask in masks)
    return {"number of laws available":law_count, "covers evaluated":len(bound),
            "all-offered control":extension_check(masks,laws,len(laws)<27),
            "bound":int(np.count_nonzero(bound)), "least by size":dict(sorted(histogram.items()))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot",action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    laws = list(product(range(3),repeat=3))
    data = count(laws[:21] if args.pilot else laws)
    data["seconds"] = round(perf_counter()-start,3)
    print(data["least by size"], {k:v for k,v in data["all-offered control"].items() if k!="details"}, data["seconds"])
    (HERE / ("least_sizes_pilot.json" if args.pilot else "least_sizes.json")).write_text(json.dumps(data,indent=2)+"\n")
