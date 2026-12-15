"""Reconcile matched two-draw probabilities and every measured collective output."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path


HOME_STUDY = Path(__file__).resolve().parents[1]


def saved(relative):
    return json.loads((HOME_STUDY / relative).read_text())


def odds():
    independent, primary = saved("review/odds.json"), saved("census/results.json")
    names = {"service":"service", "use":"use", "strict_fixed":"strict_use",
             "ordinary_older_control":"ordinary_comparison_no_loss", "any_older_control":"older_comparison_no_loss"}
    full = {tuple(r["sides"][0]["first_pair"]): r for r in primary["first_rows"]}
    assert len(full) == len(independent["classes"])
    paired = defaultdict(Counter)
    for record in independent["classes"]:
        their = full[tuple(sorted(record["left"]))]
        first = Fraction(2*record["multiplicity"],64*(record["serving"]-1))
        assert first == Fraction(their["first_class_weight"])
        subtotal = [Counter(),Counter()]
        for z,n,a,b in record["partner_rows"]:
            if a[0] == b[0] == "unavailable":
                continue
            signs = ["".join(str(int(test(v))) for v in (a,b)) for test in (
                lambda v: v[0] != "unavailable", lambda v: v[0] == "separation", lambda v: v[1])]
            group = paired["/".join(signs)]
            group["path_classes"] += 1
            for i, (state, f, o, any_old, m) in enumerate((a,b)):
                if not m:
                    continue
                prob = Fraction(12*n,68*(m-1))
                group[("left_path_mass","right_path_mass")[i]] += prob*first
                for key,yes in zip(names,(True,state=="separation",f,o,any_old)):
                    if yes:
                        subtotal[i][key] += prob
        for i in range(2):
            check=their["sides"][i]["next_draw"]
            for name,other in names.items():
                assert subtotal[i][name] == Fraction(check[other])
    marked = primary["matched_second_by_availability_separation_strict"]
    assert set(paired)==set(marked)
    for key,v in marked.items():
        assert all(paired[key][k] == Fraction(q) for k,q in v.items())
    exchange = saved("review/exchange.json")["all_strict_classes_completely_equal_under_exchange"]
    assert [exchange[str(i)] for i in range(2)] == [r["whole_relation_exchange"]["path_classes"]
                                                     for r in primary["strict_second_output_exchange"]]
    return len(full),len(marked)


def collective():
    r,c=saved("review/collective.json"),saved("collective/results.json")
    checks=0
    for mode, rows in c.items():
        for row in rows:
            q=r[row["setting"]][mode]
            for a,x in [("gate_price","first_payment"),("rival_gate_price","rival_first_payment")]:
                assert q[a] == row[x]["pair_price"]
            for a,x in [("pre_gate_13_s","before_gate_menu_13_s"),("gate_probe","gate_new_offer"),
                        ("rival_probe","rival_new_offer"),("older","older_substitute_offer"),("n_hidden","present_H_names"),
                        ("named_price_from_seed","named_cleanup_gate_and_use_from_seed"),
                        ("cleanup_price","probability_of_cleanup_from_17")]:
                assert q[a]==row[x]
            for a,x in [("use","actual_use"),("same","same_payer_rival"),("older_use","older_substitute_use"),
                        ("other","other_family_rival")]:
                v,w=q[a],row[x]
                assert v["offer"]==w["price"]
                if w["offer"]:
                    assert v["separates"]==w["separates_old_meeting"]
                    assert v["new_can_meet_hidden"]==w["offered_surviving_H_names"]
                    f=w["new"]
                    old=sorted(int(n) for n,p in w["next_offer_from_one_fresh_slot"].items()
                               if Fraction(p) and not f<=int(n)<f+6)
                    assert v["all_other_new_part_members"]==old
            checks+=1
    return checks


if __name__ == "__main__":
    print("Matched first classes, two-draw outcome combinations, collective settings and stages:", *odds(), collective())
