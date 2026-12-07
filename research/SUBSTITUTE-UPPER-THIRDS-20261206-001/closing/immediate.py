"""Price immediate same-payer replacement with the archived physical gates."""

from dataclasses import asdict
from pathlib import Path
import gzip
import json
import sys
from time import perf_counter
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001'
sys.path.insert(0, str(PREVIOUS / 'alternatives'))
import same_payer_replay as prior
from verify_upper import paid_join
from fifth_payment import PaidFourth, fixed_original_parents

readout = sys.modules['readout']
menus = prior.menus


def save(name, item):
    data = json.dumps(item, separators=(',', ':'), sort_keys=True).encode()
    if name.endswith('.gz'):
        data = gzip.compress(data, mtime=0)
    (HERE / name).write_bytes(data)


def local_parent(source, stop):
    """An actual independently recovered elementary parent; the ambient ID is kept separately."""
    which = (stop - 1) // 10
    small = source.leaves[which]
    lo, hi, axes, words, cuts = next(row for row in small.leaf_checks if row[1] + 10*which == stop)
    window = source.tape[10*which + lo:stop]
    source_names = {z:source.n + k for k,z in enumerate(z for _,z,new in window if new)}
    physical = tuple(v+7*which if v >= source.n else v for v in axes)
    name = lambda v: source_names.get(v, v)
    isolated = menus.translate(window, name)
    axes = tuple(map(name, physical))
    two = menus.Branch(isolated, axes[-1], axes, words, cuts, len(isolated), (), (), None, 'two_original_causes')
    companion = tuple(sorted((two.moves[-2][0][1],two.output)))
    current = { 'output':physical[-1], 'axes':physical, 'losses':words, 'cuts':cuts, 'ancestors':(), 'mark':stop }
    return PaidFourth(two, companion), current


def sign_word(parents, n):
    pins = {}
    predicted = None
    for p in parents:
        assert p['axes'][-1] == p['output']
        orientation = None
        for word in p['losses']:
            candidate = dict(zip(p['axes'][:-1], map(int,word[:-1]), strict=True))
            if any(v >= n for v in candidate) or (predicted is not None and predicted != 1-int(word[-1])):
                continue
            if any(pins[v] != bit for v,bit in candidate.items() if v in pins):
                continue
            orientation = candidate, 1-int(word[-1])
            break
        if orientation is None:
            return None
        candidate, predicted = orientation
        pins.update(candidate)
    return pins, predicted


def elementary_payment(source, side):
    br = side.branch
    raw = readout.parent_raw(source.n, source.base, br)
    assert raw['passes'], raw['stage']
    table = raw['table']
    assert table['before_full'] and table['after_count'] == (1 << len(br.axes))-2 and table['newly_excluded_exactly_signed_pair']
    assert len(br.cuts) == len(set(br.cuts)) == 2
    paid = prior.matched_width.paid_controls(prior.faithful.NativeReplay(source.base), source.n, source.base,
                                             br.moves, br.axes, raw['signs'], raw['interventions'])
    assert paid['passes'] and paid['decoded_comparisons']==18
    return {'branch':asdict(br),'raw':raw,'paid':paid}


