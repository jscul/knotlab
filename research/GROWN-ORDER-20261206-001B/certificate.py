"""Independently enumerate real donor bijections and all physical orders of the two marked rosters."""
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / 'READ-PAIRS-20261206-001A'
sys.path.insert(0, str(ARCHIVE))
from histories import FRESH, trajectory

SEED = ('ABC',)
FORWARD = ('ACD', 'ABF', 'BFG', 'BCE', 'BEH', 'BGH')
MIRROR = str.maketrans('ABDE', 'BAED')


def mirrored(row):
    return ''.join(sorted(row.translate(MIRROR)))


def written(source):
    return tuple(sorted(source))


@cache
def frames(n):
    return tuple(trajectory(n))


def map_row(row, image):
    return tuple(sorted(image[v] for v in row))


def isomorphisms(rows, ref):
    left = Counter(''.join(rows))
    right = Counter(v for t in ref for v in t)
    if sorted(left.values()) != sorted(right.values()) or len(rows) != len(ref):
        return
    degrees = sorted(set(left.values()))
    domains = [sorted(v for v in left if left[v] == d) for d in degrees]
    codomains = [tuple(permutations(sorted(v for v in right if right[v] == d))) for d in degrees]
    target = set(ref)
    for pieces in product(*codomains):
        image = {a:b for sources, outputs in zip(domains, pieces) for a,b in zip(sources, outputs)}
        if {map_row(row, image) for row in rows} == target:
            yield image


@cache
def actual(rows):
    frame = frames(9)[len(rows)-1]
    possibilities = set()
    matches = 0
    for mapping in isomorphisms(rows, frame.rows):
        back = {v:k for k,v in mapping.items()}
        for payer, third, _, _ in frame.offers:
            pair = ''.join(sorted(back[i] for i in payer))
            possibilities.add((pair, '+' if third == FRESH else back[third]))
        matches += 1
    return tuple(sorted(possibilities)), matches


def other(pair, row):
    single, = set(row) - set(pair)
    return single


def checked_step(rows, row, payer):
    menu, matches = actual(rows)
    x = other(payer, row)
    out = '+' if x not in ''.join(rows) else x
    assert (payer, out) in menu
    return written((*rows, row)), {'before': rows, 'all_offers': menu, 'reference_bijections': matches,
                                 'write': row, 'payer': payer, 'third': out}


def local(rows, pair, radius):
    reached = set(pair)
    for _ in range(radius):
        reached |= set(''.join(t for t in rows if set(t) & reached))
    return written(t for t in rows if set(t) <= reached)


def local_map(left, lpair, right, rpair):
    corners = sorted(set(''.join(left)))
    targets = sorted(set(''.join(right)))
    if len(corners) != len(targets):
        return None
    for order in permutations(targets):
        image = dict(zip(corners, order))
        if {image[v] for v in lpair} == set(rpair) and {''.join(sorted(image[v] for v in t)) for t in left} == set(right):
            return image
    return None


@cache
def truth(rows):
    names = sorted(set(''.join(rows)))
    states = [dict(zip(names, word)) for word in product('01', repeat=len(names))
              if all(len({word[names.index(v)] for v in row}) > 1 for row in rows)]
    for tri in combinations(names, 3):
        forms = {tuple(s[v] for v in tri) for s in states}
        if ''.join(tri) in rows:
            assert forms == set(product('01', repeat=3)) - {('0',)*3, ('1',)*3}
        else:
            assert len(forms) == 8
    core = 'ABCDE'
    view = sorted({''.join(s[v] for v in core) for s in states}) if set(core) <= set(names) else None
    return len(states), view


def compatible_orders(target):
    """Every chronology for these named knots; no other write can occur on an append-only path to this target."""
    out = []
    def visit(rows, steps):
        if rows == target:
            out.append(steps)
            return
        names = set(''.join(rows))
        for payer, third in actual(rows)[0]:
            for t in target:
                if t in rows or not set(payer) < set(t):
                    continue
                x = other(payer,t)
                if not ((third == '+' and x not in names) or x == third):
                    continue
                visit(written((*rows,t)),steps + ((payer,t),))
    visit(SEED, ())
    return out


def classify_orders(orders):
    counts = Counter()
    examples = {}
    for history in orders:
        path = [row for _,row in history]
        kind = 'ACD_before_BCE' if path.index('ACD') < path.index('BCE') else 'BCE_before_ACD'
        first = path[0]
        counts[kind, first] += 1
        examples.setdefault((kind, first), history)
    return [{'relative_order': o, 'first_write': f, 'histories': n, 'example':examples[o,f]}
            for (o,f),n in sorted(counts.items())]


