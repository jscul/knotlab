"""Read strict majorities by projecting the possible prescriptions of six zeros."""
from collections import Counter
from itertools import combinations, product
from functools import reduce
from pathlib import Path
import argparse
import json
import resource
from time import perf_counter


HERE = Path(__file__).resolve().parent
G5 = ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6))
C6 = ((0, 3, 6), (1, 3, 6), (1, 4, 8), (1, 5, 7), (2, 4, 8), (2, 5, 7))
OMITTED = tuple(product(range(3), repeat=3))


def bits(mask):
    while mask:
        first = mask & -mask
        yield first
        mask ^= first


def packed(names):
    return sum(1 << x for x in names)


def encode(stage):
    names = sorted(set().union(*stage))
    indexes = {x: k for k, x in enumerate(names)}
    return tuple(packed(indexes[x] for x in law) for law in stage), names


def minimal(clauses):
    antichain = []
    for clause in sorted(set(clauses), key=int.bit_count):
        if not any(c & clause == c for c in antichain):
            antichain.append(clause)
    return antichain


def zero_conflicts(laws, n):
    """Bounded positive projection. The markers are never resolved away."""
    all_bits = (1 << n) - 1
    # Bit ranges in one clause are positive raw, negative raw, positive marker.
    formula = set(laws) | {k << n for k in laws}
    free = list(bits(all_bits))
    formula.update((x << n) | (x << (2*n)) for x in free)

    def viable(markers):
        return markers.bit_count() <= 6 and (
            markers.bit_count() <= 3 or all((k & markers).bit_count() <= 3 for k in laws))

    while free:
        # Resolve the variable giving the fewest possible pairs next.
        x = min(free, key=lambda b: sum(bool(c & b) for c in formula)
                * sum(bool(c & (b << n)) for c in formula))
        free.remove(x)
        positive = [c ^ x for c in formula if c & x]
        negative = [c ^ (x << n) for c in formula if c & (x << n)]
        formula = {c for c in formula if not c & (x | (x << n))}
        resolvents = set()
        for a in positive:
            for b in negative:
                c = a | b
                if c & (c >> n) & all_bits:  # a raw variable of both signs
                    continue
                if viable(c >> (2*n)):
                    resolvents.add(c)
        if resolvents:
            formula = set(minimal(formula | resolvents))
    return tuple(sorted(c >> (2*n) for c in formula))


def project_strict_zeros(laws, n):
    """Strip laws that can always be settled for a strict six-zero prescription.

    At most three prescribed distinctions lie on one law. With four private
    distinctions a removed law has a free choice whatever the other values.
    This also holds in reverse removal order.
    """
    remaining = list(laws)
    while remaining:
        used = multiple = 0
        for law in remaining:
            multiple |= used & law
            used |= law
        peeled = [law for law in remaining if (law & ~multiple).bit_count() < 4]
        if len(peeled) == len(remaining):
            break
        remaining = peeled
    if not remaining:
        return ()
    members = tuple(bits(reduce(int.__or__, remaining)))
    if len(members) == n:
        return zero_conflicts(remaining,n)
    renamed = {b: 1<<i for i,b in enumerate(members)}
    compact = [sum(renamed[b] for b in bits(k)) for k in remaining]
    return tuple(sum(members[b.bit_length()-1] for b in bits(m))
                 for m in zero_conflicts(compact,len(members)))


def read_supports(laws, n):
    """Which names conflict within a strict block."""
    conflict = {b: 0 for b in bits((1 << n) - 1)}
    for k in laws:
        for b in bits(k):
            conflict[b] |= k
    return conflict


