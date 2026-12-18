"""Number-by-number comparison of this check's results (turn_*.json) with
the authors' saved files (turnover.json, draw.json) and the coordinator's
entrance_check.json.  Reads the study folder's files; writes nothing there
except turn_compare.json.  Run after the other turn_* scripts.
"""
import json
import math
import sys
from fractions import Fraction as F
sys.path.insert(0, __file__.rsplit("/", 1)[0])

HERE = __file__.rsplit("/", 1)[0]
STUDY = HERE.rsplit("/", 1)[0]
OUTSIDE = 304


def load(p):
    return json.load(open(p))


TO = load(STUDY + "/turnover.json")
DR = load(STUDY + "/draw.json")
EC = load(STUDY + "/entrance_check.json")
MT = load(HERE + "/turn_transfer.json")
MR = load(HERE + "/turn_readings.json")
MV = load(HERE + "/turn_variants.json")
MC = load(HERE + "/turn_companions.json")
MO = load(HERE + "/turn_onefamily.json")
MX = load(HERE + "/turn_extra.json")
MOR = load(HERE + "/turn_ordinary.json")

res = {"matched": 0, "disagreements": [], "notes": []}


def eq(tag, mine, theirs):
    if mine == theirs:
        res["matched"] += 1
    else:
        res["disagreements"].append(dict(item=tag, mine=mine, theirs=theirs))


def fam_price(e, d):
    n = e - OUTSIDE
    return F(1, n) * (F(1, d[0]) + F(1, d[1]))


F1 = TO["first history"]

# 1. transfer rows
rows_a = F1["transfer"]["rows"]
eq("transfer: number of rows", len(MT["payments"]), len(rows_a))
pn = po = pf = F(1)
for m, a in zip(MT["payments"], rows_a):
    k = m["k"]
    eq("transfer %d pair" % k, m["pair"], a["pair"])
    eq("transfer %d legal" % k, m["legal"], a["paid"])
    eq("transfer %d eligible" % k, m["e"], a["eligible"])
    eq("transfer %d degrees" % k, m["deg"], a["degrees"])
    eq("transfer %d named" % k, m["price"], a["named"])
    eq("transfer %d origins" % k, str(F(m["price"]) * m["origin"]), a["origins"])
    fp = fam_price(m["e"], m["deg"])
    eq("transfer %d family" % k, str(fp), a["family_named"])
    pn *= F(m["price"])
    po *= F(m["price"]) * m["origin"]
    pf *= fp
pc = F1["transfer"]["prices_from_the_cut"]
eq("transfer product named", str(pn), pc["named"])
eq("transfer product origins", str(po), pc["origins"])
eq("transfer product family", str(pf), pc["family_named"])
eq("living after transfer", MT["population_after"], F1["transfer"]["living_after"])
eq("all 24 spent", MT["all_24_spent"], F1["transfer"]["every_receiving_name_spent"])

# 2. table after the transfer
TA = F1["table after the transfer"]
ii = MT["ii"]
eq("outputs allow", ii["outputs"], sorted(TA["output sign lists (allowed)"]))
eq("companions totals", ii["companions_totals"], sorted(TA["companions totals lists"]))
eq("totals over 22", ii["totals_22"], sorted(TA["totals over each issue 22 descendants"]))
eq("parity vectors 16", ii["parity_vectors_16"], TA["parity vectors of the sixteen groups"])
eq("pairs (kappa, d)", ii["joint_pairs"], TA["pairs (companions totals, output signs)"])
eq("missing words on the 88", ii["missing_words_family"], TA["missing words on the descendants at one exterior"])
eq("minimal never odd together", sorted(ii["never_odd_together"]), sorted(TA["minimal sets of outputs never odd together"]))
eq("output lists by kappa", {k: sorted(v) for k, v in ii["outputs_by_companions_total"].items()},
   {k: sorted(v) for k, v in TA["output lists at each list of companions totals"].items()})
left = {}
for k, v in ii["outputs_by_companions_total"].items():
    for o in v:
        left.setdefault(o, set()).add(k)
eq("kappa sets left by an output list", {k: sorted(v) for k, v in left.items()},
   {k: sorted(v) for k, v in TA["companions totals sets left by an output list"].items()})
eq("distinct kappa sets left", len(set(frozenset(v) for v in left.values())), TA["distinct sets of companions totals left by an output list"])
wv = sum(math.prod(3 if c == "1" else 2 for c in o) for o in ii["outputs"])
eq("weight vectors on the outputs", wv, TA["weight vectors on the four outputs"])
eq("descendants one part of 88", MT["parts_after_mine"], [88])

