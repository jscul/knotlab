"""Compare the black-box 300-birth prefixes with the stored tapes' first births (own code, data only)."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
H = os.path.dirname(os.path.abspath(__file__))
pairs = [('prefix_uniform_bare_s2.json', 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/run_47_s2_b3000.json'),
         ('prefix_uniform_after_ten_s1.json', 'research/RUNNING-CLOSINGS-20261207-001/tapes/after10_s1.json'),
         ('prefix_either_bare_s1.json', 'research/NEIGHBOUR-THIRD-20261208-001/tapes/either_bare_s1.json'),
         ('prefix_either_after_ten_s7.json', 'research/NEIGHBOUR-THIRD-20261208-001/tapes/either_after_ten_s7.json')]
out = {}
for mine, stored in pairs:
    a = json.load(open(os.path.join(H, mine)))['accepted']
    b = json.load(open(os.path.join(ROOT, stored)))['accepted']
    k = len(a)
    first_diff = next((i for i in range(k) if a[i] != b[i]), None)
    out[mine] = {'stored': stored, 'prefix_len': k, 'identical_prefix': a == b[:k], 'first_difference': first_diff}
    # windows of the neighbour prefix vs stored windows (the first window, births 1..250)
    ma = json.load(open(os.path.join(H, mine))); sb = json.load(open(os.path.join(ROOT, stored)))
    if 'windows' in ma and 'windows' in sb and ma['windows']:
        out[mine]['first_window_identical'] = ma['windows'][0] == sb['windows'][0]
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(H, 'compare_prefixes.json'), 'w'), indent=1)
