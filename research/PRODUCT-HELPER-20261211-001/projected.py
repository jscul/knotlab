"""Check the relation deduced by the coordinator from the actual ancestor roster.

Run from the repository root with PYTHONPATH=tools. Independent of the SAT
replay, this uses exact minimal supports, then evaluates the two polarities.
"""
import json
from pathlib import Path
import subprocess
import sys


def check(row):
    w = row["width"]
    mask = (1 << w) - 1
    def extends(bits):
        return all(bits & (1 << int(i)) or not any(bits & z == z for z in family)
                   for i, family in row["supports"].items())
    lost = [bits for bits in range(1 << w) if not extends(bits) and not extends(mask^bits)]
    assert len(lost) == 2 and lost[0]^lost[1] == mask
    names = ['c'+str(i) for i in range(w)]
    cnf = ';'.join(' '.join(('~' if bits >> i & 1 else '')+v for i,v in enumerate(names))
                   for bits in lost)
    cmd = [sys.executable,'-B','-m','knotlab','check','--cnf',cnf,'--loops',
           *names[:-1],'--contact',names[-1],'--json']
    rep = json.loads(subprocess.check_output(cmd))
    assert rep['variables'] == names
    omitted = sorted(format(b,'0'+str(w)+'b')[::-1] for b in lost)
    assert rep['is_knot'] and rep['minimum_width'] == w
    assert len(rep['allowed']) == 2**w-2 and not set(omitted).intersection(rep['allowed'])
    return dict(T=row['T'], omitted=omitted, allowed=len(rep['allowed']), **{
        v:rep[v] for v in ('is_knot','invisible_in_parts','binding','coexistence','minimum_width')})


if __name__ == '__main__':
    maximum = int(sys.argv[1]) if len(sys.argv)>1 else 16
    rows = json.loads(Path(__file__).with_name('crosscheck.json').read_text())
    pairs = zip(rows[::2],rows[1::2],strict=True)
    answers = []
    for left,right in pairs:
        assert left['width'] == right['width'] and left['supports'] == right['supports']
        if left['width'] <= maximum:
            answers.append(check(left))
    print(json.dumps(answers,indent=2))
