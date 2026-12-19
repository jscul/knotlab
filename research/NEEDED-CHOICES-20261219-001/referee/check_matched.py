"""Independent exact replay of this eight-name family. Only the Python standard library."""

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, product
import argparse
import json
import math
import time


def issue(label, n=6):
    return tuple((label, i) for i in range(n))


class OldWord:
    """Reachable fillings of one specific old word, as a function of the living letters."""

    def __init__(self, names):
        self.columns = {name: 1 << i for i, name in enumerate(names)}
        self.offsets = {0}
        self.ones = (1 << len(names)) - 1

    def spend(self, first, second, new):
        # Choose the first payer t and write the second as t + 1 + parity(new).
        a = self.columns.pop(first, 0)
        b = self.columns.pop(second, 0)
        self.offsets = {h ^ v for h in self.offsets for v in (a, b)}
        if b:
            self.columns.update(dict.fromkeys(new, b))

    def contributions(self, groups):
        rows = []
        for names, alphabet in groups:
            effects = []
            for category in alphabet:
                word = category.sample
                value = 0
                for i, name in enumerate(names):
                    if word & (1 << i):
                        value ^= self.columns.get(name, 0)
                effects.append(value)
            rows.append(effects)
        return rows


class Family:
    def __init__(self, opening="G", n=6):
        names = issue(opening, n)
        self.groups = {opening: names}
        self.guards = {opening: OldWord(names)}
        self.opening = opening
        self.root_sizes = {opening: n}
        self.draws = 0

    def pay(self, first, second, output):
        assert first != second and output not in self.groups
        new = issue(output)
        for label, index in (first, second):
            assert (label, index) in self.groups[label]
            self.groups[label] = tuple(n for n in self.groups[label] if n != (label, index))
        for guard in self.guards.values():
            guard.spend(first, second, new)
        self.groups[output] = new
        self.root_sizes[output] = 6
        self.guards[output] = OldWord(new)
        self.draws += 1


def payment(a, i, b, j, output):
    return ((a, i), (b, j), output)


def schedule(across, replace=True, echo=None, reading=0):
    draws = [payment("G", 0, "G", 1, "A"), payment("G", 2, "G", 3, "B")]
    if across:
        draws += [payment("A", 0, "B", 0, "X"), payment("A", 1, "B", 1, "Y")]
    else:
        draws += [payment("A", 0, "A", 1, "X"), payment("B", 0, "B", 1, "Y")]
    draws.append(payment("G", 4, "G", 5, "D"))
    for label in ("A", "B"):
        for i in range(2):
            draws.append(payment(label, 2+i*2, label, 3+i*2, f"{label}{i}"))
    if replace:
        for label in ("X", "Y"):
            for i in range(3):
                draws.append(payment(label, 2*i, label, 2*i+1, f"{label}{i}"))
    if echo == "across":
        draws += [payment("X0", 0, "Y0", 0, "Z"), payment("X0", 1, "Y0", 1, "T")]
    if echo == "within":
        draws += [payment("X0", 0, "X0", 1, "Z"), payment("Y0", 0, "Y0", 1, "T")]
    probe = [payment("D", 0, "D", 1, "L"), payment("D", 2, "D", 3, "M"),
             payment("D", 4, "L", 0, "U"), payment("D", 5, "M", 0, "V")]
    return draws + probe[:reading]


@dataclass(frozen=True)
class Category:
    sample: int
    words: tuple


def word_type(n, w):
    if w == 0:
        return "zero"
    if w == (1 << n) - 1:
        return "one"
    return w.bit_count() % 2


@cache
def categories(n, intact):
    classes = defaultdict(list)
    for word in range(1 << n):
        kind = word_type(n, word)
        if not intact or kind in (0, 1):
            classes[kind].append(word)
    return tuple(Category(words[0], tuple(words)) for words in classes.values())


def repeated_interval(width, block, index, total):
    # An exact bit mask for the rows with one chosen category on a living group.
    base = (1 << width) - 1
    repeats = ((1 << total) - 1) // ((1 << block) - 1)
    return (base * repeats) << (width * index)