def all_equal_forbidden(laws, n, obstructions):
    """Cover the 27 ways of asking for two zeros per block; complete all hits.

    The first answer is any full disjoint strict roster excluding 000. Each
    step requires a conflict in an as-yet-uncovered six-zero prescription.
    New members may occupy only its still free places. Unchosen anonymous
    places remain freely completable after a successful cover.
    """
    conflicts = read_supports(laws, n)
    all_bits = (1 << n) - 1
    seen, covered = set(), set()
    visits = 0
    blocked = 0

    def completions(blocks):
        if blocks in covered:
            return
        covered.add(blocks)
        if all(b.bit_count() == 3 for b in blocks):
            answers.add(blocks)
            return
        i = next(i for i, b in enumerate(blocks) if b.bit_count() < 3)
        occupied = blocks[0] | blocks[1] | blocks[2]
        for x in bits(all_bits ^ occupied):
            if not conflicts[x] & blocks[i]:
                ext = list(blocks)
                ext[i] |= x
                completions(tuple(sorted(ext)))

    def search(blocks):
        nonlocal visits, blocked
        if blocks in seen:
            return
        seen.add(blocks)
        visits += 1
        filled = tuple(tuple(bits(b)) + (0,) * (3 - b.bit_count()) for b in blocks)
        used = blocks[0] | blocks[1] | blocks[2]
        # The prescription with fewest new places usually decides first.
        pending = []
        for omitted in OMITTED:
            keep = tuple(b ^ values[t] for b, values, t in zip(blocks, filled, omitted))
            fixed = keep[0] | keep[1] | keep[2]
            if not any(c & fixed == c for c in obstructions):
                pending.append((6 - fixed.bit_count(), fixed, keep))
        if not pending:
            blocked += 1
            completions(blocks)
            return
        room, fixed, keep = min(pending)
        if not room:
            return
        forbidden = used ^ fixed
        allowed = [2 - part.bit_count() for part in keep]
        next_nodes = set()
        for c in obstructions:
            if c & forbidden:
                continue
            new = c & ~fixed
            if new.bit_count() > room:
                continue
            members = tuple(bits(new))
            def insert(i, updated, left):
                if i == len(members):
                    next_nodes.add(tuple(sorted(updated)))
                    return
                x = members[i]
                for j, current in enumerate(updated):
                    if left[j] and not current & conflicts[x]:
                        updated[j] |= x
                        left[j] -= 1
                        insert(i + 1, updated, left)
                        left[j] += 1
                        updated[j] ^= x
            insert(0, list(blocks), allowed.copy())
        for node in next_nodes:
            search(node)
    answers = set()
    # A size-k conflict pins at most two of the three places per
    # block. Each block leaves 3, 2 or 1 possible omitted places.
    max_coverage = (27,18,12,8,4,2,1)
    if sum(max_coverage[c.bit_count()] for c in obstructions) >= 27:
        search((0, 0, 0))
    return answers, visits, blocked


def structural_witness(laws, n):
    """Return one eligible roster, exhausting the search in the absence case."""
    if n < 9:
        return None
    masks = read_supports(laws, n)
    free = (1 << n) - 1
    def blocks(available):
        for a in bits(available):
            after_a = available & -((a << 1)) & ~masks[a]
            for b in bits(after_a):
                after_b = after_a & -((b << 1)) & ~masks[b]
                for c in bits(after_b):
                    yield a | b | c
    for a in blocks(free):
        for b in blocks(free ^ a):
            c = next(blocks(free ^ a ^ b), None)
            if c:
                return (a, b, c)
    return None