# 3. supporting exteriors
for key, v in MT["iii_slices"].items():
    a = F1["supporting exteriors"][key]
    eq("exterior %s list" % key, v["list_used"], a["sign_list_of_the_word"])
    eq("exterior %s count" % key, v["slice_missing"], a["missing_on_the_22_at_this_exterior"])
eq("supporting exteriors: number", len(MT["iii_slices"]), len(F1["supporting exteriors"]))

# 4. readings
RA = F1["readings"]
mine_reads = {"U": MR["iv_single"]["U"], "P": MR["iv_single"]["P"], "Q": MR["iv_single"]["Q"], "R": MR["iv_single"]["R"],
              "UP": MR["iv_sequences"]["U then P"], "UQ": MR["iv_sequences"]["U then Q"],
              "UR": MR["iv_sequences"]["U then R"], "UQR": MR["iv_sequences"]["U then Q then R"],
              "UPR": MR["iv_sequences"]["U then P then R"]}
eq("readings: number of keys", sorted(mine_reads), sorted(RA))
for k, m in mine_reads.items():
    a = RA[k]
    eq("reading %s verdict" % k, m["verdict"] == "completed", a["pays"])
    rows_m = m["rows"]
    eq("reading %s payments tried" % k, len(rows_m), a["payments_tried"])
    pn = po = pf = F(1)
    for i, (rm, ra) in enumerate(zip(rows_m, a["rows"] + ([None] if a.get("refused") else []))):
        if ra is None:
            ref = a["refused"]
            eq("reading %s refusal pair" % k, rm["pair"], ref["pair"])
            eq("reading %s refusal degrees" % k, rm["deg"], ref["degrees"])
            eq("reading %s refusal legal" % k, rm["legal"], False)
            continue
        eq("reading %s %d pair" % (k, i + 1), rm["pair"], ra["pair"])
        eq("reading %s %d named" % (k, i + 1), rm["price"], ra["named"])
        eq("reading %s %d eligible" % (k, i + 1), rm["e"], ra["eligible"])
        eq("reading %s %d degrees" % (k, i + 1), rm["deg"], ra["degrees"])
        eq("reading %s %d origins" % (k, i + 1), str(F(rm["price"]) * rm["origin"]), ra["origins"])
        fp = fam_price(rm["e"], rm["deg"]) if rm["legal"] else F(0)
        eq("reading %s %d family" % (k, i + 1), str(fp), ra["family_named"])
        eq("reading %s %d legal" % (k, i + 1), rm["legal"], ra["paid"])
        pn *= F(rm["price"])
        po *= F(rm["price"]) * rm["origin"]
        pf *= fp
    if a["pays"]:
        p = a["prices_from_the_transfer"]
        eq("reading %s product named" % k, str(pn), p["named"])
        eq("reading %s product origins" % k, str(po), p["origins"])
        eq("reading %s product family" % k, str(pf), p["family_named"])

# 5. controls after U read
CA = F1["controls"]["after the output of U is read odd"]
eq("parts after U read", sorted(MR["vii_parts_after_U_read"]["parts"]), sorted(l["size"] for l in CA["labelled"]))
eq("P-out with R-out offered", MR["vii_pairs"]["P output with R output"]["legal"], CA["P_output_with_R_output"]["offered"])
eq("Q-out with R-out offered", MR["vii_pairs"]["Q output with R output"]["legal"], CA["Q_output_with_R_output"]["offered"])
eq("P-out with Q-out offered", MR["vii_pairs"]["P output with Q output"]["legal"], CA["P_output_with_Q_output"]["offered"])
eq("pair inside P output", MR["vii_named_pair_inside_P_output"]["price"], CA["named_pair_inside_P_output"]["named"])
eq("pair inside Q output", MR["vii_named_pair_inside_Q_output"]["price"], CA["named_pair_inside_Q_output"]["named"])
eq("pair inside R output", MR["vii_named_pair_inside_R_output"]["price"], CA["named_pair_inside_R_output"]["named"])

# 6. companion payments
CP = F1["controls"]["one payment between companions, no output, no reader"]
ncases = sum(len(v["cases"]) for v in CP.values())
res["notes"].append("companion payments in turnover.json: %d cases" % ncases)
for key, v in MC["viii"].items():
    pair = None
    a_case = None
    for pk, pv in CP.items():
        for ck, cv in pv["cases"].items():
            if cv["pair"] == [int(key.split()[1]), int(key.split()[4])]:
                a_case = cv
    if a_case is None:
        res["notes"].append("companion case %s not in turnover.json" % key)
        continue
    eq("companions %s named" % key, v["price"], a_case["named"])
    eq("companions %s descendant parts" % key, sorted(p["size"] for p in v["parts_four_law"]),
       sorted(l["size"] for l in a_case["labelled"]))
    eq("companions %s output lists" % key, v["outputs"], sorted(a_case["output lists"]))