class Section:
    """All local words, grouped by live siblings' parity and constant/mixed status."""

    def __init__(self, family):
        self.draws = family.draws
        self.labels = tuple(sorted(k for k, v in family.groups.items() if v))
        self.names = tuple(family.groups[k] for k in self.labels)
        self.sizes = tuple(map(len, self.names))
        self.alphabets = tuple(categories(n, n == family.root_sizes[k])
                               for n, k in zip(self.sizes, self.labels))
        self.dimensions = tuple(map(len, self.alphabets))
        self.nrows = math.prod(self.dimensions)
        assert self.nrows < 300_000, (self.labels, self.dimensions)
        self.every = (1 << self.nrows) - 1
        self.mask = []
        self.strides = []
        stride = 1
        for dimension in self.dimensions:
            self.strides.append(stride)
            self.mask.append(tuple(repeated_interval(stride, stride * dimension, c, self.nrows)
                                   for c in range(dimension)))
            stride *= dimension
        groups = list(zip(self.names, self.alphabets))
        self.good = self.every
        for label, guard in family.guards.items():
            intact = label in self.labels and len(family.groups[label]) == family.root_sizes[label]
            if not intact:
                effects = guard.contributions(groups)
                # For every other issue, surviving siblings have the same column.
                # In this issue's own old word, a mixed remainder already precludes
                # both constants. Constant remainders describe a single literal word.
                for g, names in zip(self.labels, self.names):
                    if g != label:
                        assert len({guard.columns.get(name, 0) for name in names}) == 1
                possible_bad = guard.offsets | {h ^ guard.ones for h in guard.offsets}
                bad = self.syndromes(effects, possible_bad)
                self.good &= self.every ^ bad
        # The parity of a group's original six changes once per birth within it.
        odd_columns = tuple([word.sample.bit_count() % 2 for word in alphabet]
                            for alphabet in self.alphabets)
        odd = self.syndromes(odd_columns, {1 ^ (family.draws % 2)})
        self.by_source = (self.good & ~odd, self.good & odd)
        self.flip_table = {}

    def syndromes(self, effects, forbidden):
        # Enumerate the at most eight bits of the one original issue at a time.
        nbits = max([max(forbidden, default=0).bit_length()]
                    + [v.bit_length() for row in effects for v in row])
        positions = []
        for bit in range(nbits):
            ones = 0
            for masks, row in zip(self.mask, effects):
                for index, v in enumerate(row):
                    if v & (1 << bit):
                        ones ^= masks[index]
            positions.append(ones)
        bad = 0
        for v in forbidden:
            matches = self.every
            for bit, ones in enumerate(positions):
                matches &= ones if v & (1 << bit) else self.every ^ ones
            bad |= matches
        return bad

    def supported(self, label, parity):
        i = self.labels.index(label)
        options = [self.mask[i][j] for j, cls in enumerate(self.alphabets[i])
                   if cls.sample.bit_count() % 2 == parity]
        return sum(options)

    def weight(self, rows):
        total = 0
        while rows:
            single = rows & -rows
            index = single.bit_length() - 1
            rows ^= single
            weight = 1
            for alphabet in self.alphabets:
                index, c = divmod(index, len(alphabet))
                weight *= len(alphabet[c].words)
            total += weight
        return total

    def flip(self, group, count, rows):
        # The flip always uses these one or two specified living names.
        key = (group, count)
        if key not in self.flip_table:
            alphabet = self.alphabets[group]
            where = {word: c for c, cat in enumerate(alphabet) for word in cat.words}
            flipmask = (1 << count) - 1
            self.flip_table[key] = {(c, where[w ^ flipmask])
                                    for c, cat in enumerate(alphabet) for w in cat.words
                                    if w ^ flipmask in where}
        result = 0
        stride = self.strides[group]
        for src, dst in self.flip_table[key]:
            start = rows & self.mask[group][src]
            offset = stride * (dst - src)
            result |= start << offset if offset >= 0 else start >> -offset
        return result

    @cache
    def two(self, a, b):
        if a == b and self.sizes[a] == 1:
            return set()
        return {s for s, rows in enumerate(self.by_source)
                if rows & (self.flip(a, 2, rows) if a == b
                           else self.flip(a, 1, self.flip(b, 1, rows)))}

    @cache
    def one(self, a):
        return any(self.by_source[s] & self.flip(a, 1, self.by_source[1 - s])
                   for s in (0, 1))


