"""Part 2's driver: write the order files from Part 1 and run plant.py on each (exterior, entrance pair, form).
Every exterior (walk law seeds 1, 3, 4, 6; law A seeds 0, 2, 6, 8; at 300 and 600 births) gets the 21- and 20-knot stages on
(0, 3); every attachable entrance pair of both forms is planted on walk seed 1 and law A seed 0 at 300 births. Run from the
repository root: .venv/bin/python -B research/PARITY-ATTACH-20261209-001/plants.py
"""
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
att = json.loads((HERE / 'out/attach.json').read_text())
jobs = []
for st in att:
    if st['name'] not in ('even12_21', 'even12_20'):
        continue
    for e in st['entrance_pairs']:
        if not e['attachable']:
            continue
        y, z = e['pair']
        f = HERE / f"out/plant/order_{st['name']}_{y}_{z}.json"
        f.write_text(json.dumps({'entrance': [y, z], 'order': e['order']}) + '\n')
        if [y, z] == [0, 3]:
            for law, seeds in (('walk', (1, 3, 4, 6)), ('A', (0, 2, 6, 8))):
                for s in seeds:
                    for b in (300, 600):
                        jobs.append((law, s, b, f, f"{st['name']}_{y}_{z}_{law}_s{s}_b{b}"))
        else:
            jobs.append(('walk', 1, 300, f, f"{st['name']}_{y}_{z}_walk_s1_b300"))
            jobs.append(('A', 0, 300, f, f"{st['name']}_{y}_{z}_A_s0_b300"))
for law, s, b, f, name in jobs:
    r = subprocess.run([sys.executable, '-B', str(HERE / 'plant.py'), law, str(s), str(b), str(f), str(HERE / f'out/plant/{name}.json')], capture_output=True, text=True)
    print(name, r.stdout.strip()[-200:], r.stderr.strip()[-300:], flush=True)
