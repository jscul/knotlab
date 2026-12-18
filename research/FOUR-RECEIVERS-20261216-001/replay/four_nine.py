"""Rank and lineage varied separately (unregistered check of the reading
that the excluded issue follows lineage, not the place in the order).

V's two doubles are placed at birth ranks (A,B), (C,D) or (E,F) among the
six earlier payments (the S,T crosses fill the other ranks in order), and
independently their issues are converted as the first, second or third
pair; receivers are U, then one issue per conversion pair in conversion
order (P, Q, R).  Nine runs.  The lineage reading predicts that the issue
never odd with U is always the one fed by V's doubles.
"""
import json
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from four_variants import run  # noqa: E402


def main():
    out = []
    for place in range(3):
        order = ["ST1", "ST2", "ST3", "ST4"]
        order = order[:2 * place] + ["V1", "V2"] + order[2 * place:]
        st_births = [x for x in order if x.startswith("ST")]
        st_pairs = [(st_births[0], st_births[1]), (st_births[2], st_births[3])]
        for feed in range(3):
            pairing = list(st_pairs)
            pairing.insert(feed, ("V1", "V2"))
            r = run(order, pairing)
            fed = "PQR"[feed]
            sl = r["receiver_parts"][0]["sign_lists"] if len(r["receiver_parts"]) == 1 else None
            excl = ["PQR"[j - 1] for j in range(1, 4) if sl and not any(x[0] == 1 and x[j] == 1 for x in sl)]
            rec = dict(place_of_V_doubles="ABCDEF"[2 * place:2 * place + 2], fed_receiver=fed,
                       order=order, pairing=[list(p) for p in pairing],
                       one_part_of_24=(len(r["receiver_parts"]) == 1 and r["receiver_parts"][0]["size"] == 24),
                       sign_lists=sl, never_odd_with_U=excl, follows_lineage=(excl == [fed]))
            out.append(rec)
            print(json.dumps(rec), flush=True)
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_nine.json", "w"), indent=1)


if __name__ == "__main__":
    main()