def exact_qualifiers(stage, index_blocks, n_start):
    """Truth of the six words, locality and deletion, via exact Boolean checks."""
    from pysat.solvers import Solver
    laws, names = encode(stage)
    n = len(names)
    as_ids = lambda m: [b.bit_length() for b in bits(m)]
    block_ids = [as_ids(b) for b in index_blocks]
    supports = [as_ids(k) for k in laws]
    clauses = [[co*x for x in k] for k in supports for co in (1,-1)]
    def fixing(target):
        return [[(1 if w else -1)*x for x in pair] for w, g in zip(target, block_ids)
                for pair in combinations(g, 2)]
    words = []
    for word in product((0,1), repeat=3):
        with Solver(bootstrap_with=clauses + fixing(word)) as solver:
            if solver.solve():
                words.append(''.join(map(str,word)))
    local = []
    # A second independent allowed state with the same values at this law,
    # and opposite majorities, disproves functional dependence.
    copied = [[(x+n if x>0 else x-n) for x in cl] for cl in clauses]
    for i, group in enumerate(block_ids):
        for j, law in enumerate(supports):
            equals = [cl for x in law for cl in ([-x,x+n],[x,-x-n])]
            difference = [[-x,-y] for x,y in combinations(group,2)]
            difference += [[x+n,y+n] for x,y in combinations(group,2)]
            with Solver(bootstrap_with=clauses + copied + equals + difference) as solver:
                if not solver.solve():
                    local.append((i,j))
    needed = []
    zero = fixing((0,0,0))
    for j in range(len(laws)):
        with Solver(bootstrap_with=clauses[:2*j] + clauses[2*j+2:] + zero) as solver:
            if solver.solve():
                needed.append(j)
    return {'blocks': [[names[x-1] for x in group] for group in block_ids],
            'upper_words': words, 'local_readings': local, 'needed_laws': needed,
            'every_law_needed': len(needed) == len(stage),
            'a_birth_needed': any(j>=n_start for j in needed),
            'qualifies': len(words)==6 and '000' not in words and '111' not in words and not local}


def inspect_stage(stage, n_start):
    laws, names = encode(stage)
    n = len(names)
    opportunity = structural_witness(laws,n)
    if opportunity is None:
        return {'eligible': False, 'hits': [], 'zero_excluding': 0, 'visits': 0}
    obstructions = project_strict_zeros(laws,n)
    rosters, visits, blocked = all_equal_forbidden(laws,n,obstructions)
    details = [exact_qualifiers(stage, b, n_start) for b in sorted(rosters)]
    return {'eligible': True, 'hits': [d for d in details if d['qualifies']],
            'zero_excluding':len(rosters), 'rejected_after_cover':[d for d in details if not d['qualifies']],
            'conflicts': dict(Counter(m.bit_count() for m in obstructions)),
            'visits':visits, 'covered_partial_rosters':blocked}


def direct_small(stage, n_start):
    laws, names = encode(stage)
    n = len(names)
    allowed = [s for s in range(1<<n) if all(s & k not in (0,k) for k in laws)]
    blocks = [packed(t) for t in combinations(range(n),3) if all((packed(t)&k).bit_count()<=1 for k in laws)]
    readings = [sum(1<<i for i,s in enumerate(allowed) if (s & b).bit_count()>=2) for b in blocks]
    full = (1 << len(allowed))-1
    kept = set()
    zero_missing = set()
    for i,j,k in combinations(range(len(blocks)),3):
        if (blocks[i] | blocks[j] | blocks[k]).bit_count()!=9:
            continue
        if readings[i] | readings[j] | readings[k] != full:
            continue
        item = tuple(sorted([blocks[i],blocks[j],blocks[k]]))
        zero_missing.add(item)
        if exact_qualifiers(stage,item,n_start)['qualifies']:
            kept.add(item)
    return len(allowed), zero_missing, kept


def controls():
    result = []
    controls = [('five imposed laws',G5),('six imposed laws',C6),
                ('five imposed laws with final law deleted',G5[:-1]),
                ('six imposed laws with final law deleted',C6[:-1]),
                ('four-law cover plus a disjoint three-place law',
                 ((0,3,6),(0,4,7),(1,3,7),(1,4,6),(2,5,8)))]
    for label,stage in controls:
        laws, names = encode(stage)
        actual = inspect_stage(stage,len(stage)-1)
        allowed, absent, hits = direct_small(stage,len(stage)-1)
        projected = zero_conflicts(laws,len(names))
        # Read every legal prescription of up to six zeros independently.
        legal = tested = 0
        states = [s for s in range(1<<len(names)) if all(s&k not in (0,k) for k in laws)]
        for size in range(min(6,len(names))+1):
            for z in combinations(range(len(names)),size):
                zero = packed(z)
                if any((k & zero).bit_count()>3 for k in laws):
                    continue
                directly_impossible = not any(not (s & zero) for s in states)
                assert directly_impossible == any(c & zero == c for c in projected)
                tested += 1
                legal += int(not directly_impossible)
        assert actual['zero_excluding']==len(absent) and len(actual['hits'])==len(hits)
        result.append({'label': label,'allowed_states':allowed,'direct_zero_excluding':len(absent),
                       'direct_hits':len(hits),'legal_zero_prescriptions':tested,'extendible_prescriptions':legal,
                       'details':actual})
    return result


