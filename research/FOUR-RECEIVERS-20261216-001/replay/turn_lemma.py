"""The class lemma on the blocks this check uses: every block table is
recomputed at random representatives of every class tuple (two draws per
tuple, generator seed 20261216) and compared with the canonical ones.
Blocks: each issue after the copy (both third payments), each issue after
the copy and the four-payment test, an issue after two copies, and the
joined block after one payment between companions of U and P (with and
without U's test begun).
"""
import json
import random
import sys
import time
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_block as TB  # noqa: E402
import turn_common as C  # noqa: E402
import turn_transfer as TT  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def main():
    t0 = time.time()
    rng = random.Random(20261216)
    out = {}
    cases = {}
    s, info = TT.transfer_schedule()
    cases["copy (across), U"] = s.pays
    s2, info2 = TT.transfer_schedule({"U": "within", "P": "across", "Q": "across", "R": "across"})
    cases["copy (within), U"] = s2.pays
    s3, info3 = TT.transfer_schedule()
    s3.test(info3["U"]["D"])
    cases["copy and test, U"] = s3.pays
    s4, info4 = TT.transfer_schedule()
    s4.copy_issue(info4["U"]["D"])
    cases["two copies, U"] = s4.pays
    s5, info5 = TT.transfer_schedule()
    s5.pay(490, 514)
    cases["joined U-P"] = s5.pays
    s6, info6 = TT.transfer_schedule()
    s6.pay(490, 514)
    s6.test(info6["U"]["D"], stop_before_trial=True)
    cases["joined U-P, U test begun"] = s6.pays
    for name, pays in cases.items():
        comp = C.composite(pays)
        b = comp.blocks[0]
        u0, t0_, ok0, m0 = b.evaluate()
        bad = 0
        for r in range(2):
            u1, t1, ok1, m1 = b.evaluate(rng=rng)
            bad += int((ok0 != ok1).sum()) + int(((m0 != m1) & ok0).sum())
        out[name] = dict(class_tuples=int(len(ok0)), missing_tuples=int(ok0.sum()), violations=bad)
    out["seconds"] = time.time() - t0
    json.dump(out, open(HERE + "/turn_lemma.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
