"""Independent exact check from physical eight-place rows. Standard library only."""
import argparse
from collections import Counter
from functools import cache
from itertools import combinations
import json
from pathlib import Path


class Diagram:
    """Ordered binary decision diagram with complemented references."""
    def __init__(self):
        self.nodes = [(10**8, 0, 0), (10**8, 1, 1)]
        self.index = {}
        self.and_cache = {}

    def node(self, name, low, high):
        if low == high:
            return low
        if high < 0:
            return -self.node(name, -low, -high)
        key = name, low, high
        if key not in self.index:
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
        return self.index[key]

    def and_(self, a, b):
        if a == -1 or b == -1 or a == -b:
            return -1
        if a == 1 or a == b:
            return b
        if b == 1:
            return a
        if a > b:
            a, b = b, a
        key = a, b
        if key not in self.and_cache:
            av, al, ah = self.nodes[abs(a)]
            bv, bl, bh = self.nodes[abs(b)]
            first = min(av, bv)
            if av != first:
                al = ah = a
            elif a < 0:
                al, ah = -al, -ah
            if bv != first:
                bl = bh = b
            elif b < 0:
                bl, bh = -bl, -bh
            self.and_cache[key] = self.node(first, self.and_(al, bl), self.and_(ah, bh))
        return self.and_cache[key]

    def parity(self, names, bit):
        root = 1 if bit == 0 else -1
        for name in sorted(names, reverse=True):
            root = self.node(name, root, -root)
        return root

    def cube(self, fixed):
        root = 1
        for name, bit in sorted(fixed.items(), reverse=True):
            root = self.node(name, -1, root) if bit else self.node(name, root, -1)
        return root

    def some(self, root, remove):
        @cache
        def rec(z):
            if abs(z) == 1:
                return z
            key, lo, hi = self.nodes[abs(z)]
            if z < 0:
                lo, hi = -lo, -hi
            a, b = rec(lo), rec(hi)
            if key in remove:
                return -self.and_(-a, -b)
            return self.node(key, a, b)
        return rec(root)

    def flip(self, root, names):
        @cache
        def rec(z):
            if abs(z) == 1:
                return z
            if z < 0:
                return -rec(-z)
            key, lo, hi = self.nodes[z]
            if key in names:
                lo, hi = hi, lo
            return self.node(key, rec(lo), rec(hi))
        return rec(root)


class Unavailable(ValueError):
    pass


class State:
    def __init__(self, manager, tape):
        self.manager = manager
        seed = tuple(range(1, 9))
        live = dict.fromkeys(seed, 0)
        seen = set(seed)
        graph = [Counter() for _ in range(1+len(tape))]
        for v, row in enumerate(tape, 1):
            assert len(row) == len(set(row)) == 8
            absent = [x for x in row[:2] if x not in live]
            if absent:
                raise Unavailable(tuple(absent))
            assert seen.isdisjoint(row[2:])
            for x in row[:2]:
                u = live.pop(x)
                graph[u][v] += 1
                graph[v][u] += 1
            live.update(dict.fromkeys(row[2:], v))
            seen.update(row[2:])

        self.live = live
        self.groups = [set() for _ in graph]
        for name, owner in live.items():
            self.groups[owner].add(name)
        self.pair_cache = {}
        self.total = 1 ^ (len(graph) % 2)
        root = manager.parity(live, self.total)
        # With odd total demand, exclude each possible single constant exception.
        for v, exposed in enumerate(self.groups):
            remaining = set(range(len(graph))) - {v}
            cut_tests = []
            while remaining:
                component = {remaining.pop()}
                stack = list(component)
                while stack:
                    nxt = graph[stack.pop()].keys() & remaining
                    remaining -= nxt
                    component.update(nxt)
                    stack.extend(nxt)
                letters = set().union(*(self.groups[u] for u in component))
                attach = sum(graph[v][u] for u in component) % 2
                offset = len(component) % 2
                if 2*len(letters) > len(live):
                    letters = live.keys() - letters
                    offset ^= self.total
                cut_tests.append((letters, attach, offset))
            for b in (0, 1):
                forbidden = manager.cube(dict.fromkeys(exposed, b))
                for letters, attach, offset in cut_tests:
                    forbidden = manager.and_(forbidden, manager.parity(letters, offset ^ (attach*b)))
                root = manager.and_(root, -forbidden)
        self.root = root

    def meet(self, a, b):
        assert a != b and a in self.live and b in self.live
        pair = tuple(sorted((self.live[a], self.live[b])))
        if pair not in self.pair_cache:
            changed = self.manager.flip(self.root, {a, b})
            self.pair_cache[pair] = self.manager.and_(self.root, changed) != -1
        return self.pair_cache[pair]

    def project(self, names):
        return self.manager.some(self.root, self.live.keys() - set(names))


def mixed(manager, names):
    all_zero = manager.cube(dict.fromkeys(names, 0))
    all_one = manager.cube(dict.fromkeys(names, 1))
    return manager.and_(-all_zero, -all_one)