def named_read(rows, payer):
    counts = Counter(''.join(rows))
    for v in payer:
        end = other(v, payer)
        if counts[v] != 4 or counts[end] != 1:
            continue
        row, = [t for t in rows if set(payer) <= set(t)]
        if counts[other(payer, row)] == 3:
            return True
    return False


def branch(reverse=False):
    rows = SEED
    receipts = []
    payers = ('AC','AB','BF','BC','BE','BG')
    f = mirrored if reverse else (lambda x:x)
    for row, pair in zip(FORWARD,payers):
        rows, observed = checked_step(rows,f(row),f(pair))
        count, projected = truth(rows)
        observed['new_state_full_binary_models'] = count
        observed['new_state_projected_ABCDE'] = projected
        receipts.append(observed)
    marked = receipts[4]['before']
    at_six = receipts[5]['before']
    at_seven = rows
    mark_menu, _ = actual(marked)
    assert mark_menu == ((f('BE'), '+'),)
    six = set(actual(at_six)[0])
    assert six == {(f('BG'),f('H')),(f('BH'),f('G'))}
    assert {''.join(sorted(p+v)) for p,v in six} == {f('BGH')}
    base = written(('ABC','ACD','BCE'))
    assert set(actual(base)[0]) == {('AD','+'),('BE','+')}
    one_mark = written(t for t in marked if t != f('BFG'))
    assert actual(one_mark)[0] == ()
    candidates = {''.join(p) for t in marked for p in combinations(t,2)
                  if sum(set(p)<=set(k) for k in marked)==1}
    seen = {p for p in candidates if named_read(marked,p)}
    assert seen == {f('BE')}
    be,bg=f('BE'),f('BG')
    lead,end = local(marked,be,1), local(marked,bg,1)
    iso = local_map(lead,be,end,bg)
    assert iso is not None and local_map(local(marked,be,2),be,local(marked,bg,2),bg) is None
    report = {}
    for label,roster in [('marked_five',marked),('after_read_six',at_six),('after_reuse_seven',at_seven)]:
        orders = compatible_orders(roster)
        report[label] = {'knots':roster,'order_counts_and_receipts':classify_orders(orders),
                         'complete_five_name_allowed_words':truth(roster)[1]}
        if label == 'marked_five':
            report[label]['every_paid_chronology'] = orders
    assert len({s['relative_order'] for s in report['marked_five']['order_counts_and_receipts']}) == 1
    assert len({s['relative_order'] for s in report['after_read_six']['order_counts_and_receipts']}) == 2
    return {'steps':receipts,'chronology_controls':report,
            'unique_payer_by_two_step_counts':sorted(seen), 'one_step_indistinguishable_payer':bg,
            'one_step_rooted_bijection':iso,
            'last_writer_only_removed':{'knots':one_mark,'menu':actual(one_mark)[0]},
            'both_writer_knots_removed':{'knots':base,'menu':actual(base)[0],'allowed_ABCDE':truth(base)[1]}}


def six_seed_spellings(branches):
    checked = 0
    for perm in permutations('ABC'):
        table = str.maketrans('ABC', ''.join(perm))
        def renamed(s):
            return ''.join(sorted(s.translate(table)))
        for branch_data in branches:
            for receipt in branch_data['steps']:
                source = written(renamed(t) for t in receipt['before'])
                menu = {(renamed(p), renamed(third)) for p, third in receipt['all_offers']}
                assert set(actual(source)[0]) == menu
                assert (renamed(receipt['payer']), renamed(receipt['third'])) in menu
                checked += 1
    return {'six_seed_permutations':6, 'complete_positive_menus_checked':checked}


if __name__ == '__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path)
    opt=ap.parse_args()
    result={'forward':branch(),'reverse':branch(True)}
    result['seed_permutation_control']=six_seed_spellings((result['forward'], result['reverse']))
    if opt.output:
        opt.output.write_text(json.dumps(result,indent=1)+'\n')
    for side in ('forward', 'reverse'):
        r=result[side]
        print(side, [(stage,[(x['relative_order'],x['first_write'],x['histories']) for x in checks['order_counts_and_receipts']])
                     for stage,checks in r['chronology_controls'].items()])