# 7. prediction 6
P6 = F1["prediction 6 controls"]
for X in "UPQR":
    m = MV["v_variants"]["%s within" % X]
    a = P6["within choice in the copy of %s" % X]
    eq("pred6 %s output lists" % X, m["outputs"], sorted(a["output_sign_lists"]))
    eq("pred6 %s totals" % X, m["totals_22"], sorted(a["totals"]))
    eq("pred6 %s U then P pays" % X, m["U_then_P"] == "completed", a["reading_U_then_P"]["pays"])
    eq("pred6 %s transfer legal" % X, m["transfer_all_legal"], a["all_sixteen_legal"])
    if m["U_then_P"] == "completed":
        pn = F(1)
        for r in m["U_then_P_rows"]:
            pn *= F(r["price"])
        eq("pred6 %s U then P named" % X, str(pn), a["reading_U_then_P"]["prices"]["named"])
    pn = F(1)
    for p in m["transfer_prices"]:
        pn *= F(p)
    eq("pred6 %s transfer named" % X, str(pn), a["prices_from_the_cut"]["named"])

# 8. second replacement
SR = F1["second replacement"]
sec = MV["vi_second_copy"]
eq("second: triples", sec["triples"], SR["triples"])
eq("second: lists", sec["second_outputs"], sorted(SR["second_output_lists"]))
eq("second: all legal", sec["payments_all_legal"], SR["all_sixteen_legal"])
pn = F(1)
for rm, ra in zip(sec["second_copy_rows"], SR["rows"]):
    eq("second %d pair" % rm["k"], rm["pair"], ra["pair"])
    eq("second %d named" % rm["k"], rm["price"], ra["named"])
    pn *= F(rm["price"])
eq("second: rows", len(sec["second_copy_rows"]), len(SR["rows"]))
eq("second: product named", str(pn), SR["prices_from_the_transfer"]["named"])

# 9. surviving companions (overlapping cases)
SC = F1["surviving companions"]
pre = MC["companion_first_then_readings"]
eq("double in C of U then U, P: refused", pre["inside U's companions (double in C)"]["U_then_P"].startswith("refused at P test payment 4"),
   SC["double inside the C of U, then read the outputs of U and P"]["refused"]["at"] == 9)
eq("U with P companions then U: refused at U's 4th", pre["U companion with P companion"]["U_then_P"],
   "refused at U test payment %d" % (SC["A-rest of U with A-rest of P, then read the outputs of U and P"]["refused"]["at"] - 1))
eq("U with Q companions then U: refused at U's 4th", pre["U companion with Q companion"]["U_then_P"],
   "refused at U test payment %d" % (SC["A-rest of U with A-rest of Q, then read the outputs of U and P"]["refused"]["at"] - 1))
for lab in "UPQR":
    eq("C reader of %s alone" % lab, MX["e_C_readers"]["C of %s alone" % lab], SC["the reader on the C of %s alone" % lab])
eq("C of U then C of P named", MX["e_C_readers"]["C of U then C of P"]["named_product"],
   SC["the reader on the C of U, then on the C of P (companions only)"]["prices"]["named"])
eq("C of U then C of P pays", MX["e_C_readers"]["C of U then C of P"]["pays"],
   SC["the reader on the C of U, then on the C of P (companions only)"]["pays"])

# 10. ordinary rule
OR = F1["ordinary rule"]
mo = MOR["(a) from the parts after the transfer, with links"]
for seq, key in (("U then P", "UP"), ("U then Q", "UQ"), ("U then R", "UR")):
    rows = mo[seq]
    first = next(r for r in rows if not r["ordinary_legal"])
    eq("ordinary after transfer %s first refusal" % key, first["pair"],
       OR["given the actual parts after the transfer, read %s" % key]["ordinary_refusal"]["pair"])
mb = MOR["(b) from the law's parts after U's output read odd"]
for lab in "PQR":
    first = next(r for r in mb[lab] if not r["ordinary_legal"])
    eq("ordinary after U reader %s first refusal" % lab, first["pair"],
       OR["given the actual parts after the U reader, read %s" % lab]["ordinary_refusal"]["pair"])
