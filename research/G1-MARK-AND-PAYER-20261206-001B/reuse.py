"""Exhaust six unchanged-law births and test all histories reaching each fixed physical roster."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR_A = ROOT / 'research/GROWN-ORDER-20261206-001A'
BANK = ROOT / 'research/GROWN-ORDER-20261206-001/language/active_language.json.gz'
sys.path.insert(0,str(PRIOR_A))
import grow

BASE = ('ABC','ACD','BCE')
FORWARD = ('ABC','ACD','ADG','BCE','CDF','DFH','DGI','DHI','HIJ')
SWAP = str.maketrans('ABDE','BAED')
NEW = '+'


def mirror(word):
    return ''.join(sorted(word.translate(SWAP)))


def mirror_rows(rows):
    return tuple(sorted(mirror(t) for t in rows))


REVERSE = mirror_rows(FORWARD)
INSTRUMENT = grow.Instrument()
for key, images in grow.read(BANK)['allowed_third_images'].items():
    assert len(images) == 1
    INSTRUMENT.add(bytes.fromhex(key), images[0], ('complete_original_law',))
assert len(INSTRUMENT.positive) == 461


@cache
def board(rows):
    names = tuple(sorted(set(''.join(rows))))
    assert names[:3] == tuple('ABC')
    to_id = {c:i for i,c in enumerate(names)}
    numeric = tuple(sorted(tuple(to_id[c] for c in row) for row in rows))
    return names, grow.Roster(numeric)


@cache
def menu(rows):
    names, physical = board(rows)
    offers, _, _ = INSTRUMENT.menu(physical)
    return tuple(sorted((''.join(names[v] for v in o.payer), NEW if o.third==grow.FRESH else names[o.third]) for o in offers))


def child(rows, t):
    return tuple(sorted((*rows,t)))


def action_row(rows, payer, third):
    fresh = chr(ord(max(''.join(rows))) + 1)
    return ''.join(sorted(payer + (fresh if third == NEW else third)))


def indicator(rows, payer):
    options = dict(menu(rows))
    if payer in options:
        return 'fresh' if options[payer] == NEW else 'old_' + options[payer]
    owned = sum(set(payer) <= set(t) for t in rows)
    return ('absent','singly_held_idle','already_spent')[owned]


def core_birth_valid(payer, third, row, names):
    for v, required in (('D', 'AC'), ('E', 'BC')):
        if v in row and v not in names:
            if payer != required or third != NEW:
                return False
    return True


@cache
def histories(target):
    # A bijection from any putatively equal final state renames its entire history onto target.
    states = {(('ABC',), ''): (1, ())}
    for _ in range(1, len(target)):
        future = {}
        for (rows, order), (count, trail) in states.items():
            names = set(''.join(rows))
            for payer, third in menu(rows):
                relevant = [t for t in target if t not in rows and set(payer) < set(t)]
                for row in relevant:
                    x, = set(row) - set(payer)
                    if not (third == x or (third == NEW and x not in names)):
                        continue
                    if not core_birth_valid(payer, third, row, names):
                        continue
                    first = order or (row if row in ('ACD','BCE') else '')
                    k = child(rows,row), first
                    n, path = future.get(k,(0, (*trail, payer+'>'+row)))
                    future[k] = n + count, path
        states = future
    return {order: (n,t) for (rows,order),(n,t) in states.items() if rows == target}


def outside_projection(rows):
    names, numeric = board(rows)
    masks = [sum(1 << v for v in row) for row in numeric.rows]
    index = tuple(names.index(c) for c in 'ABCDE')
    words = set()
    for word in range(1 << len(names)):
        if all(0 < (word & m) < m for m in masks):
            words.add(''.join(str(word >> i & 1) for i in index))
    return tuple(sorted(words))


def receipt(rows):
    return {kind: {'histories': count, 'paid_writes': path} for kind,(count,path) in histories(rows).items()}


def apply_suffix(rows, trace):
    for payer, third, row in trace:
        if (payer, third) not in menu(rows):
            return {'live': False, 'last_roster': rows, 'first_unavailable': [payer,third,row], 'menu':menu(rows)}
        x, = set(row) - set(payer)
        if (third == NEW and x in ''.join(rows)) or (third != NEW and x != third):
            return {'live': False, 'last_roster': rows, 'first_inconsistent_third': [payer,third,row]}
        rows = child(rows,row)
    return {'live': True, 'roster': rows, 'menu': menu(rows)}


def compare(rows, opposite):
    assert set(menu(opposite)) == {(mirror(p),mirror(z)) for p,z in menu(rows)}
    return [{'payer':p, 'third':z, 'at_same_pair_in_opposite_mark':indicator(opposite,p),
             'different_physical_offer':(p,z) not in menu(opposite), 'opposite_mark_payer':mirror(p),
             'opposite_mark_third':mirror(z)} for p,z in menu(rows)]



def incidence_count_reader(rows):
    knot_counts = Counter(''.join(rows))
    pairs = Counter(''.join(p) for t in rows for p in combinations(t,2))
    return {'number_of_knots_per_name':dict(sorted(knot_counts.items())),
            'singly_held_pairs_on_one_and_two_knot_names':
                sorted(p for p,count in pairs.items() if count==1 and sorted(knot_counts[v] for v in p)==[1,2])}


def deletion_controls(rows):
    mark = sorted(set(rows)-set(BASE))
    result = []
    for t in mark:
        smaller = tuple(row for row in rows if row != t)
        has_all = set('ABCDE') <= set(''.join(smaller))
        try:
            physical_gate = board(smaller)[1].whole_gate()['whole_gate_passes']
        except (AssertionError, ValueError, KeyError, TypeError, StopIteration):
            physical_gate = False
        payments = menu(smaller) if physical_gate else ()
        previous = histories(smaller) if physical_gate and has_all else {}
        result.append({'removed':t, 'physical_gate':physical_gate, 'same_law_reached':bool(previous),
                       'possible_orders':sorted(previous), 'available_payments':payments})
    return {'original_extra_knots':mark, 'single_knot_removals':result,
            'all_six_removed':{'roster':BASE,'offers':menu(BASE),'orders':receipt(BASE)}}

def state_key(rows):
    names, roster = board(rows)
    assert names[:10] == tuple('ABCDEFGHIJ')
    key, _ = roster.anchored(10)
    return key


def compute(depth):
    base_words = outside_projection(BASE)
    seed_controls = {'unmarked':{'rows':BASE,'offered':menu(BASE),'binary_core':base_words},
                     'source_sha256':sha256(BANK.read_bytes()).hexdigest(), 'source_entries':len(INSTRUMENT.positive),
                     'forward_initial_one_step_reader':incidence_count_reader(FORWARD),
                     'reverse_initial_one_step_reader':incidence_count_reader(REVERSE),
                     'forward_mark_removals':deletion_controls(FORWARD), 'reverse_mark_removals':deletion_controls(REVERSE)}
    levels = []
    active = {state_key(FORWARD): (FORWARD, (), 1)}
    erasures = []
    for offset in range(depth+1):
        following = {}
        summaries = []
        for rows, trace, paths in active.values():
            opposite = mirror_rows(rows)
            old = histories(rows)
            peer = histories(opposite)
            assert set(old) <= {'ACD','BCE'} and 'ACD' in old
            assert {mirror(o):n for o,(n,_) in old.items()} == {o:n for o,(n,_) in peer.items()}
            assert board(rows)[1].whole_gate()['whole_gate_passes']
            assert board(opposite)[1].whole_gate()['whole_gate_passes']
            options = compare(rows,opposite)
            protected = len(old)==1
            summaries.append({'roster':rows,'trace_from_nine':trace,'paths_to_this_anchored_class':paths,
                              'counts_from_ABC':{k:v[0] for k,v in old.items()},
                              'opposite_counts_from_ABC':{k:v[0] for k,v in peer.items()},
                              'positive_menu_compared_to_mirror':options, 'order_protected':protected,
                              'same_suffix_without_original_mark':apply_suffix(BASE,trace),
                              'same_suffix_after_opposite_mark_replacement':apply_suffix(REVERSE,trace),
                              'original_five_binary_words_unchanged':outside_projection(rows)==base_words})
            if not protected:
                erasures.append({'knots':rows,'trace_from_nine':trace,'all_orders':receipt(rows),
                                 'mirror_knots':opposite,'mirror_orders':receipt(opposite)})
            if offset == depth or not protected:
                continue
            for payer, third in menu(rows):
                t = action_row(rows,payer,third)
                added = child(rows,t)
                key = state_key(added)
                if key in following:
                    x,w,n=following[key]; following[key]=(x,w,n+paths)
                else:
                    following[key]=(added,(*trace,(payer,third,t)),paths)
        levels.append({'births_after_nine':offset,'anchored_classes':len(summaries),
                       'paid_paths':sum(a['paths_to_this_anchored_class'] for a in summaries),
                       'order_protected_classes':sum(a['order_protected'] for a in summaries),
                       'states':summaries})
        active=following
        if not active:
            break
    evidence={'registered_six_birth_cap':depth,'controls':seed_controls,
              'nine_start':{'forward':{'rows':FORWARD,'orders':receipt(FORWARD),'menu':menu(FORWARD)},
                            'reverse':{'rows':REVERSE,'orders':receipt(REVERSE),'menu':menu(REVERSE)}},
              'first_loss_seen':erasures[0] if erasures else None, 'all_erasure_classes':erasures, 'levels':levels}
    return evidence


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--depth',type=int,default=6)
    ap.add_argument('--output',type=Path)
    opt=ap.parse_args()
    assert 0 <= opt.depth <=6
    now=perf_counter()
    report=compute(opt.depth)
    report['seconds']=round(perf_counter()-now,5)
    if opt.output: opt.output.write_text(json.dumps(report,separators=(',',':'))+'\n')
    print([(l['births_after_nine'],l['anchored_classes'],l['paid_paths'],l['order_protected_classes']) for l in report['levels']])
    print('seconds',report['seconds'])
