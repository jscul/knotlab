"""Enumerate the actual words of the smaller-stage witnesses by conditioning on two groups."""
import argparse
from itertools import product
import json
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
SEVEN = [(0,3,6),(0,3,8),(0,4,8),(1,4,7),(2,4,7),(2,4,8),(2,5,8)]
LAWS = [tuple(9*g + 3*(s[g]%3) + t[g]%3 for g in range(3))
        for s,t in product(SEVEN,repeat=2)]


def readings(x):
    return sum((int(((x >> j) & 7).bit_count() >= 2)) << (j//3) for j in (0,3,6))


def roster(indices, samples):
    # Each bit of a mask stands for one complete assignment to the third group.
    all_third = (1 << 512) - 1
    third_one = [sum(1 << c for c in range(512) if (c >> j) & 1) for j in range(9)]
    image_masks = [sum(1 << c for c in range(512) if readings(c)==r) for r in range(8)]
    image = set()
    count = 0
    for a in range(samples):
        allowed = [[all_third, all_third] for j in range(9)]
        for index in indices:
            i,j,k = LAWS[index]
            bit = (a >> i) & 1
            allowed[j-9][bit] &= (all_third ^ third_one[k-18]) if bit else third_one[k-18]
        for b in range(512):
            mask = all_third
            for j in range(9):
                mask &= allowed[j][(b >> j) & 1]
                if not mask:
                    break
            if mask:
                count += mask.bit_count()
                pair = readings(a) + 8*readings(b)
                image.update(pair+64*z for z in range(8) if mask & image_masks[z])
    return count, image


def projection(image, t):
    return {tuple(x >> i & 1 for i in t) for x in image}


def summarize(indices, samples):
    count, image = roster(indices,samples)
    nae = set(product((0,1), repeat=3)) - {(0,0,0),(1,1,1)}
    crossing = [t for t in product(range(3), range(3,6), range(6,9))
                if projection(image,t)==nae]
    free_words = [w for w in range(512) if all(len({w>>i&1 for i in t})>1 for t in crossing)]
    return {"laws":len(indices),"raw_state_count":count,"middle_words":len(image),
            "bound_crossing_triples":crossing,"actual_top":sorted({readings(x) for x in image}),
            "words_satisfying_crossing_laws_alone":len(free_words),
            "top_from_crossing_laws_alone":sorted({readings(w) for w in free_words})}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    pilot = parser.parse_args().pilot
    start = perf_counter()
    tables = json.loads((HERE/"spare_fixed.json").read_text())
    rows = {"full":list(range(49)),
            "every_law_needed_at_top":tables["fixed-block search"]["candidates"][-1]["laws"]}
    for key in tables:
        if key.startswith("necessity at some named layer") and "laws" in tables[key]:
            rows[key] = tables[key]["laws"]
    counts = {key:summarize(laws, 4 if pilot else 512) for key,laws in rows.items()}
    for key, laws in rows.items():
        if key not in ("every_law_needed_at_top", "necessity at some named layer, all seven middle triples retained"):
            continue
        before = set(counts[key]["bound_crossing_triples"])
        deletion_rows = []
        for i in laws[:1] if pilot else laws:
            after = summarize([j for j in laws if j != i], 512)
            deletion_rows.append({"law":i, "top_gains_equal_word":0 in after["actual_top"],
                                  "crossing_triples_lost":sorted(before - set(after["bound_crossing_triples"]))})
        counts[key]["deletions"] = deletion_rows
    if not pilot:
        (HERE/"witness_words.json").write_text(json.dumps(counts,indent=2)+"\n")
    print("Seconds",round(perf_counter()-start,3))
    print({key:(r["laws"],r["raw_state_count"],r["middle_words"],
                  r["words_satisfying_crossing_laws_alone"]) for key,r in counts.items()})


if __name__ == "__main__":
    main()