oc = OR["given the actual parts at the cut, the transfer"]
for rm, ra in zip(MX["f_ordinary_from_cut_through_transfer"], oc["rows"]):
    eq("ordinary from cut %s named" % rm["pair"], rm["ordinary"], ra["named"])
    eq("ordinary from cut %s law" % rm["pair"], rm["law"], ra["law_named"])

# 11. last-birth control
LB = TO["last-birth control"]
for h in (1, 2):
    eq("last-birth record history %d" % h, MX["b_last_birth"][str(h)]["record_chance"], LB["history %d" % h]["record_chance"])
    eq("last-birth classes history %d" % h, MX["b_last_birth"][str(h)]["classes"], LB["history %d" % h]["classes"])
    eq("last-birth reader history %d" % h, MX["b_last_birth"][str(h)]["reader"], [r["named"] for r in LB["history %d" % h]["reader"]])
eq("last-birth difference", MX["b_last_birth"]["difference"], LB["difference first minus second"])

# 12. menu invariance
eq("menu invariance", MX["d_menu_invariant_after_0_to_4_payments_of_U_reader"],
   F1["menus invariant under exchanging two issues descendants, after 0..4 payments of the U reader"])

# 13. counterexample
CE = TO["the sentence on one setting of the companions: smallest counterexample"]
eq("counterexample sigma", MX["g_counterexample"]["sigma_at_exterior"], CE["sigma_at_x"])
eq("counterexample constant A-rest", len(MX["g_counterexample"]["outputs_with_first_five_constant"]),
   CE["missing_words_on_the_output_when_the_A_rest_is_constant"])
eq("counterexample mixed", "".join(map(str, MX["g_counterexample"]["outputs_with_first_five_mixed_even"])),
   "".join(CE["outputs_with_every_group_mixed"]))

# 14. draw.json
D1 = DR["history 1"]["reading 1: after the transfer, the output of U read odd"]
cls = MR["ix_first"]["classes"]
def mine_cls(name):
    return F(cls[name]["chance"]), cls[name]["pairs"]
mapping = {"designates P": ["both in P's output"], "designates Q": ["both in Q's output"],
           "failure: the third issue R": ["both in R's output"],
           "failure: a payment between two outputs": ["one in each of the outputs of Q and R"],
           "failure: outside, the rest of the population": ["rest of the population"],
           "failure: outside the outputs, the companions: P's companions": ["among the other descendants of P"],
           "failure: outside the outputs, the companions: Q's and R's companions, alone or with an output":
               ["among the other descendants of Q", "among the other descendants of R",
                "descendants of two issues (Q, R), not both outputs"]}
for k, names in mapping.items():
    ch = sum(mine_cls(n)[0] for n in names)
    pr = sum(mine_cls(n)[1] for n in names)
    eq("draw 1 %s chance" % k, str(ch), D1["classes"][k]["chance"])
    eq("draw 1 %s pairs" % k, pr, D1["classes"][k]["pairs"])
uc = D1["classes"]["failure: inside the descendants of U (its output already spent): its companions"]
ur = D1["classes"]["failure: inside the descendants of U (its output already spent): the reader's remainder"]
eq("draw 1 inside U's descendants chance", cls["among the other descendants of U"]["chance"], str(F(uc["chance"]) + F(ur["chance"])))
eq("draw 1 inside U's descendants pairs", cls["among the other descendants of U"]["pairs"], uc["pairs"] + ur["pairs"])
eq("draw 1 total pairs", MR["ix_first"]["legal_pairs"], sum(v["pairs"] for v in D1["classes"].values()))
for lab in "PQR":
    fin = MR["ix_first"]["finish"][lab]
    pa = D1["prescription"][lab]["drawn pair (first, second)"]
    eq("draw 1 prescription %s pays" % lab, fin["verdict"] == "completed", pa["pays"])
    eq("draw 1 prescription %s named" % lab, fin["finishing_price"], pa["after_the_draw"]["named"])
eq("draw 1 without rank", str(F(1, 68) + 2 * F(5, 2924)), D1["designation_without_rank_name"])
D2 = DR["history 1"]["reading 2: at the collected cut"]
c2 = MR["ix_second_at_collected_cut"]["classes"]
map2 = {"designates P": "both in P", "designates Q": "both in Q", "failure: the third issue R": "both in R",
        "failure: a double of U": "both in U", "failure: a payment between two issues": "across two receiving issues",
        "failure: outside the issues": "rest of the population"}
