"""Small exhaustive and archived controls for both splitting definitions."""

from dataclasses import asdict
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter

from splitting import Lower, bits, mask


def flood(rows, allowed, seed):
    reached = set(seed)&allowed
    while True:
        extended = reached.copy()
        for knot in rows:
            remnant = set(knot)&allowed
            if remnant&reached:
                extended.update(remnant)
        if reached==extended:
            return reached
        reached = extended


def brute(rows, width, left, right):
    """Enumerate hidden deletions, retaining every original written knot."""
    all_names = set(range(width))
    fixed, = left&right
    hidden = all_names-(left|right)
    private_left,private_right = left-{fixed},right-{fixed}
    touch_left = {u for u in hidden for row in rows if u in row and set(row)&private_left}
    touch_right = {u for u in hidden for row in rows if u in row and set(row)&private_right}
    counts = {}
    for size in range(len(hidden)+1):
        for removed in combinations(sorted(hidden),size):
            residue = all_names-{fixed,*removed}
            direct = flood(rows,residue,private_left)&private_right
            through_hidden = flood(rows,residue&hidden,touch_left)&touch_right
            if not direct:
                counts.setdefault('protected',size)
            if not through_hidden:
                counts.setdefault('hidden',size)
        if len(counts)==2:
            break
    return counts['hidden'],counts.get('protected')


def all_five():
    width = 5
    possible = tuple(combinations(range(width),3))
    roles = []
    for enroll in product((0,1,2),repeat=width-1):
        left = {0,*[i for i,b in enumerate(enroll,1) if b==1]}
        right = {0,*[i for i,b in enumerate(enroll,1) if b==2]}
        if min(len(left),len(right))>=2:
            roles.append((left,right,mask(left),mask(right)))
    for stored in range(1<<len(possible)):
        rows = tuple(possible[i] for i in bits(stored))
        lower = Lower(rows,width)
        for left,right,l,r in roles:
            split = lower.split(l,r)
            if (split.hidden,split.protected)!=brute(rows,width,left,right):
                raise ValueError(('small carrier disagreement',rows,left,right,split))
    return (1<<len(possible))*len(roles)


def explicit_fixtures():
    cases = (
        ('a fully measured bridge before the ports',((0,1,2),),3,(0,1),(0,2),(0,None)),
        ('one original both measured sides reach in one knot',((1,2,3),(0,4,5)),6,(0,1),(0,2),(1,None)),
        ('two original knots force the same hidden name opposite ways',((1,2,5),(3,4,5),(0,6,7)),8,(0,1,2),(0,3,4),(1,1)),
        ('three separate routes without a shared boundary name',tuple((0,l,r) for l,r in ((1,3),(1,4),(1,5),(3,6),(4,7),(5,8),(2,6),(2,7),(2,8))),
          9,(0,1),(0,2),(3,3)),
    )
    result = []
    for label,rows,n,left,right,expected in cases:
        actual = Lower(rows,n).split(mask(left),mask(right))
        if (actual.hidden,actual.protected)!=expected or brute(rows,n,set(left),set(right))!=expected:
            raise ValueError((label,actual,expected))
        visible = sorted((set(left)|set(right))-{0})
        observed = {b:{tuple(state[u] for u in visible) for state in product((0,1),repeat=n)
                       if state[0]==b and all(len({state[u] for u in knot})==2 for knot in rows)} for b in (0,1)}
        all_words = set(product((0,1),repeat=len(visible)))
        missing = [sorted(all_words-observed[b]) for b in (0,1)]
        if label.startswith('two original knots') and missing!=[[(0,0,1,1),(1,1,0,0)]]*2:
            raise ValueError(('wrong signed forcing counterexample',label,missing))
        result.append({'control':label,'base':rows,'left':left,'right':right,'value':asdict(actual)|{'protected':actual.protected},
                       'visible_originals_apart_from_fixed':visible,
                       'fixed_value_joined_words':[len(observed[b]) for b in (0,1)],'fixed_value_missing_words':missing})
    return result


def canonical_copies(root,seal):
    prefix = 'ALTERNATE-THINNINGS-20261206-001B'
    sys.path.insert(0,str(root/'experiments'/prefix/(prefix+'-E001_collision_prediction')))
    from archive import Archive,B_E,OLD
    archive = Archive(root,seal)
    path=Path('artifacts')/(OLD+'B')/B_E/'screen-seek-paired-positive-fixture-first-signed-CC.json.gz'
    original = archive.read(path)
    path=Path('research')/(OLD+'Q')/'paid_check'/'bridge.json'
    bridge = archive.read(path)
    case, = original['passing_candidates']
    left,right = (mask(i for i,_ in side['original_pins']) for side in case['parents'])
    base,added = original['base'],bridge['bridge']
    if not bridge['passes'] or tuple(added)!=(11,21,47):
        raise ValueError('the paid old bridge source changed')
    separate = Lower(base,original['n']).split(left,right)
    connected = Lower((*base,added),original['n']).split(left,right)
    if (separate.hidden,separate.protected,connected.hidden,connected.protected)!=(0,0,1,1):
        raise ValueError(('unexpected cut on the supplied paid controls',separate,connected))
    return {'original_11':{'before':asdict(separate)|{'protected':separate.protected},'after':asdict(connected)|{'protected':connected.protected},
                           'bridge':added,'archived_projection_open_original_words_both_arms':bridge['retained_original_projection']['count']},
            'source_sha256':archive.reads}


def benchmark():
    kinds = (0,1,2,3,4,5)
    rows = tuple((i,27+(i+2*j)%27,54+(2*i+j)%27) for i in range(27) for j in kinds)
    full = Lower(rows,81)
    started = perf_counter()
    for j in range(3000):
        left = {0,*[(7*i+5*j)%81 for i in range(1,11)]}
        right = {0,*[(13*i+3*j)%81 for i in range(1,11)]}- (left-{0})
        full.split(mask(left),mask(right))
    return {'calls':3000,'seconds':perf_counter()-started,'knots':len(rows),'names':81}


if __name__=='__main__':
    started = perf_counter()
    fixtures = explicit_fixtures()
    hold = all_five()
    controls = canonical_copies(Path.cwd(),'5db4faddcb')
    print(json.dumps({'tiny_fixtures':fixtures,'exhaustive_five_name_count':hold,'exhaustive_and_controls_seconds':perf_counter()-started,
                      'bench':benchmark(),**controls},sort_keys=True))
