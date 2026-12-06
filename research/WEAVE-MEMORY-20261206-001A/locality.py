"""Check which exact two-step input is sufficient for guarded closing readiness."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from engine import Board, SEED
from faith import exact_gate
from literal import full_menu
from search import MODES, expand, history


def induced(board, roots, radius):
    reached = set(roots)
    for _ in range(radius):
        reached.update({v for row in board.rows if reached.intersection(row) for v in row})
    return sorted(reached), [row for row in board.rows if reached.issuperset(row)]


def record(before, after, write, payer, center, close, prior):
    exact_before = full_menu(before, MODES['both'])
    exact_after = full_menu(after, MODES['both'])
    old_fresh = tuple(sorted((*payer, before.n)))
    new_fresh = tuple(sorted((*payer, after.n)))
    assert close in exact_before and center in exact_before[close] and close not in exact_after
    assert write in exact_before and old_fresh not in exact_before and new_fresh in exact_after
    assert exact_gate(before)['passes'] and exact_gate(after)['passes']
    exact = {'before_with_close':exact_gate(before.child(close)),
             'after_with_close_counterfactual':exact_gate(after.child(close)),
             'after_with_fresh':exact_gate(after.child(new_fresh))}
    assert all(report['passes'] for report in exact.values())
    return {'before_writes':prior, 'external_write':write,'ready_before':close,
            'checked_fresh_payer':payer,'closing_center':center,'before_count':len(before.rows),'after_count':len(after.rows),
            'two_step_single_name_same':induced(before,(center,),2)==induced(after,(center,),2),
            'two_step_pair_same':induced(before,payer,2)==induced(after,payer,2),
            'before_root_pair_induced':induced(before,payer,2),'after_root_pair_induced':induced(after,payer,2),
            'guarded_fresh_before':False,'guarded_fresh_after':True,
            'exact_table_queries':{k:report['queries'] for k,report in exact.items()}}


def probe(max_knots):
    rule = MODES['both']
    layers = [{SEED:None}]
    examined = 0
    failures = 0
    found = {}
    for size in range(1,max_knots):
        for key in sorted(layers[-1]):
            b = Board(key)
            menu = b.menu(rule)
            fresh_blocked = [t for t,v in menu.items() if v == 'close_first']
            closers = [(t, v[0]) for t,v in menu.items() if isinstance(v,tuple) and v]
            if not fresh_blocked:
                continue
            for write, status in menu.items():
                if status != ():
                    continue
                this = b.child(write)
                after_menu = this.menu(rule)
                examined += 1
                for close,v in closers:
                    if v in write or after_menu.get(close) != 'adjacent_open_fifths':
                        continue
                    for t in fresh_blocked:
                        payer = t[:-1]
                        if v not in payer or after_menu.get((*payer,this.n)) != ():
                            continue
                        failures += 1
                        single = induced(b,(v,),2)==induced(this,(v,),2)
                        double = induced(b,payer,2)==induced(this,payer,2)
                        if not single and not double:
                            continue
                        real, prior = history(key,layers)
                        # The event is stored in the currently canonical names.
                        # Its two-step counterfactual itself uses those exact names.
                        complete = record(b,this,write,payer,v,close,prior)
                        complete['canonical_before_rows'] = b.rows
                        complete['prior_in_its_original_chronological_labels'] = real.rows
                        if single:
                            found.setdefault('center_only',complete)
                        if double:
                            found.setdefault('payer_endpoints',complete)
        following = {}
        expand(layers[-1],following,rule)
        layers.append(following)
        if 'payer_endpoints' in found:
            break
    return {'reached_through_knots':len(layers),'lawful_external_writes_checked':examined,
            'changes_in_guarded_readiness_matching_the_target':failures,'examples':found}


if __name__ == '__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--max-knots',type=int,default=12)
    ap.add_argument('--out',required=True,type=Path)
    args=ap.parse_args()
    observed=probe(args.max_knots)
    args.out.write_text(json.dumps(observed,indent=2)+'\n')
    print(args.out,sha256(args.out.read_bytes()).hexdigest())
