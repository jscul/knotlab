"""Check the advisor's reading of the kept kinds: is each kept loss waiting for one name?

For each kept loss, at 240 family births find, in the replay block holding both labels, the
common names of each label; then follow the loss to the end of its tape and report when the
direct kept set empties and which birth empties it."""
import json
from engine import World, replay_rows
from law3 import var_names
from kept import follow
from side import tape_from, K, R

def labels_in_block(tape, hi, horizon):
    h = tape[hi]
    act = World([h["part"]]); _, res, _ = act.pay(h["x"], h["y"], h["U"])
    rep = World([h["part"]]); withheld = set(h["U"]); label = {}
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
        for b in q.blocks:
            names = [n for v in b.vars for n in var_names(v)]
            by = {}
            for n in names:
                if n in label:
                    by.setdefault(label[n], []).append(n)
            if len(by) >= 2:
                out.append({lab: (len(v), v if len(v) <= 3 else None) for lab, v in by.items()})
    return out

res = {}
for seed, k in ((103, 213), (105, 33), (106, 135), (110, 89)):
    tape = tape_from(K + f"tape_name_{seed}.json")
    blk = labels_in_block(tape, k - 1, 240)
    r = follow(tape, k - 1, horizons=(), limit=10**9, trace=True)
    tr = r["trace"]
    zero = next((kk for kk, v, _ in tr if v == 0), None)
    emptier = None
    if zero is not None:
        g = tape[zero - 1]
        emptier = {"birth": zero, "pays": [g["x"], g["y"]]}
    res[f"{seed}:{k}"] = {"two_label_block_labels": {str(kk): v for b in blk for kk, v in b.items()},
                          "emptied": r["emptied"], "how": r["how"], "family_births_followed": r["fam"],
                          "kdir_last": tr[-1][1] if tr else None, "emptied_by": emptier,
                          "undetermined_from": r["undetermined_from"]}
    print(seed, k, json.dumps(res[f"{seed}:{k}"]), flush=True)
json.dump(res, open("../results/waiting.json", "w"), indent=1)
