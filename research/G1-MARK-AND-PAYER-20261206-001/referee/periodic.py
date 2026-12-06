"""Replay the actual seed, both moving ends, and the eventual periodic side payers."""

from collections import Counter, defaultdict
from gzip import open as gzopen
from hashlib import sha256
from itertools import product
import json

from inherited import EARLIER, Language, Patch, decoded, fresh_exception, reading, side, tape, tri
from band import seed_strip


def tip_count(rows, payer):
    incident = Counter(v for row in rows for v in row)
    adjacent = defaultdict(set)
    for row in rows:
        for v in row:
            adjacent[v].update(w for w in row if w != v)
    seen = set(payer)
    frontier = seen.copy()
    for _ in range(9):
        new = set().union(*(adjacent[v] for v in frontier)) - seen
        seen.update(new)
        frontier = new
    return sum(incident[v] == 1 for v in seen)


def donor_comparison():
    path = EARLIER / 'language/active_language.json.gz'
    with gzopen(path,'rt') as file:
        dictionary = json.load(file)['allowed_third_images']
    assert len(dictionary) == 461
    results = []
    for code, action in sorted(dictionary.items()):
        _, rows = decoded(code)
        root = (0, 1)
        counts = sorted(sum(v in row for row in rows) for v in root)
        results.append([sha256(bytes.fromhex(code)).hexdigest(), counts,
                        tip_count(rows, root), action == [-1]])
    hist = Counter(row[2] for row in results)
    return {'sha256':sha256(path.read_bytes()).hexdigest(), 'tip_histogram':sorted(hist.items()),
            'all_donors':results, 'max_visible_tips':max(hist)}


def receipt(stage, action):
    payer = action['payer']
    new = action['kind'] == 'fresh'
    third = len(stage.labels) if new else stage.labels[action['third_position']]
    return {'payer':sorted(stage.labels[v] for v in payer), 'third':third,
            'kind':action['kind'], 'at':[list(v) for v in (*payer,action['third_position'])],
            'old_view_sha256':sha256(stage.key(payer)).hexdigest(),
            'old_endpoint_counts':sorted(stage.counts[v] for v in payer)}


def source_to_312(language):
    coordinates = {}
    rows, pay = tape((0,1,2),312,coordinates)
    start = rows[0]
    stage = Patch([tri(coordinates[v] for v in start)], {coordinates[v]:v for v in start})
    path = []
    for i in range(1,312):
        named, third = pay[i]
        payer = side(*(coordinates[v] for v in named))
        actual = stage.offer(payer,language)
        assert actual and not actual['collision'] and not fresh_exception(stage,payer)
        assert actual['row'] == tri(coordinates[v] for v in rows[i])
        assert (third is None) == (actual['kind'] == 'fresh')
        if third is not None:
            assert coordinates[third] == actual['third_position']
        path.append(receipt(stage,actual))
        stage = stage.add(actual)
        reading(stage)
    assert stage.rows == Patch.reference(312).rows
    return stage, path


def grow_ends(stage, template, language, lo, hi, bottom, top, east):
    if east:
        def transform(v):
            return hi+v[0]-7, v[1]
    else:
        def transform(v):
            return lo+7-v[0], bottom+top-v[1]
    end = hi if east else lo
    trace = []
    for expected, base_names, base_rows in template:
        payer = side(*(transform(v) for v in expected['payer']))
        old = stage.offer(payer, language)
        assert old and not old['collision'] and not fresh_exception(stage,payer)
        assert old['kind'] == expected['kind'] and old['donor_class'] == expected['donor_class']
        assert old['row'] == tri(transform(v) for v in expected['row'])
        assert all((v[0]>=end if east else v[0]<=end) for v in payer)
        names,rows = stage.view(payer)
        assert names == {transform(v) for v in base_names}
        assert set(rows) == {tri(transform(v) for v in t) for t in base_rows}
        trace.append(receipt(stage, old))
        stage = stage.add(old)
        reading(stage)
    return stage, trace


