"""Compare independent projection readings to the registered gate on each corpus row."""
from collections import Counter
from hashlib import sha256
import json
import sys
from time import monotonic

from record_audit import HERE, corpus, sat_read

ROOT = HERE.parents[2]
LIB = next((ROOT / "experiments/KNOTS-ALONE-20261111-001A").glob("*_knots_alone_census/knots_alone.py"))
assert sha256(LIB.read_bytes()).hexdigest() == "aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de"
sys.path.insert(0, str(LIB.parent))
from knots_alone import LAWS, read_law_sat


def run(pilot):
    started = monotonic()
    cases = list(corpus())
    if pilot:
        cases = cases[::40]
    data = Counter()
    cache = {}
    for stage, _ in cases:
        key = tuple(sorted(stage))
        if key not in cache:
            allowed,tied,forced,signed = sat_read(key)
            n = max(map(max,key)) + 1
            registered = read_law_sat(n,key,LAWS["NAE"])
            faithful = allowed and not (tied or forced or signed)
            assert faithful == registered.get("faithful",False), key
            assert forced + signed == registered["extra_bonds3"], key
            cache[key] = faithful
        data["faithful" if cache[key] else "unfaithful"] += 1
    out = {"cases":len(cases),"distinct stages":len(cache),"verdicts":data,
           "extra triple counts agree in all rows":True,"elapsed seconds":round(monotonic()-started,3)}
    print(json.dumps(out,indent=2))
    if not pilot:
        (HERE/"registered_comparison.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__ == "__main__":
    run("--pilot" in sys.argv)
