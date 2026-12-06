"""Read the three sealed append-only parents and count their raw offer support."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
ARTIFACTS = ROOT / 'artifacts' / FAMILY.parent.name / FAMILY.name
ORIGINALS = frozenset(range(27))
OLD_COMPOSITION = 'artifacts/COMPOSE-GROWN-JOINS-20261206-001B/COMPOSE-GROWN-JOINS-20261206-001B-E001_composed_join/composition.json.gz'
OLD_SEAL = '6732909da1837dab6d33d657c41870971323b0e8'
OLD_SHA = 'd4949b7e67f70990e9111c38f14ffe7ba056de7e31a48b9b5f30bc20a98be8cc'
LOWER = 'artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json'
LOWER_SEAL = 'da460c2d9ee8286ef9a3f38826939674cb9eb4f8'
LOWER_SHA = '95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sealed(commit, path, digest):
    blob = check_output(['git', 'show', f'{commit}:{path}'], cwd=ROOT)
    require(sha256(blob).hexdigest() == digest, 'Archived parent is from a different seal')
    return blob


def held(stage):
    return {pair for law in stage for pair in combinations(law, 2)}


@dataclass(frozen=True, order=True)
class Offer:
    payer: tuple
    third: int
    fresh: bool = False

    @property
    def knot(self):
        return tuple(sorted((*self.payer, self.third)))

    def event(self, birth):
        return {'birth': birth, 'role': 'append', 'held_pair': self.payer, 'third': self.third, 'knot': self.knot, 'fresh': self.fresh}


@dataclass(frozen=True)
class Cut:
    name: str
    knot: tuple
    lower: int | None = None
    birth: int | None = None


@dataclass(frozen=True)
class Parent:
    label: str
    base: tuple
    events: tuple
    axes: tuple
    lost: tuple
    cuts: tuple
    source_axes: tuple
    source_lost: tuple

    @property
    def written(self):
        return self.base + tuple(event['knot'] for event in self.events)

    @property
    def names(self):
        return tuple(sorted({v for law in self.written for v in law}))

    @property
    def grown(self):
        return tuple(v for v in self.names if v not in ORIGINALS)

    def starting_stage(self, cut=None):
        if cut is None:
            return self.written
        if cut.lower is not None:
            return self.base[:cut.lower] + self.base[cut.lower+1:] + self.written[len(self.base):]
        index = len(self.base) + cut.birth - 1
        return self.written[:index] + self.written[index+1:]

    @property
    def common_payers(self):
        return tuple(sorted(set.intersection(held(self.written), *(held(self.starting_stage(cut)) for cut in self.cuts))))

    def panel_contexts(self):
        return tuple(sorted(self.axes[:i] + self.axes[i+1:] for i in range(len(self.axes))))

    def panels(self):
        return tuple(ctx + (g,) for ctx in self.panel_contexts() for g in self.grown)


def load_parents():
    previous = json.loads(gzip.decompress(sealed(OLD_SEAL, OLD_COMPOSITION, OLD_SHA)))
    lower = tuple(map(tuple, json.loads(sealed(LOWER_SEAL, LOWER, LOWER_SHA))['base']))
    tags = (('six_at_nine', 'overlap_six'), ('seven_at_nine', 'overlap_seven'), ('seven_at_ten', 'prepaid_next_size'))
    parents = []
    for label, tag in tags:
        witness = previous[tag]['witness']
        events = tuple(e | {'held_pair': tuple(e['held_pair']), 'knot': tuple(e['knot'])} for e in witness['events'])
        require(witness['proper_composition'] and witness['conditional_chronology_only'], 'A prior history cleared a different gate')
        require(len(events) == witness['length'] and events[-1]['role'] == 'top', 'A prior history is truncated')
        cuts = tuple(Cut(f'lower_{i}', lower[i], lower=i) for i in witness['lower_cuts'])
        cuts += tuple(Cut(f'source_{i}', events[i-1]['knot'], birth=i) for i in witness['metadata']['source_closes'])
        cuts += (Cut('older_top', events[-1]['knot'], birth=len(events)),)
        source_data = tuple(witness['source_pair'][side] for side in ('left', 'right'))
        source_axes = tuple(tuple(part['public']) + tuple(f['measured'] for f in part['feeds']) + (out,)
                            for part, out in zip(source_data, witness['metadata']['outputs'], strict=True))
        source_lost = tuple(part['setting'] + '110' for part in source_data)
        parent = Parent(label, lower, events, tuple(witness['table']['axes']), tuple(witness['table']['lost']), cuts, source_axes, source_lost)
        require(parent.names == tuple(range(33)) and set(parent.axes) <= ORIGINALS and len(cuts) == 7, 'Unexpected parent names or cuts')
        require(all({v for law in parent.starting_stage(cut) for v in law} == set(parent.names) for cut in cuts), 'An archival cut retires a name')
        parents.append(parent)
    return tuple(parents)


def old_support(names, written, payers):
    """Map each unwritten knot to every held spelling, before any physical test."""
    prior = set(written)
    found = defaultdict(list)
    for pair in payers:
        for third in names:
            if third in pair:
                continue
            offer = Offer(pair, third)
            if offer.knot not in prior:
                found[offer.knot].append(offer)
    return {k: tuple(spells) for k, spells in sorted(found.items())}


def menu_bound(parent):
    """Exact pair-availability denominators, with no before/after queries."""
    names, written, common = parent.names, parent.written, parent.common_payers
    one = old_support(names, written, common)
    actual = old_support(names, written, sorted(held(written)))
    n, h = len(names), len(common)
    old = sum(map(len, one.values()))
    occupied = Counter(pair for law in written for pair in combinations(law, 2))
    two_old = sum(len(spells) * (old + sum(n-2-occupied[p] for p in combinations(t, 2) if p not in common)-3)
                  for t, spells in one.items())
    later_using_fresh_name = h-1+2*(n-2)
    return {'parent': parent.label, 'axes': parent.axes, 'source_lost': parent.lost, 'real_names': n,
            'written': len(written), 'all_initial_held_pairs': len(held(written)), 'common_initial_held_pairs': h,
            'intact_only_old_knots': len(actual), 'intact_only_old_spellings': sum(map(len, actual.values())),
            'one_old_knots': len(one), 'one_old_spellings': old, 'one_fresh_spellings': h,
            'two_old_spellings': two_old, 'fresh_then_old_spellings': h*(old+later_using_fresh_name),
            'fresh_then_old_including_the_new_name_spellings': h*later_using_fresh_name,
            'fresh_prep_payers_with_a_grown_participant': sum(p[-1] >= 27 for p in common),
            'disjoint_ordered_common_payer_choices': 2*sum(not set(p).intersection(q) for p, q in combinations(common, 2)),
            'one_original_replaced_by_an_existing_grown_panels': len(parent.panels()),
            'canonical_complement_words_in_those_panels': len(parent.panels())*(1 << (len(parent.axes)-1))}


if __name__ == '__main__':
    print(json.dumps([menu_bound(parent) for parent in load_parents()], indent=2))