def add_safe_tips(stage, language, selected, phases, lo,hi,bottom,top):
    trace = []
    for y,parity in zip((bottom,top), phases):
        for x in range(lo+12,hi-12):
            if x%2 != parity or (x,y) in selected:
                continue
            payer = side((x,y),(x+1,y))
            actual = fresh_exception(stage,payer)
            assert actual and not actual['collision'] and not stage.offer(payer,language)
            assert actual['third_position'] == ((x,bottom-1) if y==bottom else (x+1,top+1))
            assert min(v[0]-lo for v in actual['row'])>=12
            assert min(hi-v[0] for v in actual['row'])>=12
            trace.append(receipt(stage, actual))
            selected.add((x,y))
            stage = stage.add(actual)
            reading(stage)
    return stage, trace


def final_side_types(stage, phases, selected, language, lo,hi,bottom,top,cap):
    cases = []
    for y,parity in zip((bottom,top),phases):
        foot = ((parity,y),(parity+1,y))
        bud = (parity,bottom-1) if y == bottom else (parity+1,top+1)
        pairs = (('left_tip',side(foot[0],bud)), ('right_tip',side(foot[1],bud)),
                 ('unselected_pair',side(foot[1],(parity+2,y))))
        assert all(pair in stage.boundary for _,pair in pairs)
        for kind, pair in pairs:
            names,rows = stage.view(pair)
            left = min(v[0] for v in pair)-10
            right = max(v[0] for v in pair)+10
            assert lo<left and right<hi
            for boundary, offset in zip((bottom,top),phases):
                assert all((x,boundary) in selected for x in range(left-1,right+1) if x%2 == offset)
            counts = sorted(stage.counts[v] for v in pair)
            assert counts == ([4,4] if kind=='unselected_pair' else [1,4])
            tips = tip_count(rows,pair)
            assert tips>=9 and tips>cap
            assert all(min(x for x,y in pair)-10<=v[0]<=max(x for x,y in pair)+10 for v in names)
            assert stage.key(pair) not in language.keys and fresh_exception(stage,pair) is None
            cases.append({'boundary_y':y, 'type':kind, 'actual_payer':pair, 'counts':counts,
                          'visible_names':len(names),'visible_rows':len(rows),'full_one_knot_names_within_nine':tips,
                          'canonical_view_sha256':sha256(stage.key(pair)).hexdigest(),
                          'matching_old_donors':0, 'new_permission':False})
    return cases


def run_phase(origin, template, language, phases, cap):
    stage = origin
    lo = min(v[0] for v in stage.counts); hi = max(v[0] for v in stage.counts)
    bottom = min(v[1] for v in stage.counts); top = max(v[1] for v in stage.counts)
    assert (hi-lo,top-bottom,bottom,top)==(13,12,-5,7)
    selected = set()
    periods = []
    for i in range(40):
        east = i%2==0
        stage, writes = grow_ends(stage,template,language,lo,hi,bottom,top,east)
        if east:
            hi += 1
        else:
            lo -= 1
        stage, tips = add_safe_tips(stage,language,selected,phases,lo,hi,bottom,top)
        periods.append({'end':'E' if east else 'W', 'limits':[lo,hi], 'old_payments':writes,
                        'added_payments':tips})
    assert hi-lo==53
    for y,parity in zip((bottom,top),phases):
        assert all((x,y) in selected for x in range(-10,13) if x%2==parity)
    finite_types = final_side_types(stage,phases,selected,language,lo,hi,bottom,top,cap)
    return {'phases_bottom_top':phases,'end_extensions':len(periods),'ground_width':hi-lo,
            'written':len(stage.rows),'paid_new_tips':len(selected),
            'full_stage_final_names_knots_singles_sixes':reading(stage),
            'periodic_payers':finite_types,'finite_schedule':periods}


def main():
    language = Language(full=True)
    donors = donor_comparison()
    stage, proved = source_to_312(language)
    _,_,template = seed_strip(language)
    print(json.dumps({'complete_donor_check':donors,'paid_ABC_to_312':proved,
                      'source_seed':['A','B','C'], 'starting_names':len(stage.counts),
                      'four_runs':[run_phase(stage,template,language,parity,donors['max_visible_tips'])
                                   for parity in product(range(2),repeat=2)]},separators=(',',':')))


if __name__ == '__main__':
    main()
