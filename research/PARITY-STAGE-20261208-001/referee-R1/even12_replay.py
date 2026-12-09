"""Referee R1: replay the grown order of the even 12-name stage as the archived pair law (cadence one) would see it:
names relabeled in order of first appearance (the generator numbers fresh names consecutively), each birth holding a
held pair with an old or fresh third, my own re-implementation of the generator's three-law refusal (bad_fan, from its
docstring) on every prefix, and growth.faithful on every prefix. Run from the repository root."""
from itertools import combinations
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref

order = json.loads((Path(__file__).resolve().parent / 'out' / 'even12.json').read_text())['grown_order']
lab = {}
for t in order:
    for v in t:
        if v not in lab:
            lab[v] = len(lab)
seq = [tuple(sorted(lab[v] for v in t)) for t in order]


def pairs3(t):
    a, b, c = t
    return (((a, b), c), ((a, c), b), ((b, c), a))


fans, centres = {}, {}
steps = []
for i, t in enumerate(seq):
    known = {v for s in seq[:i] for v in s}
    heldpairs = {p for s in seq[:i] for p, _ in pairs3(s)}
    kind = 'start' if i == 0 else ('fresh' if len(set(t) - known) == 1 else 'old')
    holds_pair = i == 0 or any(p in heldpairs for p, _ in pairs3(t))
    fresh_is_next = i == 0 or all(v == len(known) for v in set(t) - known)
    for p, z in pairs3(t):
        fans.setdefault(p, set()).add(z)
        centres.setdefault(z, set()).add(p)
    bad = False
    for (x, y), z in pairs3(t):
        for v in fans[(x, y)]:
            if v == z:
                continue
            link = (min(v, z), max(v, z))
            if any(w not in (x, y) for w in fans.get(link, ())):
                bad = True
        for p in centres.get(x, set()) & centres.get(y, set()):
            if z not in p:
                bad = True
    steps.append({'birth': list(t), 'kind': kind, 'holds_held_pair': holds_pair, 'fresh_name_is_next': fresh_is_next,
                  'three_law_refusal': bad, 'gate': ref.gate_faithful(seq[:i + 1])})
rec = {'relabeled_order': [list(t) for t in seq], 'steps': steps,
       'all_accepted': all(s['holds_held_pair'] and s['fresh_name_is_next'] and not s['three_law_refusal'] and s['gate']
                           for s in steps),
       'fresh_births': sum(s['kind'] == 'fresh' for s in steps), 'old_births': sum(s['kind'] == 'old' for s in steps)}
print(json.dumps({k: v for k, v in rec.items() if k != 'steps'}))
(Path(__file__).resolve().parent / 'out' / 'even12_replay.json').write_text(json.dumps(rec, indent=1) + '\n')
