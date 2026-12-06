"""Screen the first legal old-name offers above the two privately grown readings."""
from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

from pysat.solvers import Glucose4

ROOT=Path(__file__).resolve().parents[2]
EPIC=Path(__file__).resolve().parent.name
sys.path.insert(0,str(ROOT/'experiments'/(EPIC+'A')/(EPIC+'A-E001_changed_kind')))
from readings import clauses,knot_test,pins,scan,word_set
sys.path.insert(0,str(ROOT/'research'/'GROWN-RECURSION-20261205-001R'/'independent'))
from grown_controls import native_gate

def cut_check(roster,cl,axes,wanted,old,missing):
    with Glucose4(bootstrap_with=clauses(roster+(cl,))) as board:
        returns=[w for w in wanted if board.solve(assumptions=pins(axes,w))]
        for w in missing:
            board.add_clause([-q for q in pins(old,w)])
        bypass=[w for w in returns if board.solve(assumptions=pins(axes,w))]
    return dict(restored=returns,with_source_reimposed=bypass)

def main():
    file=next((ROOT/'artifacts'/(EPIC+'K')).glob('*/reading.json.gz'))
    f=json.loads(gzip.decompress(file.read_bytes()))['first']
    base=tuple(map(tuple,f['base'])); events=f['events']
    stage=base+tuple(tuple(r['knot']) for r in events)
    source=tuple(f['read']['axes']);missing=f['read']['signed_lost_words']
    width=max(map(max,stage))+1
    old_grown=sorted(set(range(27,width))-set(source))
    prefix=scan(stage,source,old_grown)
    cuts={'joint':stage[:-1]}
    for i in f['read']['selected_lower_indices']:
        cuts[f'lower_{i}']=stage[:i]+stage[i+1:]
    stats=Counter()
    kept=[]
    for close, choices in prefix['options'].items():
        legal=None
        for marks,lost in choices.items():
            before=prefix['before'][marks]; after=before ^ lost
            if not knot_test(after):
                continue
            stats['proper_changed_tables']+=1
            if legal is None:legal=native_gate(stage+(close,))['passes']
            if not legal:continue
            stats['physically_legal_changed_tables']+=1
            axes=prefix['watch'][marks];wanted=list(word_set(lost))
            rep={role:cut_check(rows,close,axes,wanted,source,missing) for role,rows in cuts.items()}
            if not all(row['restored']==wanted and not row['with_source_reimposed'] for row in rep.values()):continue
            stats['passing_necessary_source_and_both_lower_conditions']+=1
            kept.append(dict(closing=close,axes=axes,lost=wanted,cuts=rep))
    held=prefix['held']
    spellings=sum(1 for pair in held for i in range(width) if i not in pair and tuple(sorted((*pair,i))) not in stage and set((*pair,i)) & set(old_grown))
    out=dict(five_birth_source_sha256=sha256(file.read_bytes()).hexdigest(),axes=source,newborns=old_grown,available_nonrepeating_old_spellings_using_a_watched_name=spellings,counts=stats,possible_for_paid_followup=kept)
    (ROOT/'research'/EPIC/'immediate_use.json').write_text(json.dumps(out,indent=2)+'\n')
    print(spellings,stats,len(kept))
if __name__=='__main__':main()
