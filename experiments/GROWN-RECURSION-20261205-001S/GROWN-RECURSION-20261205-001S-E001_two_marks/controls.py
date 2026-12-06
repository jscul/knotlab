"""Signed causal and chronological comparisons for shortlisted S pairs."""

from functools import cache
from pathlib import Path
import sys

from scan import require, solver, units


ARCHIVED_CHECKS = Path(__file__).resolve().parents[3] / "research/GROWN-RECURSION-20261205-001/recognition_check"
sys.path.insert(0,str(ARCHIVED_CHECKS))
from rep7 import (continue_match, deletion_gate, digest, fixed_original, introducing_comparison, lifted_introduction_witnesses,
                  omit, ordered_match, payment, projected, signed_returns)


def complete_exclusive(returns):
    return bool(returns) and all(row["exclusive"] for row in returns.values())


def signed_check(stage, path):
    """Read only the eight signed possibilities needed before counting originals."""
    old,new = path["early"]["axes"],path["later"]["axes"]
    verdicts = {}
    with solver(stage) as board:
        for word,expected in path["alignment"].items():
            target,ancestor = units(new,word),units(old,expected)
            verdicts[word] = {"aligned":board.solve(assumptions=target+ancestor),
                              "bypass":any(board.solve(assumptions=target+[-lit]) for lit in ancestor)}
    return verdicts


def exclusive_check(result):
    return len(result)==2 and all(row["aligned"] and not row["bypass"] for row in result.values())


def reversed_word(axes, word, name):
    index = axes.index(name)
    return word[:index]+("1" if word[index]=="0" else "0")+word[index+1:]


def siblings(before,after,axes,lost,holder):
    all_words = {}
    for word in lost:
        origins = projected(before,units(axes,word))
        intact = fixed_original(after,origins,units(axes,reversed_word(axes,word,holder)))
        all_words[word] = {"before":origins,"sibling":intact,"all":bool(origins) and origins.keys()==intact.keys()}
    return all_words


def mate_originals(after,path,role,sources):
    holder,entered,retired = role["holder"],path["entered"],path["retired"]
    old,new = path["early"]["axes"],path["later"]["axes"]
    mates = {}
    for word,earlier in path["alignment"].items():
        origins = sources[word]["aligned"]
        if holder==retired:
            # The older holder is not in the new reading. Both flips are
            # needed to produce an intact mate for the loss itself.
            older_bit = earlier[old.index(holder)]
            pin = units(new,reversed_word(new,word,entered))+units((holder,),"0" if older_bit=="1" else "1")
        else:
            pin = units(new,reversed_word(new,word,holder))
        mates[word] = fixed_original(after,origins,pin)
    return mates


