"""Side look: how do the kept kinds relate across lineages?

For each kept loss, withhold it with its users (as in KEPT-CHANGES), replay to the horizon,
and in every replay part that still holds common names of two or more labels, ask whether any
block of that part holds names of two labels (a joint condition among lineages) or whether the
labels meet only through the part's total parity.
"""
import json, sys
from engine import World, replay_rows
from law3 import var_names

K = '/home/jscul/p-vs-np-contact-first/research/KEPT-CHANGES-20261214-001/results/tapes/'
R = '/home/jscul/p-vs-np-contact-first/research/'


def look(tape, hi, horizon):
    h = tape[hi]
    act = World([h["part"]]); _, res, _ = act.pay(h["x"], h["y"], h["U"])
    rep = World([h["part"]])
    withheld = set(h["U"]); label = {}
    for i, q in enumerate(res):
        for n in q.names:
            if n not in withheld:
                label[n] = i
    fam = 0
    for g in tape[hi + 1:]:
        if g["x"] not in act.where:
            continue
        fam += 1
        act.pay(g["x"], g["y"], g["U"])
        if g["x"] in withheld or g["y"] in withheld:
            withheld.update(g["U"])
            for z in (g["x"], g["y"]):
                label.pop(z, None)
        else:
            lab = label.pop(g["x"]); label.pop(g["y"])
            rep.pay(g["x"], g["y"], g["U"])
            for u in g["U"]:
                label[u] = lab
        if fam >= horizon:
            break
    out = []
    for q in rep.parts.values():
        labs = {label[n] for n in q.names if n in label}
        if len(labs) < 2:
            continue
        blocks = []
        for b in q.blocks:
            names = [n for v in b.vars for n in var_names(v)]
            bl = {label[n] for n in names if n in label}
            blocks.append({"vars": len(b.vars), "names": len(names), "words": len(b.words),
                           "parities": sorted(b.parities()), "labels": sorted(bl),
                           "common": sum(1 for n in names if n in label)})
        joint = [b for b in blocks if len(b["labels"]) >= 2]
        out.append({"part_size": len(q.names), "labels": sorted(labs),
                    "blocks": len(blocks), "blocks_with_two_labels": len(joint),
                    "two_label_blocks": joint[:6],
                    "per_label_blocks": {str(l): sum(1 for b in blocks if b["labels"] == [l]) for l in sorted(labs)}})
    return {"k": h["k"], "fam": fam, "parts_holding_two_labels": out}


def tape_from(path):
    d = json.load(open(path))
    return replay_rows(d["rows"] if "rows" in d else list(d["actual_rows"].values()), validate=False)


if __name__ == "__main__":
    res = {}
    for seed, k in ((103, 213), (105, 33), (106, 135), (110, 89)):
        tape = tape_from(K + f"tape_name_{seed}.json")
        res[f"{seed}:{k}"] = look(tape, k - 1, 240)
        print(seed, k, json.dumps(res[f"{seed}:{k}"])[:900], flush=True)
    tape = tape_from(R + "CARRY-CAUSES-20261213-001/replay/recharge.json")
    res["83-tape:35"] = look(tape, 34, 10**9)
    print("35", json.dumps(res["83-tape:35"])[:1500], flush=True)
    json.dump(res, open("../results/side.json", "w"), indent=1)