@cache
def build(across, replace=True, echo=None, reading=0, limit=None):
    f = Family()
    for p in schedule(across, replace, echo, reading)[:limit]:
        f.pay(*p)
    return Section(f)


def sums(sign_sets):
    result = {0}
    for options in sign_sets:
        result = {a ^ b for a in result for b in options}
    return result


def menu(parts, extras=0):
    # The supply leaves extras separate even sixes (after their own replacement).
    possible = [{p for p, rows in enumerate(part.by_source) if rows} for part in parts]
    others = [sums(possible[:i] + possible[i+1:]) for i in range(len(parts))]
    degree = {(i,g): 0 for i, part in enumerate(parts) for g in range(len(part.labels))}
    for (i,a),(j,b) in combinations_with_replacement(degree, 2):
        if i == j:
            ok = any((1 ^ s) in others[i] for s in parts[i].two(a, b))
        else:
            ok = parts[i].one(a) and parts[j].one(b)
        if ok:
            degree[i,a] += parts[j].sizes[b] - int(i == j and a == b)
            if (i,a) != (j,b):
                degree[j,b] += parts[i].sizes[a]
    eligible = 6 * extras + sum(parts[i].sizes[g] for (i,g),d in degree.items() if d)
    return degree, eligible


def cost(parts, extras, module, left, right):
    a, b = (parts[module].labels.index(x) for x in (left, right))
    other = sums([{p for p,r in enumerate(s.by_source) if r}
                  for i,s in enumerate(parts) if i != module])
    if not any(1 ^ s in other for s in parts[module].two(a,b)):
        return Fraction(0)
    degree, eligible = menu(parts, extras)
    return (Fraction(1, degree[module,a]) + Fraction(1, degree[module,b])) / eligible


def signal(section):
    totals = {}
    for p, rows in enumerate(section.by_source):
        for d in (0,1):
            kept = rows & section.supported("D", d)
            totals[f"{p}{d}"] = section.weight(kept)
    return totals


def section_from(draws, initial="G", size=6):
    f = Family(initial,size)
    for step in draws:
        f.pay(*step)
    return Section(f)


def source_at_even_seed():
    # A direct allowed-word existential join, as an independent polarity control.
    def allowed(word):
        return word.bit_count() % 2 == 1 or word in (0,255)
    missing = set()
    for first, second in product(range(64),repeat=2):
        can_complete = any(allowed(4*first+p) and allowed(4*second+p) for p in range(4))
        if not can_complete:
            missing.add((first,second))
    expected = {(a,b) for a,b in product(range(1,63),repeat=2)
                if (a.bit_count()+b.bit_count()) % 2}
    assert missing == expected
    draws = [payment("seed",0,"seed",1,"H")]
    draws += [payment("seed",2+i,"H",i,f"new{i}") for i in range(4)]
    s = section_from(draws,"seed",8)
    goal = s.every
    for pair in ("seed","H"):
        goal &= s.supported(pair,1)
    odd = 0
    for i in range(4):
        odd ^= s.supported(f"new{i}",1)
    assert (goal & odd) == s.by_source[0]
    return {"first_birth_missing":len(missing), "supply_profiles":s.by_source[0].bit_count()}


