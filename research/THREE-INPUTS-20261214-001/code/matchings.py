"""Try every pairing of the contributions' outward names across contributions (in a fixed order) and every join six
as the probe's, for k contributions; report the patterns found (THREE-INPUTS-20261214-001)."""
import json, os, sys
from collections import Counter
from construct import build


def matchings(items, contrib):
    if not items:
        yield []
        return
    a = items[0]
    for i in range(1, len(items)):
        b = items[i]
        if contrib[a] != contrib[b]:
            rest = items[1:i] + items[i + 1:]
            for m in matchings(rest, contrib):
                yield [(a, b)] + m


k = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else "none"
out_names = [n for j in range(k) for n in (13 + 6 * j, 14 + 6 * j)]
contrib = {n: (n - 9) // 6 for n in out_names}
res = Counter(); found = []
for m in matchings(out_names, contrib):
    for pj in range(len(m)):
        try:
            r = build(k, mode, joins=m, probe_join=pj)
        except AssertionError:
            res["illegal"] += 1; continue
        except Exception as e:
            res[type(e).__name__] += 1; continue
        res["essential %d" % len(r["essential"])] += 1
        if len(r["essential"]) == k and len(found) < 20:
            found.append({x: r[x] for x in ("joins", "probe_join", "probe", "pattern", "directions", "tape")})
out = {"k": k, "mode": mode, "engine": os.environ.get("ENGINE", "law3"), "counts": dict(res), "witnesses": found}
json.dump(out, open(f"../results/matchings_{out['engine']}_k{k}_{mode}.json", "w"))
print(json.dumps({x: out[x] for x in ("k", "mode", "engine", "counts")}))
if found:
    print(json.dumps({x: found[0][x] for x in ("joins", "probe_join", "probe", "pattern")}))