def cross(source, third, *, left_stop=14, right_stop=4):
    age = 20
    left, first = local_parent(source,left_stop)
    right, second = local_parent(source,right_stop)
    assert second['output'] == third
    sides = (left,right)
    records = (first,second)
    aligned = sign_word(records,source.n)
    assert aligned
    pins, sign = aligned
    pair, intended, fresh = source.tape[age-1]
    assert not fresh and intended != third
    tape = source.tape[:age-1] + ((pair,third,False),)
    output = tape[-2][1]
    axes = tuple(sorted(pins))+(output,)
    word = ''.join(str(pins[v]) for v in axes[:-1])+str(sign)
    common = set(first['axes'][:-1]) & set(second['axes'][:-1])
    spec = {'tape':tape,'parents':records,'outputs':(first['output'],second['output']),
            'axes':axes,'losses':(word,word.translate(menus.FLIP)),'third':output,'sign':sign,
            'serial_order':(1,0),'mode':'fresh_output'}
    physical_prep = tape[-2][0]
    observers = prior.EarlierWords()
    start = perf_counter()
    with prior.exact_only(observers), prior.declared_anchors(source.anchors):
        isolated = [elementary_payment(source, side) for side in sides]
        if len(common)==1:
            x, = common
            accepted, record = paid_join(source.n, source.base,sides,x,
                                        {'proposal':spec,'physical_left_pair':physical_prep},observers)
        else:
            accepted, record = disjoint_reading(source,sides,spec,pins,observers)
        elapsed = perf_counter()-start
    return {'age':age,'source':source.n,'third':third,'other_intended':intended,'written':menus.law(tape[-1]),
            'inputs_hash':prior.object_sha(source.base),'elapsed_s':round(elapsed,3),
            'complete_physical_tape':tape,'passes':accepted is not None,'shared_measured_originals':sorted(common),
            'parents':isolated,'actual':record,'distinct_prebirth_checks':list(observers.rows.values())}


def disjoint_reading(source,sides,spec,pins,observers):
    """Separate measured originals, same two original-cut and signed output gates."""
    n,base,tape=source.n,source.base,spec['tape']
    witness_shared = 4
    assert witness_shared in pins
    parents=tuple(s.branch for s in sides)
    polarity=prior.parent_polarity.parent_readings(n,base,parents,pins)
    assert polarity['agreed'] and polarity['both_words_reached']
    cuts={label:(i,age) for label,(i,age,_) in readout.top_interventions(spec).items()}
    failure = prior.earliest_cut_refusal(base,tape,cuts)
    if failure:
        return None, {'stage':'physical_cut_refusal','failure':failure}
    with patch.object(readout,'exact_table',prior.wide_reading.exact_table):
        raw=readout.top_raw(n,base,spec,(witness_shared,pins[witness_shared]))
    if not raw['passes']:
        return None, {'stage':raw['stage'],'raw':raw}
    assert raw['table']['before_full'] and raw['table']['newly_excluded_exactly_signed_pair']
    assert raw['width_above_both_parent_readings'] and raw['measured_grown_same_original']
    assert all(s['distinct_fixed_original_four_to_three']['passes'] and s['distinct_fixed_original_four_to_three']['complete_original']!=s['original'] for s in raw['signs'])
    same=[fixed_original_parents(n,base,parents,s['word'],spec['sign']^i,int(s['original'],16)) for i,s in enumerate(raw['signs'])]
    native=prior.faithful.NativeReplay(base)
    serial=[]
    for order in ((0,1),(1,0)):
        short,info=menus.together(parents,order,n)
        offset=info[0]['output']-parents[0].output
        payer=tuple(v+offset if v>=n else v for v in sides[0].retained_pair)
        h=n+sum(m[2] for m in short)
        complete=short+((payer,h,True),(tuple(sorted((info[0]['output'],h))),info[1]['output'],False))
        check=native.replay(complete)
        if not check['passes']:
            return None, {'stage':'serial_native_refusal','failed':check}
        observers.trace(base,check['trace'])
        serial.append({'order':order,'tape':complete,'whole':check})
    paid=prior.matched_width.paid_controls(native,n,base,tape,spec['axes'],raw['signs'],cuts)
    row={'proposal':spec,'raw':raw,'paid':paid,'fixed_original_parents':same,'serial_orders':serial,'polarity':polarity}
    if not paid['passes']:
        return None, {'stage':paid['stage'],'row':row}
    assert paid['decoded_comparisons']==2*(1+4*len(cuts))
    row['independent']=prior.wide_reading.independent_words(n,base,spec,raw)
    row['surviving_output_and_recurrence']=sys.modules['paid_search'].surviving_output(base,spec,raw)
    return True, {'stage':'paid_disjoint_measured_origins','winner':row}


if __name__ == '__main__':
    for third,stop in ((141,4),(144,8)):
        result=cross(prior.sources()[139],third,right_stop=stop)
        save(f'139-20-{third}.json.gz',result)
        print(third,result['passes'],result['actual']['stage'],result['elapsed_s'], flush=True)