def prepared(manager, state, names):
    n = set(names)
    inner = state.project(n)
    outside = state.project(state.live.keys() - n)
    expected = manager.and_(manager.parity(n, 1), manager.and_(mixed(manager, names[:4]), mixed(manager, names[4:])))
    assert inner == expected
    assert manager.and_(inner, outside) == state.root
    count = sum((i.bit_count() % 2 != j.bit_count() % 2)
                for i in range(1, 15) for j in range(1, 63))
    assert count == 432


def changes(before, after):
    names = sorted(before.live.keys() & after.live.keys())
    return {(a, b) for a, b in combinations(names, 2) if before.meet(a, b) and not after.meet(a, b)}


def legal_prefixes(manager, rows, skip=None):
    actual = []
    states = [State(manager, actual)]
    for idx, row in enumerate(rows, 1):
        if idx != skip:
            assert states[-1].meet(*row[:2]), (idx, skip, row)
            actual.append(row)
        state = State(manager, actual)
        assert state.root != -1, (idx, skip)
        states.append(state)
    return states


def report_pair(states, i, pair):
    return [state.meet(*pair) for state in states[i-1:i+1]]


def read_rows(part):
    return tuple(tuple(x) for x in part['rows'].values())


def full_count(manager, state):
    names = sorted(state.live)
    position = {x:i for i,x in enumerate(names)}
    @cache
    def count(z, start):
        if abs(z) == 1:
            return 1 << (len(names)-start) if z == 1 else 0
        if z < 0:
            return (1 << (len(names)-start)) - count(-z, start)
        name, lo, hi = manager.nodes[z]
        at = position[name]
        return (1 << (at-start)) * (count(lo, at+1)+count(hi, at+1))
    return count(state.root, 0)


def matched_identity(variants):
    manager = Diagram()
    report = {}
    for cut in (14, 15, 18, 22, 23, 24):
        a,b = (State(manager, read_rows(v)[:cut]) for v in variants)
        assert a.live.keys() == b.live.keys()
        same = a.root == b.root
        assert same == (cut != 18)
        report[str(cut)] = [len(a.live), same]
        if cut == 22:
            assert len(a.live) == 96
            report['missing_on_96_individual_names'] = str(full_count(manager, a))
    tapes = [read_rows(v) for v in variants]
    assert [i for i,(x,y) in enumerate(zip(*tapes), 1) if x != y] == [16, 17, 18]
    overlap = []
    for tape in tapes:
        def owner(x):
            return next(i for i,row in enumerate(tape,1) if x in row[2:])
        issuer = {owner(x) for x in tape[16][:2]}
        assert len(issuer)==1
        overlap.append(bool(issuer & {owner(x) for x in tape[14][:2]}))
    assert overlap == [False,True]
    return report


def comparison(case, expected_restored, pins=None):
    manager = Diagram()
    rows = read_rows(case)
    h, f = case['earlier_loss'], case['later_loss']
    first_watch, second_watch = case['earlier_watch'], case['later_watch']
    actual = legal_prefixes(manager, rows)
    omitted = legal_prefixes(manager, rows, h)
    cut = case['cut_ten']
    names = case['prepared_ten']
    prepared(manager, actual[cut], names)
    early = actual[case['first_prepared_ten_cut']]
    prepared(manager, early, names)
    assert report_pair(actual, h, first_watch) == [True, False]
    assert report_pair(actual, f, second_watch) == [True, False]
    old_losses = changes(actual[f-1], actual[f])
    restored = [p for p in sorted(old_losses) if report_pair(omitted, f, p) == [True, True]]
    assert len(old_losses) == 20 and len(restored) == expected_restored
    assert report_pair(omitted, f, second_watch)==[True, bool(expected_restored)]
    parities=[q for q in (0,1) if manager.and_(omitted[cut].root, manager.parity(names,q^1)) != -1]
    assert parities == ([0,1] if expected_restored else [0])
    receipt=rows[h-1][2:]
    assert all(x in actual[f].live and x not in omitted[f].live for x in receipt)
    assert actual[f].meet(*receipt[:2])
    if pins is not None:
        expected = {(x,y) for x in (51,56) for y in (*range(88,93),*range(142,147))}
        assert old_losses == expected
        bits = dict(zip(pins['common_exterior_names'],map(int,pins['word']),strict=True))
        common = actual[f].live.keys() & omitted[f].live.keys()
        assert len(bits)==80 and len(common)==98
        acted_family = set(case['prepared_ten']) - set(rows[f-2][:2]) - set(rows[f-1][:2])
        acted_family.update(set(rows[f-2][2:]) - set(rows[f-1][:2]))
        acted_family.update(rows[f-1][2:])
        assert len(acted_family)==18 and set(bits) == common - acted_family
        pin = manager.cube(bits)
        assert manager.and_(pin, actual[f].root) != -1
        if expected_restored:
            w = set(second_watch)
            assert not w & bits.keys()
            meet = manager.and_(omitted[f].root, manager.flip(omitted[f].root,w))
            for bit in (0,1):
                both = manager.cube(dict.fromkeys(w,bit))
                assert manager.and_(manager.and_(meet,pin),both) != -1
        control = tuple(case['paid_receipt_control']['row'])
        extra = rows[:f-1]+(control,)+rows[f-1:]
        assert actual[f-1].meet(*control[:2])
        b, a = (State(manager, extra[:n]) for n in (f, f+1))
        assert b.root != -1 and a.root != -1 and b.meet(*rows[f-1][:2])
        assert b.meet(*second_watch) and not a.meet(*second_watch)
        try:
            State(manager, rows[:h-1]+rows[h:f-1]+(control,))
        except Unavailable as exc:
            assert exc.args == (control[:2],)
        else:
            raise AssertionError("absent receipt was spent")
    return {'actual_and_retained_prefix_payments':[len(rows),len(rows)-1],
            'old_survivor_losses':len(old_losses), 'restored_on_single_omission':len(restored),
            'earlier_entrance_parities_remaining':parities}