class Comparisons:
    def __init__(self,base,events):
        self.base = base
        # A caller can give its live list. Every scored query slices at the
        # participating source or endpoint instead of accessing a future.
        self.events = events

    def stage(self,age):
        return self.base+tuple(tuple(event["knot"]) for event in self.events[:age])

    @cache
    def mark_match(self,maybe_source_index,j_birth,lower_index,early_axes):
        origin = self.events[maybe_source_index-1]
        earlier_J = self.events[j_birth-1]
        forbidden = set(early_axes) | set(origin["knot"]) | set(earlier_J["knot"]) | set(self.base[lower_index])
        before = self.stage(maybe_source_index-1)
        return {**ordered_match(before,origin,forbidden),"pre_mark_real_stage_sha256":digest(before)}

    def probe(self,path):
        """Apply the full registered checks only after literal aligned returns."""
        early,later = path["early"],path["later"]
        start,end = early["age"],later["age"]
        result = {"earlier_age":start,"earlier_axes":early["axes"],"earlier_roles":early["source_roles"],
                  "lower_rows_at_source":early["lower_rows"],"later_age":end,"later_axes":later["axes"],
                  "retired":path["retired"],"entered":path["entered"],"entered_at":path["entered_at"],
                  "alignment":path["alignment"],"status":"retained_sign_incompatible","tested_choices":[]}
        if len(path["alignment"])!=2:
            return result
        if not early["source_roles"] or not early["lower_rows"]:
            result["status"] = "no_initial_holder" if not early["source_roles"] else "no_lower_return_at_source"
            return result
        post = self.stage(end)
        old_index = len(self.base)+start-1
        cut = omit(post,old_index)
        r_check = signed_check(cut,path)
        result["earlier_literal"] = r_check
        result["status"] = "no_exclusive_earlier_return"
        if not exclusive_check(r_check):
            return result
        d_checks = {i:signed_check(omit(post,i),path) for i in early["lower_rows"]}
        result["lower_literal"] = d_checks
        result["status"] = "no_exclusive_shared_lower_return"
        lower_rows = [i for i,c in d_checks.items() if exclusive_check(c)]
        if not lower_rows:
            return result
        reference = self.return_models(cut,path)
        operative = siblings(self.stage(end-1),post,later["axes"],later["lost"],path["entered"])
        result["physical_later_siblings"] = operative
        result["earlier_return"] = reference
        result["status"] = "later_complete_original_sibling_failed"
        if not all(row["all"] for row in operative.values()):
            return result
        result["earlier_cut_payment"] = payment(self.base,self.events[:end],omit_age=start)
        result["earlier_cut_gate"] = deletion_gate(self.stage,old_index,start,end)
        result["status"] = "earlier_cut_unpaid_or_unlawful"
        if not self.funded(result["earlier_cut_payment"],result["earlier_cut_gate"]):
            return result
        result["status"] = "all_tested_roles_failed"
        for role in early["source_roles"]:
            for lower in lower_rows:
                choice = self.pay_choice(path,role,lower,reference)
                result["tested_choices"].append(choice)
                if choice["status"]=="provisional_complete":
                    result["status"] = "provisional_complete"
                    return result
        return result

    @staticmethod
    def funded(receipt,gate):
        return receipt["first_unpaid"] is None and gate["first_loss"] is None

    @staticmethod
    def return_models(stage,path,renumber=tuple):
        return signed_returns(stage,target_axes=renumber(path["later"]["axes"]),
                              earlier_axes=renumber(path["early"]["axes"]),signs=path["alignment"])

    def pay_choice(self,path,role,lower,reference):
        early,later = path["early"],path["later"]
        start,end = early["age"],later["age"]
        first_age,holder = role["introduced"],role["holder"]
        physical,source_stage = self.stage(end),self.stage(start)
        i_index = len(self.base)+first_age-1
        founder = self.events[first_age-1]
        proof = {"role":role,"lower_index":lower,"lower":self.base[lower],"J":founder,
                 "status":"initial_complete_original_sibling_failed"}
        proof["source_siblings"] = siblings(self.stage(start-1),source_stage,early["axes"],early["lost"],holder)
        if not all(row["all"] for row in proof["source_siblings"].values()):
            return proof
        proof["required_mates"] = mate_originals(physical,path,role,reference)
        proof["status"] = "no_same_original_source_reversal"
        if not all(proof["required_mates"].values()):
            return proof

        proof["lower_return"] = self.return_models(omit(physical,lower),path)
        proof["lower_source_cohorts"] = {word:projected(omit(source_stage,lower),units(early["axes"],word)) for word in early["lost"]}
        proof["lower_payment"] = payment(omit(self.base,lower),self.events[:end],allow_alternates_before=start)
        proof["all_past_same_payer"] = proof["lower_payment"]["first_missing_actual_payer"] is None
        proof["lower_gate"] = deletion_gate(self.stage,lower,0,end)
        proof["status"] = "lower_cut_unpaid_or_unlawful"
        if not self.funded(proof["lower_payment"],proof["lower_gate"]):
            return proof

        j_cut = omit(physical,i_index)
        proof["introducing_literal"] = signed_check(j_cut,path)
        proof["introducing_bare_payment"] = payment(self.base,self.events[:end],omit_age=first_age)
        proof["status"] = "no_exclusive_introducing_return"
        if not exclusive_check(proof["introducing_literal"]):
            return proof
        proof["introducing_old_cohorts"] = {word: projected(omit(source_stage,i_index),units(early["axes"],word)) for word in early["lost"]}
        proof["status"] = "no_introducing_return_at_earlier_mark"
        if not all(proof["introducing_old_cohorts"].values()):
            return proof
        proof["introducing_gate"] = deletion_gate(self.stage,i_index,first_age,end)
        proof["status"] = "introducing_real_projection_fails_whole_gate"
        if proof["introducing_gate"]["first_loss"] is not None:
            return proof
        comparator,stages,renumber = introducing_comparison(self.stage(first_age-1),founder,self.events[first_age:end])
        proof["introducing_paid"] = comparator
        proof["status"] = "introducing_matched_history_failed"
        if end not in stages:
            return proof
        literal_J = self.return_models(j_cut,path)
        paid_J = self.return_models(stages[end],path,renumber)
        require(complete_exclusive(paid_J) and all(paid_J[w]["all"].keys()==literal_J[w]["all"].keys() for w in paid_J),
                "A private lift changes the literal signed original cohort")
        proof["introducing_paid_return"] = paid_J
        proof["introducing_explicit_lifts"] = {w:lifted_introduction_witnesses(j_cut,stages[end],row["all"],founder,renumber)
                                                for w,row in literal_J.items()}

        match = self.mark_match(start,first_age,lower,early["axes"])
        proof["earlier_local_match"] = {k:v for k,v in match.items() if k not in ("true","neutral")}
        proof["status"] = "earlier_local_true_neutral_cannot_enroll"
        if not match["passes"]:
            return proof
        local = continue_match(match,self.events[start:end],mark=start,use=end,target_axes=later["axes"],target_words=later["lost"])
        proof["earlier_paid_true_neutral"] = local
        proof["status"] = "earlier_local_true_neutral_cannot_continue"
        if not all(row["live_through"]==end for row in local.values()):
            return proof
        require(all(local["neutral"]["originals_at_use"][w].keys()==reference[w]["all"].keys()
                    and not local["true"]["originals_at_use"][w] for w in later["lost"]),
                "The true/neutral original assignment sets disagree with the corresponding literal local histories")
        proof["status"] = "provisional_complete"
        return proof