def archive_status(folder):
    table = {}
    for path in sorted(folder.glob('Q*.jsonl')):
        form = path.name[:2]
        for line in path.read_text().splitlines():
            row = json.loads(line)
            for s in row['rounds']:
                m = s.get('not read')
                table[form, row['start'], s['round']] = 'read' if m is None else ('time' if m=='time' else 'size')
    return table


def main():
    from growth_replay import FORMS, iter_stages, load_sample
    p = argparse.ArgumentParser()
    p.add_argument('--limit',type=int,default=1000)
    p.add_argument('--max-size',type=int,default=100000)
    p.add_argument('--output',type=Path)
    p.add_argument('--controls',action='store_true')
    args = p.parse_args()
    t0 = perf_counter()
    if args.controls:
        out = {'controls':controls()}
    else:
        final = archive_status(HERE.parent/'out')
        first = archive_status(HERE.parent/'out'/'first_pass')
        sample = list(load_sample().items())[:args.limit]
        cache = {}
        def read(stage,n_start):
            # Start size matters only for the birth labels on a hit.
            key = tuple(sorted(tuple(sorted(law)) for law in stage))
            if key not in cache:
                r = inspect_stage(stage,n_start)
                if not r['zero_excluding']:
                    cache[key] = r
                return r
            return cache[key]
        forms = {}
        totals = Counter()
        for form in FORMS:
            categories = {}
            examples = []
            starts = {}
            for index,source in sample:
                for r,stage in iter_stages(source,form):
                    if r == 0:
                        continue
                    nvar = len(set().union(*stage))
                    category = final.get((form,index,r),'cutoff')
                    a = categories.setdefault(category,Counter())
                    a['funded_stages'] += 1
                    start_sets = starts.setdefault(category,{})
                    start_sets.setdefault('funded',set()).add(index)
                    sz = 'within_22' if nvar<=22 else 'above_22'
                    a['funded_'+sz]+=1
                    if nvar>args.max_size:
                        a['not_run']+=1
                        continue
                    v = read(stage,len(source))
                    a['checked']+=1
                    a['checked_'+sz]+=1
                    a['structurally_eligible']+=v['eligible']
                    if v['eligible']:
                        start_sets.setdefault('structurally_eligible',set()).add(index)
                    a['checked_also_first_pass_read'] += first.get((form,index,r))=='read'
                    a['zero_excluding_rosters']+=v['zero_excluding']
                    a['strict_bound_triples']+=len(v['hits'])
                    a['stages_with_a_hit']+=bool(v['hits'])
                    a['stages_with_every_law_needed']+=any(h['every_law_needed'] for h in v['hits'])
                    a['stages_with_a_birth_needed']+=any(h['a_birth_needed'] for h in v['hits'])
                    if v['zero_excluding']:
                        examples.append({'census_entry':index,'grown_round':r,'result':v})
                    totals['largest_cover_search']=max(totals['largest_cover_search'],v['visits'])
            forms[form]={'by_author_final_disposition':categories,
                         'distinct_starts_per_disposition':{k:{v:len(s) for v,s in sets.items()} for k,sets in starts.items()},
                         'positive_cases':examples}
        out={'starts_per_form':len(sample),'maximum_distinctions_processed':args.max_size,
             'forms':forms,'distinct_ordered_names_law_sets_cached':len(cache),'diagnostics':totals}
    out['seconds']=round(perf_counter()-t0,4)
    out['peak_resident_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    content=json.dumps(out,indent=2,sort_keys=True)+'\n'
    if args.output:
        args.output.write_text(content)
    else:
        print(content,end='')


if __name__=='__main__':
    main()