for k, n in map2.items():
    eq("draw 2 %s chance" % k, c2[n]["chance"], D2["classes"][k]["chance"])
    eq("draw 2 %s pairs" % k, c2[n]["pairs"], D2["classes"][k]["pairs"])
rec2 = D2["records (the draw, the reading of U, the rest of the target reader)"]
for lab in "PQR":
    fin = MR["ix_second_at_collected_cut"]["finish"][lab]
    eq("draw 2 %s pays" % lab, fin["verdict"] == "completed", rec2[lab]["pays"])
    eq("draw 2 %s record any pair" % lab, fin["record"], rec2[lab]["from_the_cut_with_any_pair_inside"])
    named_one = F(fin["record"]) / 15 if fin["verdict"] == "completed" else F(0)
    eq("draw 2 %s record one named pair" % lab, str(named_one), rec2[lab]["from_the_cut_with_one_named_pair"])
# whole-record prices
WR = DR["history 1"]["prices of the whole record"]
prep = F(MR["preparation_named_price"])
eq("preparation named", str(prep), WR["preparation_from_the_seed"]["named"])
tr = F(MR["transfer_named_price"])
eq("transfer from the seed", str(prep * tr), WR["transfer from the seed (named)"])
r1 = WR["reading 1 records (transfer, reader of U, the draw, the prescription)"]
uread = F(MR["iv_single"]["U"]["product"])
for lab in "QR":
    fin = MR["ix_first"]["finish"][lab]
    anyp = tr * uread * F(fin["class_chance"]) * F(fin["finishing_price"])
    eq("record 1 %s from the cut any pair" % lab, str(anyp), r1[lab]["from_the_cut_with_any_pair_inside"])
    eq("record 1 %s from the cut one named pair" % lab, str(anyp / 15), r1[lab]["from_the_cut_with_one_named_pair"])
    eq("record 1 %s from the seed" % lab, str(prep * anyp), r1[lab]["from_the_seed_with_any_pair_inside"])
for lab in "QR":
    fin = MR["ix_second_at_collected_cut"]["finish"][lab]
    eq("record 2 %s from the seed" % lab, str(prep * F(fin["record"])), rec2[lab]["from_the_seed_with_any_pair_inside"])

# 15. entrance_check.json against the literal one-issue tables and the actual state
OI = EC["one-issue tables"]
for third in ("across", "within"):
    for sign in (0, 1):
        m = MO["%s sign %d" % (third, sign)]
        a = OI["%s, source sign %d" % (third, sign)]
        eq("ec %s %d missing" % (third, sign), m["counts"][-1], a["missing"])
        eq("ec %s %d vectors" % (third, sign), m["group_parity_vectors"], sorted(a["parity vectors, groups in the order listed"]))
        eq("ec %s %d pairs" % (third, sign), m["pairs_companions_total_output"],
           sorted("".join(map(str, p)) for p in a["(companions' total, output sign)"]))
CO = EC["composition with the six collected lists (first history)"]
eq("ec vectors 16", ii["parity_vectors_16"], CO["parity vectors of the 16 groups"])
eq("ec pairs", ii["joint_pairs"], CO["pairs (companions' totals, output signs)"])
eq("ec outputs", ii["outputs"], sorted(CO["output sign lists over all companion settings"]))
eq("ec totals", ii["totals_22"], sorted(CO["totals over each issue's 22 descendants"]))
eq("ec weights", wv, CO["weight vectors on the four outputs (each weight 1 to 5)"])
eq("ec minimal", sorted(ii["never_odd_together"]), sorted(CO["minimal sets of outputs never odd together"]))
for X in "UPQR":
    eq("ec pred6 %s lists" % X, len(MV["v_variants"]["%s within" % X]["outputs"]),
       EC["controls of prediction 6, by composition"]["within choice in the copy of %s" % X]["output sign lists"])
eq("ec second triples", sec["triples"], EC["second replacement, by composition"]["triples (first companions' totals, second companions' totals, second outputs)"])

# 16. the second history
SH = MX["a_second_history"]
eq("second history: readings equal the first's with P, Q exchanged", SH["readings: second equals first with P and Q exchanged"], True)
eq("second history: transfer prices equal", SH["transfer prices equal the first's"], True)

res["counts"] = dict(matched=res["matched"], disagreements=len(res["disagreements"]))
json.dump(res, open(HERE + "/turn_compare.json", "w"), indent=1, default=str)
print(json.dumps(res["counts"]), json.dumps(res["disagreements"], indent=1, default=str)[:4000])
print(res["notes"])
