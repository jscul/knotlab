"""Issue k contributions by a tree of births that leaves two spare names in every expanded six, then run the general
construction (THREE-INPUTS-20261214-001). The seed keeps 7 and 8 unpaid; (1,2), (3,4), (5,6) issue the first three
sixes; a six is expanded by paying (s0,s1) and (s2,s3), which issue two new sixes and leave s4, s5 spare. Sixes are
expanded oldest first until there are k leaves; the leaves are the contributions."""
import json, os, sys, time
from general import run


def prelude_for(k):
    prelude = [(1, 2), (3, 4), (5, 6)]
    leaves = [0, 1, 2]
    while len(leaves) < k:
        i = leaves.pop(0)
        s = tuple(range(9 + 6 * i, 15 + 6 * i))
        prelude.append((s[0], s[1])); leaves.append(len(prelude) - 1)
        prelude.append((s[2], s[3])); leaves.append(len(prelude) - 1)
    return prelude, leaves[:k] if len(leaves) >= k else leaves


if __name__ == "__main__":
    out = []
    for k in map(int, sys.argv[1:]):
        prelude, contrib = prelude_for(k)
        t0 = time.time()
        try:
            r = run(prelude, contrib)
            row = {"k": k, "contrib_sixes": [9 + 6 * i for i in contrib], "probe": r["probe"],
                   "legal_in": sum(r["pattern"]), "histories": len(r["pattern"]),
                   "illegal_only_in_all_B": r["pattern"][-1] == 0 and sum(r["pattern"]) == len(r["pattern"]) - 1,
                   "essential": len(r["essential"]), "live": r["live"], "births": len(r["tape"]),
                   "seconds": round(time.time() - t0, 1), "tape": r["tape"], "prelude": prelude}
        except AssertionError as e:
            row = {"k": k, "illegal": str(e), "seconds": round(time.time() - t0, 1)}
        out.append(row)
        print(json.dumps({x: row[x] for x in row if x not in ("tape", "prelude")}), flush=True)
    json.dump(out, open(f"../results/tree_{os.environ.get('ENGINE', 'law3')}_{os.environ.get('VARIANT', 'B')}_{'_'.join(sys.argv[1:])}.json", "w"))
