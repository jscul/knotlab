"""Score the frozen predictions of DEEP-PARTS over the stored runs."""
import glob, json
from collections import Counter

for w in ("name", "pair"):
    runs = [r for r in (json.load(open(f)) for f in sorted(glob.glob(f"../results/deep_{w}_*_10000.json"))) if r["seed"] != 999]
    done = [r for r in runs if not r.get("stopped_at")]
    print(w, "histories", len(runs), "complete", len(done), "censored", [r["seed"] for r in runs if r.get("stopped_at")])
    if not done:
        continue
    for c in ("2000", "5000", "10000"):
        hist = Counter()
        for r in done:
            for k, v in r["checkpoints"][c]["joint_hist"].items():
                hist[int(k)] += v
        n = sum(hist.values())
        mean = sum(k * v for k, v in hist.items()) / max(1, n)
        mx = max((r["checkpoints"][c]["joint_max"] for r in done), default=0)
        cnt = sum(r["checkpoints"][c]["joint_count"] for r in done) / len(done)
        q = sorted(k for k, v in hist.items() for _ in range(v))
        med = q[len(q) // 2] if q else 0
        print(f"  at {c}: joint conditions per history {cnt:.1f}; width mean {mean:.2f}, median {med}, largest {mx}; "
              f"widest held by parts of {sorted(r['checkpoints'][c]['widest_in_part_of'] for r in done)}")
    zero = sum(1 for r in done for v in r["checkpoints"].values() if v["largest_joint_count"] == 0)
    allc = sum(len(r["checkpoints"]) for r in done)
    print(f"  largest part holds no joint condition at {zero}/{allc} checkpoints")
    for r in done:
        nk = r["new_kind_births"]
        before = sum(1 for b in nk if b <= 5000); after = len(nk) - before
        print(f"  seed {r['seed']}: kinds {r['kinds']}, top-5 share {r['top5_share']:.4f}, new kinds <=5000 {before}, >5000 {after}")
    widths = Counter()
    for r in done:
        for k, v in r["checkpoints"]["10000"]["joint_hist"].items():
            widths[int(k)] += v
    print("  width distribution at 10000:", dict(sorted(widths.items())))
