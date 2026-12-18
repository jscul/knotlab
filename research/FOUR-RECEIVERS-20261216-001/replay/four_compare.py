"""Number-by-number comparison of the authors' saved result files with the
independent results under replay/four_*.json (run after the other four_
scripts).  Reads the authors' files only; writes four_compare.json."""
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
STUDY = HERE.parent


def load(p):
    return json.loads(Path(p).read_text())


def main():
    out = {"agree": 0, "disagree": []}

    def check(label, a, b):
        if a == b:
            out["agree"] += 1
        else:
            out["disagree"].append(dict(item=label, authors=a, independent=b))

    c = load(STUDY / "collect.json")
    mine = load(HERE / "four_histories.json")
    for h in (1, 2):
        A = c["history %d" % h]["steps"]
        M = mine["history%d" % h]["steps"]
        check("h%d number of payments" % h, len(A), len(M))
        prev_sizes = [8]
        for k, (a, m) in enumerate(zip(A, M), start=1):
            check("h%d step %d pair" % (h, k), a["pair"], m["pair"])
            check("h%d step %d named price" % (h, k), a["named"], m["price"])
            check("h%d step %d part size" % (h, k), a["part"], m["part_size"])
            check("h%d step %d degrees" % (h, k), a["degrees"], m["deg"])
            check("h%d step %d eligible" % (h, k), a["eligible"], m["e"])
            check("h%d step %d origin pairs" % (h, k), a["slots"], m["origin_mult"])
            check("h%d step %d parts before" % (h, k), sorted(a["sizes"]), sorted(prev_sizes))
            check("h%d step %d payer births" % (h, k), a["payer_births"], m["payer_births"])
            prev_sizes = [p[0] for p in m["parts_after"]]
        check("h%d named product" % h, c["history %d" % h]["named"], mine["history%d" % h]["named_path_price"])
        check("h%d origin product" % h, c["history %d" % h]["origins"], mine["history%d" % h]["origin_path_price"])
    # readings
    r = load(STUDY / "read.json")
    rd = load(HERE / "four_readers.json")
    for h in (1, 2):
        for key, mk in (("UP", "U_then_P"), ("UQ", "U_then_Q"), ("UR", "U_then_R")):
            a = [(s["paid"], s["named"]) for s in r["history %d" % h]["readings"][key]["steps"]]
            m = [(s["legal"], s["price"]) for s in rd["history%d" % h][mk]["steps"]]
            check("h%d reading %s" % (h, key), a, m)
        for key in "UPQR":
            a = [(s["paid"], s["named"]) for s in r["history %d" % h]["readings"][key]["steps"]]
            m = [(s["legal"], s["price"]) for s in rd["history%d" % h]["single_" + key]]
            check("h%d single reader %s" % (h, key), a, m)
    offers = r["offers that differ just after the U reader"]
    for h in (1, 2):
        dp = rd["history%d" % h]["U_then_P"]["double_prices_after_U"]
        check("h%d double inside P after U" % h, offers["P-P"][h - 1], dp["P"]["price"])
        check("h%d double inside Q after U" % h, offers["Q-Q"][h - 1], dp["Q"]["price"])
    # challenges
    ch = load(STUDY / "challenges.json")
    ex = load(HERE / "four_extra.json")
    nl = ch["newest issue collected last"]
    check("record, first history", nl["first"].get("record_chance", nl["first"].get("chance")), ex["ab_last"]["h1_AB_last"]["two_draw_record"])
    check("record, second history", nl["second"].get("record_chance", nl["second"].get("chance")), ex["ab_last"]["h2_AB_last"]["two_draw_record"])
    check("record difference", nl["difference_first_minus_second"], ex["ab_last"]["difference_h1_minus_h2"])
    fr = load(HERE / "four_free.json")
    for x in ch["one sign left free in the preparation"]:
        m = fr["history%d_%s" % (x["history"], x["mode"])]
        check("free sign h%d %s sign lists" % (x["history"], x["mode"]), x["sign_lists"], m["sign_lists"])
        check("free sign h%d %s last trial price" % (x["history"], x["mode"]), x["last_named"], m["last_trial_price"])
        check("free sign h%d %s receiver part" % (x["history"], x["mode"]), x["receiver_part_size"], m["receiver_part_size"])
        check("free sign h%d %s payments before collection" % (x["history"], x["mode"]), x["payments_before_collection"], m["payments_before_collection"])
        check("free sign h%d %s population" % (x["history"], x["mode"]), x["population_at_collection"], m["population_at_collection"])
    stg = load(HERE / "four_stages.json")
    vb = ch["V-derived bed"]
    check("V bed all tests", vb["all three cross signs tested"]["sign_lists_z1_z2_u_p_free"], stg["V_bed_all_tests"])
    check("V bed first sign free", vb["first cross sign left free"]["sign_lists_z1_z2_u_p_free"], stg["V_bed_first_sign_free"])
    check("V bed no test count", len(vb["no cross sign tested"]["sign_lists_z1_z2_u_p_free"]), stg["V_bed_no_tests_count"])
    check("conversion bed missing vectors", ch["conversion identity on a separate bed"]["missing_weight_vectors"], stg["conversion_bed"]["missing_weight_vectors"])
    # reorder
    ro = load(STUDY / "reorder.json")
    check("448 parity vectors", ro["parity vectors after the six earlier payments"]["vectors"], stg["parity_vectors_448_check"]["n1"])
    check("seed in four doubles", ro["the seed paid in four doubles"]["signs"],
          ["".join(map(str, s)) for s in stg["seed_four_doubles"][0]])
    var = load(HERE / "four_variants.json")
    two = [v for v in var if v.get("name", "").startswith("two receivers")][0]
    check("two receivers from V lineage, signs", ro["two receivers from the V-doubled lineage (not registered)"]["signs"],
          ["".join(map(str, s)) for s in two["receiver_parts"][0]["sign_lists"]])
    for h, key in ((1, "history 1, payments 16 to 17"), (2, "history 2, payments 36 to 37")):
        a = ro["where the guard is removed"][key]
        m = stg["history%d" % h]["first_cross_V_pair"]
        check("guard entries h%d" % h, sorted(a["removed_entries_V_pair_values_and_joint"]),
              sorted("%s:%d" % tuple(x) for x in m["removed_V_remainder_classes_and_t"]))
        check("guard added h%d" % h, a["added"], m["added"])
    print(json.dumps(out, indent=1))
    (HERE / "four_compare.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
