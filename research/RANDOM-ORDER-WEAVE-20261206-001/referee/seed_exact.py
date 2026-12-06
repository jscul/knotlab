"""Exhaust the whole-visible size range, keeping both common uniform weight conventions."""

from collections import Counter
from fractions import Fraction
import json
import sys

from physical_menu import Physical, RESEARCH, Table, canonical
sys.path.insert(0,str(RESEARCH/'READ-PAIRS-20261206-001/referee'))
from history import tape


def fraction(x):
    return str(x)


def search(maximum=18):
    table=Table()
    source=tape((0,1,2),maximum)[0]
    first=((0,1,2),)
    frontier={first:{'rows':first,'path':[], 'uniform_payer':Fraction(1), 'uniform_row':Fraction(1),
                     'number_of_paid_traces':1,'number_of_row_traces':1}}
    levels=[]
    for m in range(1,maximum+1):
        reference_shape=canonical(tuple(source[:m])); following={}; traps=[];menu_sizes=Counter()
        inherited_count=0; exceptions_off_reference=0
        for key,cell in frontier.items():
            board=Physical(cell['rows'])
            assert len(board.counts)<=20
            if key==reference_shape:
                inherited_count+=1
                actual,scans=board.offers(table,True)
            else:
                # A larger connected donor cannot conceal a name from any of these saturated views.
                # The sole possible earlier whole-roster donor at size m is the uniform reference itself.
                actual=[]
                for p in board.singles:
                    if all(board.counts[v]==3 for v in p):
                        t=tuple(sorted((*p,board.next)))
                        assert board.local_ok(t,p) and Physical((*board.rows,t)).faithful()
                        actual.append((p,-1,t))
                exceptions_off_reference+=len(actual)
                scans=[]
            rows={t for p,z,t in actual}; menu_sizes[len(actual),len(rows)]+=1
            if not actual:
                literal,all_scans=board.offers(table,True)
                assert not literal and len(all_scans)==len(board.singles)
                traps.append({'rows':board.rows,'canonical_rows':key,'path':cell['path'],
                              'all_singly_held':all_scans, 'uniform_payer':fraction(cell['uniform_payer']),
                              'uniform_row':fraction(cell['uniform_row']),
                              'number_of_paid_traces':cell['number_of_paid_traces'],
                              'number_of_row_traces':cell['number_of_row_traces']})
                continue
            written=set()
            for p,z,t in actual:
                next_rows=board.rows+(t,)
                next_key=canonical(next_rows)
                step={'before':m,'payer':p,'old_third_or_fresh':z,'written_row':t,
                      'physical_paid_options':len(actual),'distinct_written_options':len(rows)}
                hit=following.setdefault(next_key,{'rows':next_rows, 'path':cell['path']+[step],
                                                   'uniform_payer':Fraction(0),'uniform_row':Fraction(0),
                                                   'number_of_paid_traces':0,'number_of_row_traces':0})
                hit['uniform_payer']+=cell['uniform_payer']/len(actual)
                hit['number_of_paid_traces']+=cell['number_of_paid_traces']
                if t not in written:
                    hit['uniform_row']+=cell['uniform_row']/len(rows)
                    hit['number_of_row_traces']+=cell['number_of_row_traces']
                    written.add(t)
        assert sum(s['uniform_payer'] for s in frontier.values())==sum(s['uniform_row'] for s in frontier.values())==1
        levels.append({'written':m,'unlabelled_classes':len(frontier),'honest_source_classes':inherited_count,
                       'distinct_exception_transitions_off_reference':exceptions_off_reference,
                       'menu_sizes_paid_and_written':[[*k,n] for k,n in sorted(menu_sizes.items())],
                       'number_of_dead_classes':len(traps)})
        if traps:
            return {'complete_levels':levels,'first_dead_written':m,'extra_after_one_knot':m-1,
                    'total_earliest_dead_probability_uniform_paid_offer':fraction(sum(Fraction(v['uniform_payer']) for v in traps)),
                    'total_earliest_dead_probability_uniform_written_knot':fraction(sum(Fraction(v['uniform_row']) for v in traps)),
                    'first_dead_classes':traps}
        frontier=following
    return {'complete_levels':levels,'first_dead_written':None,'certified_through':maximum}


if __name__=='__main__':
    print(json.dumps(search(),indent=2))