def alternate_controls():
    other = {}
    # An omitted quartet leaves four original A/B names in the state.
    plan = schedule(True)
    omit = section_from(plan[:2] + plan[4:9])
    assert all(omit.by_source[p] & omit.supported("D",1) for p in (0,1))
    other["omitting_the_quartet_supports_odd"] = [True,True]
    for label, across in (("across",True),("within",False)):
        plan = schedule(across)
        original = build(across)
        changed = plan[:2] + [plan[3],plan[2]] + plan[4:]
        reversed_ = section_from(changed)
        assert reversed_.labels == original.labels and reversed_.by_source == original.by_source
        if across:
            changed = plan[:2] + [payment("A",0,"B",1,"X"),payment("A",1,"B",0,"Y")] + plan[4:]
            exchanged = section_from(changed)
            assert exchanged.labels == original.labels and exchanged.by_source == original.by_source
        other[f"reverse_{label}"] = True
    other["exchange_across_partners"] = True
    first_across = [section_from(schedule(z,echo="across")[:-1]) for z in (False,True)]
    assert first_across[0].labels == first_across[1].labels
    assert first_across[0].by_source == first_across[1].by_source
    other["one_erasing_draw_suffices"] = True
    return other


def companion_tests(replace):
    s = build(True,replace=replace)
    companions = [g for g in s.labels if g!="D"]
    subsets = []
    for r in range(len(companions)+1):
        for subset in combinations(companions,r):
            kept = s.every
            for g in subset:
                kept &= s.supported(g,1)
            if not (s.by_source[0] & kept) and (s.by_source[1] & kept):
                subsets.append(subset)
    pairs = {(s.labels[a],s.labels[b]) for a,b in combinations_with_replacement(range(len(s.labels)),2)
             if s.two(a,b) != {0,1}}
    expected = {tuple(sorted(("D",x))) for x in companions}
    assert pairs==expected
    assert all(s.two(s.labels.index(a),s.labels.index(b)) == {1} for a,b in pairs)
    assert len(subsets) == (36 if replace else 4)
    assert {len(subset) for subset in subsets} == {6 if replace else 4}
    return {"exact_subset_count":len(subsets),"size":len(subsets[0]),"example":subsets[0],
            "single_D_companion_pair_types":len(pairs)}


def two_unit_named_route(first_across):
    flags = (first_across,True)
    positions = [0,0]
    schedule_end = len(schedule(True,reading=4))
    # The first name and its partner in the original eight are specified.
    costs = [Fraction(1,28)]
    for lo,hi in ((0,2),(2,4),(4,15),(15,schedule_end)):
        for module in range(2):
            plan = schedule(flags[module],reading=4)
            for j in range(lo,hi):
                assert positions[module] == j
                before = [build(z,reading=4,limit=n) for z,n in zip(flags,positions)]
                (a,_),(b,_),_ = plan[j]
                price = cost(before,0,module,a,b)
                costs.append(price)
                if not price:
                    assert first_across and module==1 and j==schedule_end-1
                    return {"draws_before_refusal":len(costs)-1,"prefix":str(math.prod(costs[:-1])),
                            "final":"0"}
                positions[module] += 1
    return {"draws":len(costs),"complete":str(math.prod(costs)),"final":str(costs[-1])}


