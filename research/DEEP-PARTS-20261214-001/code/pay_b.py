"""Advisor's lemma test (a hand-built continuation, a scaffold): append to the tape one birth that
pays the other-label name b of the two-label replay block, and see whether the direct kept set empties."""
import json, random
from engine import World, replay_rows
from kept import follow
K = '/home/jscul/p-vs-np-contact-first/research/KEPT-CHANGES-20261214-001/results/tapes/'
out = {}
for seed, k, b in ((103, 213, 581), (106, 135, 480), (110, 89, 213)):
    rows = json.load(open(K + f'tape_name_{seed}.json'))['rows']
    w = World()
    for r in rows:
        w.pay(r[0], r[1], tuple(r[2:8]))
    part = w.parts[w.where[b]]
    rng = random.Random(seed)
    res = {}
    for trial in range(5):
        partner = b
        while partner == b:
            partner = part.names[rng.randrange(len(part.names))]
        o = (max(max(r) for r in rows) - 9) // 6 + 2
        six = list(range(9 + 6 * (o - 1), 9 + 6 * o))
        ext = rows + [[b, partner] + six]
        tape = replay_rows(ext, validate=False)
        f = follow(tape, k - 1, horizons=(), limit=10**9, trace=True)
        tr = f["trace"]
        res[trial] = {"partner": partner, "kdir_before": tr[-2][1] if len(tr) > 1 else None,
                      "kdir_after": tr[-1][1], "emptied": f["emptied"], "how": f["how"]}
    out[f"{seed}:{k}"] = {"b": b, "b_part_size": len(part.names), "trials": res}
    print(seed, k, json.dumps(out[f"{seed}:{k}"]), flush=True)
json.dump(out, open("../results/pay_b.json", "w"), indent=1)
