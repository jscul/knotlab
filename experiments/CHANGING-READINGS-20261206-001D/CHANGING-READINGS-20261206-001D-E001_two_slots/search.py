"""Exact finite tests on the first possible two-introduction continuations."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
from gzip import decompress
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]
OLD = "GROWN-RECURSION-20261205-001"
sys.path.insert(0, str(ROOT / "research" / (OLD + "R") / "independent"))
from grown_controls import held_pairs, native_gate
from grown_census import cnf

def lit(name, value):
    return (name + 1) * (1 if value else -1)

def pins(names, values):
    return [lit(n, v) for n, v in zip(names, values, strict=True)]

def knot(pair, third):
    return tuple(sorted((*pair, third)))

def load_origin(group):
    ticket = OLD + "L"
    file = ROOT / "artifacts" / ticket / (ticket + "-E001_free_marks") / "sources" / f"group-{group}.json.gz"
    raw = file.read_bytes()
    origin = json.loads(decompress(raw))["origin"]
    return origin, sha256(raw).hexdigest()

def table(board, axes):
    """Global complement gives the other eight words exactly."""
    found = set()
    for end in product(range(2), repeat=len(axes)-1):
        word = (0, *end)
        if board.solve(assumptions=pins(axes, word)):
            found.update((word, tuple(1-x for x in word)))
    return found

def invert(word):
    return tuple(1-x for x in word)

def typed_words(v, bit):
    x, y = (*v, 0, bit), (*v, 1, 1-bit)
    return {x, y, invert(x), invert(y)}

class MixedPairs:
    """Store shared old assignments making two paying pairs simultaneously mixed."""
    def __init__(self, stage, pairs, width, fixed):
        self.board = Glucose4(bootstrap_with=cnf(stage))
        self.turn = 0
        self.fixed = fixed
        self.pairs = pairs
        self.words = [0] * len(pairs)
        self.indicators = {}
        for index, (a, b) in enumerate(pairs):
            m = width + 1 + index
            self.indicators[(a,b)] = m
            a, b = a+1, b+1
            for clause in ((a,b,-m),(-a,-b,-m),(-a,b,m),(a,-b,m)):
                self.board.add_clause(clause)

    def shared(self, i, j):
        if self.words[i] & self.words[j]:
            return True
        a, b = self.indicators[self.pairs[i]], self.indicators[self.pairs[j]]
        if not self.board.solve(assumptions=self.fixed+[a,b]):
            return False
        model = self.board.get_model()
        mask = 1 << self.turn
        self.turn += 1
        for k, pair in enumerate(self.pairs):
            if model[self.indicators[pair]-1] > 0:
                self.words[k] |= mask
        return True

@contextmanager
def solver(stage):
    with Glucose4(bootstrap_with=cnf(stage)) as board:
        yield board

def fixed_classes(board, axes, first, second, width):
    """All names fixed equally within each sign, reversing between the two target words."""
    signs = [pins(axes, word) for word in (first,second)]
    models = []
    for sign in signs:
        if not board.solve(assumptions=sign):
            return []
        models.append([int(i > 0) for i in board.get_model()[:width]])
    result = [[],[]]
    for i in range(width):
        v,w = models[0][i],models[1][i]
        if v != w and not any(board.solve(assumptions=s+[lit(i,1-b)]) for s,b in zip(signs,(v,w),strict=True)):
            result[v].append(i)
    return result

def observed(stage, axes):
    with solver(stage) as board:
        return table(board, axes)

def support_controls(origin, stage, prefix, close, axes, expected):
    marker = origin["marker"]
    out = {}
    for role in ("bare_R","omit_J","omit_M","omit_D"):
        cut = tuple(law for idx,law in enumerate(stage) if idx not in origin["cuts"][role])
        with solver(cut + prefix + (close,)) as board:
            returned = expected & table(board, axes)
            for missing in marker["words"]:
                board.add_clause([-p for p in pins(marker["axes"],map(int,missing))])
            bypass = returned & table(board, axes)
        out[role] = {"returns":sorted(returned), "returns_with_old_reading_reimposed":sorted(bypass)}
    return out

def primary(origin, count, cap):
    stage = tuple(tuple(sorted(k)) for k in origin["stage"])
    oldaxes = tuple(origin["marker"]["axes"])
    oldword = tuple(map(int,origin["marker"]["words"][0]))
    h = 1 + max(max(s) for s in stage)
    k = h+1
    pairs = sorted(held_pairs(stage))
    stats = Counter()
    cases = []
    gates = {}
    pair_limit = len(pairs) if cap is None else min(cap,len(pairs))
    for retain in combinations(range(4),2):
        names = tuple(oldaxes[i] for i in retain)
        v = tuple(oldword[i] for i in retain)
        axes = (*names,h,k)
        mixture = MixedPairs(stage,pairs,h,pins(names,v))
        for i,p in enumerate(pairs[:pair_limit]):
            intro = knot(p,h)
            second = [(j,r) for j,r in enumerate(pairs)]
            second.extend((None,(n,h)) for n in p)
            for j,r in second:
                stats['ordered_introduction_pairs_times_retained_set'] += 1
                independent = j is not None
                if mixture.shared(i,j if independent else i):
                    stats['common_old_state_eliminates_masks'] += 2 if independent else 1
                    if independent:
                        continue
                    bits = (0,)  # Equal incoming values; opposite are eliminated.
                else:
                    bits = (0,1)
                prefix = (intro,knot(r,k))
                pre = stage + prefix
                with solver(pre) as board:
                    if len(table(board,axes)) != 16:
                        stats['already_restricted_prefix_retained_settings'] += 1
                        continue
                    payers = set(pairs) | set(combinations(prefix[0],2)) | set(combinations(prefix[1],2))
                    for b in bits:
                        stats['target_masks_examined_after_filter'] += 1
                        expected = typed_words(v,b)
                        f,g = (*v,0,b),(*v,1,1-b)
                        for group in fixed_classes(board,axes,f,g,k+1):
                            if h not in group and k not in group:
                                continue
                            for close in combinations(group,3):
                                if close[-1] < h or close in pre:
                                    continue
                                pay = set(combinations(close,2)) & payers
                                if not pay:
                                    continue
                                stats['closing_triples_before_full_table'] += 1
                                post = observed(pre+(close,),axes)
                                if len(post) != 12 or post & expected:
                                    continue
                                signature = prefix + (close,)
                                for j0 in range(1,4):
                                    step = signature[:j0]
                                    if step not in gates:
                                        gates[step] = native_gate(stage+step)
                                    if not gates[step]['passes']:
                                        stats['different_readings_refused_physically'] += 1
                                        break
                                else:
                                    stats['physically_legal_different_readings'] += 1
                                    cuts = support_controls(origin,stage,prefix,close,axes,expected)
                                    passed = all(len(s['returns'])==4 and not s['returns_with_old_reading_reimposed'] for s in cuts.values())
                                    stats['passing_upstream_filters'] += int(passed)
                                    cases.append(dict(introductions=prefix,first_pair=p,second_pair=r,
                                         closing=close,closing_payers=sorted(pay),axes=axes,lost=sorted(expected),
                                         upstream=cuts,full_controls_needed=passed))
        stats['old_state_certificates'] += mixture.turn
        mixture.board.delete()
    return {'pairs':len(pairs),'first_payers_completed':pair_limit,'retained_sets':6,
            'stage_length':len(stage),'width':h,'marker':origin['marker'],
            'counts':stats,'physical_cases':cases}

def main():
    args = ArgumentParser()
    args.add_argument('--first-payers',type=int)
    args.add_argument('--groups',nargs='+',type=int,default=[4,5])
    args.add_argument('--out',required=True,type=Path)
    options = args.parse_args()
    data = {}
    for g in options.groups:
        started = perf_counter()
        source, digest = load_origin(g)
        data[g] = primary(source,0,options.first_payers)
        data[g].update(source_sha256=digest,seconds=perf_counter()-started)
        print(g,data[g]['counts'],data[g]['seconds'],flush=True)
    options.out.parent.mkdir(parents=True,exist_ok=True)
    options.out.write_text(json.dumps(data,indent=2)+'\n')

if __name__=='__main__':
    main()
