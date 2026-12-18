"""Referee R1: the finding's further wT counts, from joint_wT.json.gz (classes under the lineage exchanges).

    wt_extra.py   -> ../out/wt_extra.json
"""
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / 'out'


def main():
    d = json.load(gzip.open(OUT / 'joint_wT.json.gz', 'rt'))
    rows = {analyse.key(r): r for r in d['rows']}
    orbs, where = analyse.orbits(analyse.lineage_exchanges())
    reps = [rows[o[0]] for o in orbs]
    J = [r for r in reps if r['joint']]
    kinds_read = sorted({['A4', 'B', 'C', 'D'][j[1] % 4] for r in J for j in r['joint'] if j[0] == 'one'})
    two = [(o, rows[o[0]]) for o in orbs if rows[o[0]]['two_crossings']]
    two_legal = [(o, r) for o, r in two if r['legal_ab']]
    two_joint = [(o, r) for o, r in two_legal if r['joint']]
    A4 = {0, 4, 8, 12}

    def clean(r):
        g = list(r['Ga']) + list(r['Gb'])
        return not (set(g) & A4) and not (set(r['Ga']) & set(r['Gb']))
    cl = [(o, r) for o, r in zip(orbs, reps) if r['joint'] and clean(r)]
    out = dict(classes=len(orbs), joint_classes=len(J), joint_configurations=sum(len(o) for o, r in zip(orbs, reps) if r['joint']),
               kinds_of_six_read_jointly=kinds_read,
               legal_two_crossing_classes=len(two_legal), two_crossing_joint_classes=len(two_joint),
               two_crossing_joint_configurations=sum(len(o) for o, r in two_joint),
               clean_joint_classes=len(cl), clean_joint_configurations=sum(len(o) for o, r in cl),
               clean_two_crossing=sum(r['two_crossings'] for o, r in cl),
               class_1281_like=[dict(Ga=r['Ga'], Gb=r['Gb'], joint_readers=[j[1] for j in r['joint'] if j[0] == 'one'])
                                for r in reps if (r['Ga'], r['Gb']) == ([1, 5], [2, 6])])
    (OUT / 'wt_extra.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
