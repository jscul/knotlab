"""Recheck issued chronologies, all triple reads, and continuing fair schedules."""

from argparse import ArgumentParser
from collections import Counter
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic

from calibrate import grade, validate_fans
from engine import SEED, Board, Rule
from faith import exact_gate
from literal import ARCHIVED, full_menu
from search import observations


@cache
def witness_gate(written):
    frame = Board(written)
    return grade(frame, ARCHIVED, all_words=frame.n <= 12)


def legal(frame, rule):
    actual = full_menu(frame,rule)
    expected = {t:status for t,status in frame.menu(rule).items() if not isinstance(status,str)}
    assert actual == expected
    return actual


def replay(witness, rule, kind):
    frame = Board(SEED)
    tested = []
    for write in [None,*witness['writes']]:
        if write is not None:
            t = tuple(write)
            assert t in legal(frame, rule)
            payers = sorted(pair for pair in frame.boundary if set(pair) <= set(t))
            assert payers
            frame = frame.child(t)
        reading = witness_gate(frame.written)
        tested.append({'written_count':len(frame.rows),'written':write,
                       'payers':payers if write is not None else [],'reading':reading})
    assert frame.rows == list(map(tuple,witness['end']))
    assert frame.normalize().hex() == witness['canonical_hex']
    measured = observations(frame, rule, frame.menu(rule))
    assert kind in measured and json.loads(json.dumps(measured[kind])) == witness['observable']
    menu = legal(frame, rule)
    assert len(menu) == len([row for row in witness['full_next_menu'] if isinstance(row['verdict'],list)])
    return frame, {'checked_prefixes':tested,'lawful_next_writes':list(menu),'observed':measured[kind]}


def oldest_extension(frame, rule, kind, measured, maximum):
    first_seen = {}
    retained = []
    checked = 0
    while len(frame.rows) < maximum:
        menu = legal(frame,rule)
        if not menu:
            break
        options = {}
        for t in sorted(menu):
            key = ('new', t[:-1]) if t[-1] == frame.n else ('closed', t)
            first_seen.setdefault(key, len(first_seen))
            options[key] = t
        key = min(options,key=first_seen.__getitem__)
        t = options[key]
        retained.append({'knot':t,'payer_choices':sorted(p for p in frame.boundary if set(p)<=set(t)),
                         'older_actions_waiting_but_unavailable':sum(first_seen[k]<first_seen[key] for k in first_seen if k not in options),
                         'available_actions':len(menu),'first_seen_order':first_seen[key]})
        frame = frame.child(t)
        gate = exact_gate(frame)
        assert gate['passes']
        checked += gate['queries']
    status = observations(frame,rule,frame.menu(rule))
    if kind == 'locked_six':
        assert set(measured['names']) <= set(frame.locked())
    if kind == 'stranded_fifth':
        v = measured['name']
        assert v in frame.ends and frame.count[v] in (5,6)
    if kind == 'incompatible_fifths':
        assert not all(v not in frame.ends and frame.count[v] == 6 for v in measured['shared_pair'])
    if kind == 'coincident_development':
        now = frame.development()['collisions']
        assert all(any(set(initial) <= set(later) for later in now) for initial in measured['same_position'])
    return {'written_count':len(frame.rows),'more_writes':retained,'exact_table_queries':checked,
            'certificate_remains':True,'same_type_still_visible':kind in status,
            'still_open_names_with_six':frame.locked(),'final_boundary':frame.circuit(),
            'terminal':not legal(frame,rule)}


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('records',nargs='+',type=Path)
    ap.add_argument('--out',required=True,type=Path)
    args = ap.parse_args()
    began = monotonic()
    calibration = validate_fans()
    replayed, extensions = [], {}
    for file in args.records:
        data = json.loads(file.read_bytes())
        rule, mode = Rule(**data['rule']), data['mode']
        found = {}
        for kind, witness in data['certificates'].items():
            end, reading = replay(witness,rule,kind)
            found[kind] = reading
            if (mode,kind) in {('bare','locked_six'),('local','incompatible_fifths'),
                                ('both','stranded_fifth'),('strict_both','stranded_fifth'),
                                ('primitive_both','stranded_fifth'),('global_both','coincident_development')}:
                extensions[f'{mode}/{kind}'] = oldest_extension(end,rule,kind,reading['observed'],32)
        replayed.append({'mode':mode,'source':file.name,'sha256':sha256(file.read_bytes()).hexdigest(),
                         'verdicts':found,'wall_seconds_cumulative':monotonic()-began})
        print(mode,len(found),round(monotonic()-began,3),flush=True)
    outcome = {'advisor':calibration,'verified_modes':replayed,'fair_schedule_examples':extensions,
               'distinct_witness_prefixes':witness_gate.cache_info().currsize,
               'exact_comparisons':sum(len(x['verdicts']) for x in replayed),
               'elapsed_wall_seconds':monotonic()-began}
    args.out.write_text(json.dumps(outcome,indent=2)+'\n')


if __name__ == '__main__':
    main()
