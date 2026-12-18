"""DRAWN-COMBINE-20261218-001, added after the freeze (analysis of frozen outputs only): the exact
chance, under the frozen weighting, that the first two free draws make a configuration whose joint
effect is of the strong form (a joint removal), and of each family at S.  It reuses search.chance
with the class flags replaced; nothing frozen is changed.  Writes out/chance_strong_<prep>.json."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import search  # noqa: E402

prep = sys.argv[1]
res = search.load('search_%s.json' % prep)
for r in res['rows']:
    # flag a class 'six' exactly when its joint effect has a joint removal (the strong form)
    r['joint'] = [['six']] if r.get('group_joint_removal') else []
tmp = HERE / 'out' / ('_strong_%s' % prep)
tmp.mkdir(exist_ok=True)
(tmp / ('search_%s.json' % prep)).write_text(json.dumps(res))
(tmp / ('setup_%s.json' % prep)).write_text((HERE / 'out' / ('setup_%s.json' % prep)).read_text())
search.OUT = tmp
search.chance(prep)
out = json.loads((tmp / ('chance_%s.json' % prep)).read_text())
(HERE / 'out' / ('chance_strong_%s.json' % prep)).write_text(json.dumps(dict(
    prep=prep, strong_form=out['first_two_draws_six'], decimal=out['decimal']['six'],
    second_legal=out['first_two_draws_second_legal']), indent=1))
for f in tmp.iterdir():
    f.unlink()
tmp.rmdir()
