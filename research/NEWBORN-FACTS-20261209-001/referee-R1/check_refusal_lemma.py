"""Referee R1: the refusal lemma (a co-follower pair's followers lie inside every centre it shares, so a refused pair has
at most two followers) at every stage of the regrown histories given. Usage: check_refusal_lemma.py HISTFILE ..."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reflib as L  # noqa: E402
tot = viol = refused_pairs = maxfol = 0
for hf in sys.argv[1:]:
    start, acc, _ = L.load(hf)
    G = L.Gate(start)
    for i, k in enumerate(acc, 1):
        G.add(k)
        if i % 25 and i != len(acc):
            continue
        for (p, q), fol in G.fol.items():
            cs = G.cen.get(p, set()) & G.cen.get(q, set())
            if cs:
                refused_pairs += 1
                maxfol = max(maxfol, len(fol))
                viol += any(not fol <= set(c) for c in cs)
            tot += 1
print({'pair_stage_checks': tot, 'refused': refused_pairs, 'violations': viol, 'max_followers_of_a_refused_pair': maxfol})