def delayed(case, order, expected_restored):
    manager = Diagram()
    old = case['rows']
    tape = tuple(tuple(old[nm]) for nm in order)
    h = order.index('earlier loss')+1
    f = order.index('later loss')+1
    assert h == 14 and f == 24 and order.index('prepare ten')+1 == 22
    assert tuple(old['earlier loss']) == (63,60,93,94,95,96,97,98)
    actual=legal_prefixes(manager,tape)
    omitted=legal_prefixes(manager,tape,h)
    for n in (22,23,24):
        baseline=State(manager,read_rows(case)[:n])
        assert actual[n].live.keys() == baseline.live.keys() and actual[n].root == baseline.root
    p=case['later_watch']
    assert report_pair(actual,h,case['earlier_watch'])==[True,False]
    assert report_pair(actual,f,p)==[True,False]
    assert report_pair(omitted,f,p)==[True,bool(expected_restored)]
    losses=changes(actual[f-1],actual[f])
    assert len(losses)==20
    assert sum(report_pair(omitted,f,p)==[True,True] for p in losses)==expected_restored
    return [22,23,24]


def first_services(case):
    rows = read_rows(case)[:22]
    names = tuple(case['prepared_ten'])
    counts = Counter()
    for a,b in combinations(names,2):
        manager=Diagram()
        # All new names are fresh. One common label set suffices across these alternatives.
        row=(a,b,*range(501,507))
        after=State(manager,rows+(row,))
        assert after.root != -1
        survivors=tuple(x for x in names if x not in (a,b))
        assert all(after.meet(i,j) for i,j in combinations(survivors,2))
        counts[(a in names[:4]) + (b in names[:4])]+=1
    assert counts=={0:15,1:24,2:6}
    return {'both_six':counts[0], 'cross':counts[1], 'both_four':counts[2],
            'old_internal_pairs_tested_per_service':28}


def primitive_control(tape):
    """Directly enumerate all assignments, including the spent inputs, at three small cuts."""
    manager = Diagram()
    counts=[]
    for prefix in (0,1,2):
        rows = tape[:prefix]
        state = State(manager,rows)
        visible = sorted(state.live)
        full = (tuple(range(1,9)),) + rows
        hidden = sorted(set().union(*map(set,full))-set(visible))
        order = visible + hidden
        index = {name:i for i,name in enumerate(order)}
        masks = [sum(1 << index[name] for name in row) for row in full]
        can = bytearray(1 << len(visible))
        low = len(can)-1
        good = {0,1,3,5,7,8}
        for assignment in range(1 << len(order)):
            if all((assignment & holder).bit_count() in good for holder in masks):
                can[assignment & low] = 1
        for exterior, allowed in enumerate(can):
            z=state.root
            while abs(z)!=1:
                name,left,right=manager.nodes[abs(z)]
                child=(right if exterior & (1 << index[name]) else left)
                z=child if z>0 else -child
            assert (z==-1) == bool(allowed)
        counts.append(sum(can))
    return counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('frozen', type=Path)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    evidence = json.loads(args.frozen.read_text())
    variants=[evidence['matched_preparations'][k] for k in ('0','1')]
    if args.pilot:
        print(json.dumps(matched_identity(variants), indent=2))
    else:
        pins=evidence['fixed_common_exterior_after_later_loss']
        out={'identity':matched_identity(variants), 'direct_primitive_allowed_counts':primitive_control(read_rows(variants[0]))}
        for i,case in enumerate(variants):
            key=('negative','positive')[i]
            out[key]=comparison(case,20*i,pins)
            order=evidence['delayed_first_double_control'][str(i)]['physical_order']
            out[key]['delayed_matching_cuts']=delayed(case,order,20*i)
        sub=evidence['three_four_singles_local_control']
        out['three_singles']=comparison(sub['three'],20)
        out['four_singles']=comparison(sub['four'],0)
        out['first_actual_services']=first_services(variants[0])
        print(json.dumps(out,indent=2))