def compare_sign_formulas(across, replace):
    part = build(across, replace)
    expected = [0,0]
    indices = {k:i for i,k in enumerate(part.labels)}
    for row in range(part.nrows):
        def sign(name):
            i = indices[name]
            cat = (row // part.strides[i]) % len(part.alphabets[i])
            return part.alphabets[i][cat].sample.bit_count() % 2
        x, y = (sign(z) for z in ("X","Y")) if not replace else (
            1 ^ sign("X0") ^ sign("X1") ^ sign("X2"),
            1 ^ sign("Y0") ^ sign("Y1") ^ sign("Y2"))
        if replace and any(all(sign(z+str(i)) for i in range(3)) for z in "XY"):
            continue
        e, f, u, v, d = (sign(z) for z in ("A0","A1","B0","B1","D"))
        a, b = 1 ^ x ^ e ^ f, 1 ^ y ^ u ^ v
        p = 1 ^ a ^ b ^ d
        if across:
            keep = not ((e and f) or (u and v) or (d and not p))
        else:
            keep = not ((x and e and f) or (y and u and v) or (d and a and b))
        if keep:
            expected[p] |= 1 << row
    assert expected == list(part.by_source)
    return signal(part)


def run(pilot):
    result = {"sections": {}, "menus": {}, "reuse": {}, "erasure": {}, "bypasses": {}}
    result["seed"] = source_at_even_seed()
    for across in (True, False):
        for replace in ((False,) if pilot else (False,True)):
            result["sections"][f"across={across},replace={replace}"] = compare_sign_formulas(across, replace)
    if pilot:
        return result
    result["controls"] = alternate_controls()
    result["companion_readers"] = {str(replace):companion_tests(replace) for replace in (False,True)}
    result["named_routes_at_two"] = {name:two_unit_named_route(z) for name,z in (("within",False),("across",True))}
    result["subset_questions"] = {}
    for echo in ("within","across"):
        a, b = [build(z, echo=echo) for z in (False,True)]
        assert a.labels == b.labels and a.names == b.names and a.alphabets == b.alphabets
        diffs = [(x ^ y).bit_count() for x,y in zip(a.by_source,b.by_source)]
        assert (diffs==[0,0]) == (echo=="across")
        result["erasure"][echo] = diffs

    for k in (2,4,6):
        nfamilies = 0
        counts = {}
        for switches in product((True,False),repeat=k-1):
            flags = switches + (True,)
            sections = [build(z) for z in flags]
            degrees, eligible = menu(sections,k-2)
            assert set(degrees.values()) == {66*k-1}
            assert eligible == 66*k + 6*(k-2)
            local_counts = [get_counts(z) for z in flags]
            count = ((math.prod(a+b for a,b in local_counts)
                     - math.prod(a-b for a,b in local_counts)) // 2) * 30**(k-2)
            counts.setdefault(flags.count(False),count)
            assert counts[flags.count(False)] == count

            # Full physical cohorts after the earlier four-payment readings and
            # the first three draws of the final one, including exterior names.
            sections = [build(z,reading=4) for z in flags[:-1]] + [build(True,reading=3)]
            price = cost(sections,k-2,k-1,"D","M")
            assert bool(price) == (False in switches)
            price_key = str(flags.count(False))
            result["menus"].setdefault(str(k),{}).setdefault(price_key,str(price))
            assert result["menus"][str(k)][price_key] == str(price)
            nfamilies += 1
        assert all(counts[i] < counts[i+1] for i in range(k-1))
        result["menus"][str(k)]["histories"] = nfamilies
        result["menus"][str(k)]["distinct_full_word_counts"] = len(set(counts.values()))
        answers = set()
        for switches in product((False,True),repeat=k-1):
            row = []
            for erased in product((False,True),repeat=k-1):
                options = []
                for z,e in zip(switches,erased):
                    local = build(z,echo="across" if e else "within")
                    options.append({b for b in (0,1) if local.by_source[b] & local.supported("D",1)})
                # Last unit is across and d=1 requires its opening sign 1.
                paid = 0 in sums(options)
                assert paid == any(not z and not e for z,e in zip(switches,erased))
                row.append(paid)
            answers.add(tuple(row))
        result["subset_questions"][str(k)] = len(answers)

    across = build(True)
    within = build(False)
    # The last (always across) group is the only one reread here. Its ten
    # companion sixes are tested with exactly the same reader.
    for label in across.labels:
        result["bypasses"][label] = [
            bool(across.by_source[p] & across.supported(label,1)) for p in (0,1)]
    assert result["bypasses"]["D"] == [False, True]
    assert all(value == [True,True] for label,value in result["bypasses"].items() if label != "D")
    # A matched switch on the intact last D, with its companions held exterior.
    for section, name in [(across,"across"),(within,"within")]:
        result["reuse"][name] = [
            sorted({d for d in (0,1) if section.by_source[p] & section.supported("D",d)})
            for p in (0,1)]
    return result


@cache
def get_counts(across):
    part = build(across)
    return tuple(part.weight(rows) for rows in part.by_source)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    args = parser.parse_args()
    start = time.perf_counter()
    output = run(args.pilot)
    output["seconds"] = round(time.perf_counter()-start,3)
    print(json.dumps(output,indent=2,sort_keys=True))
