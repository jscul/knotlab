"""Compare my forward A2 per-write records with the authors' stored out/a2_*.json (exact)."""
import sys, json
for f in sys.argv[1:]:
    mine = json.load(open(f))
    tag = mine['tag']; part = 'a2' if mine['set'][0] == 100 else 'a2b'
    theirs = json.load(open(f'research/LEVEL-LOCAL-20261210-001/out/{part}_{tag}.json'))['result']
    to = [w for w in theirs['old_writes'] if 'fresh_removed' not in w]
    fr = [w for w in theirs['old_writes'] if 'fresh_removed' in w]
    mo = mine['old_writes']
    key = lambda w: (w['birth'], w['half'], w['holds_set_name'], w['oldest_name'], w['distance'], w['words_removed'])
    same = [key(a) == key(b) for a, b in zip(mo, to)]
    print(tag, part, 'old writes', len(mo), len(to), 'all equal' if len(mo) == len(to) and all(same) else f'DIFFER {sum(not x for x in same)}',
          'their fresh-removed', len(fr), 'words', mine['words_start'], theirs['words_start'], mine['words_mid_enum'], theirs['words_mid'],
          mine['words_end_enum'], theirs['words_end'])
