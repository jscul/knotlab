"""Count every eligible pin subset by symbolic restrictions of sealed before-tables."""

import argparse
from functools import cache
import gzip
from hashlib import sha256
import json

from replay_446 import FULL_INPUT_MASK,HERE,OLD_SIGNATURE,PORTS,ROOT,admitted,atomic_record,exact,frozen_prefix,git_bytes,require


FAMILY=ROOT/"artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots"


def maximal(masks):
    clear=[]
    for m in sorted(set(masks),key=lambda value:(-value.bit_count(),value)):
        if not any(m&other==m for other in clear):
            clear.append(m)
    return tuple(sorted(clear))


def minimal(masks):
    clear=[]
    for m in sorted(set(masks),key=lambda value:(value.bit_count(),value)):
        if not any(m&other==other for other in clear):
            clear.append(m)
    return tuple(sorted(clear))


def restrict(positive,caps,bit,held):
    if held:
        return tuple(d for d in positive if not (d&bit)),maximal(c&~bit for c in caps if c&bit)
    return minimal(d&~bit for d in positive),maximal(c&~bit for c in caps)


@cache
def count(positive,caps):
    if not caps or (positive and positive[0]==0):
        return 0
    domain=0
    for cap in caps:
        domain|=cap
    limited=minimal(d&domain for d in positive)
    if limited!=positive:
        return count(limited,caps)
    if not positive and len(caps)==1:
        return 1<<caps[0].bit_count()
    if positive:
        support=min(positive,key=int.bit_count)
    else:
        support=caps[0]^caps[-1]
    bit=support&-support
    return sum(count(*restrict(positive,caps,bit,s)) for s in (False,True))


def run(seal):
    observed=json.loads((HERE/"observed_receipt.json").read_text())
    source=observed["source_sealed_minimums"]
    baseline=FAMILY/"actual/selection.json"
    locked=json.loads(git_bytes(baseline,seal))
    prior_path=ROOT/locked["published_intact_crosscheck"]["path"]
    before_bytes=git_bytes(ROOT/locked["all_intact_states"]["path"],seal,locked["all_intact_states"]["sha256"])
    table=json.loads(gzip.decompress(before_bytes))
    context_record=json.loads(git_bytes(FAMILY/"pin_choices.json",seal))
    saved_context=json.loads(git_bytes(prior_path,context_record["upper_revision"],context_record["upper_input_table_sha256"]))
    require(table["axes"]==list(PORTS),"The sealed before-table has a different tuple order")
    _,base,births=frozen_prefix()
    pre=base+births[:-1]
    supplied={raw:words for raw,words in table["before_445"]}
    projected=[[raw,sum(1<<int(w,2) for w in words)] for raw,words in sorted(supplied.items())]
    require(projected==[[raw,bits] for raw,bits,_ in saved_context["all_original_rows_before_and_after_3bit_masks"]],
            "The sealed before-445 table differs from the independently checked old full-original roster")
    for raw,entries in supplied.items():
        for word,value in entries.items():
            complete=int(value,16)
            require(complete&FULL_INPUT_MASK==raw and exact.as_word(complete,PORTS)==word and all(admitted(complete,k) for k in pre),
                    "An issued full contextual state fails its specific original input or law")
    anchor,sign=next(iter(OLD_SIGNATURE.items()))
    constraints=minimal(source["indispensable_difference_sets"])
    caps=(FULL_INPUT_MASK,)
    for suffix in ("00","01","10","11"):
        word=str(sign)+suffix
        qualified=maximal(FULL_INPUT_MASK^(raw^anchor) for raw,entries in supplied.items() if word in entries)
        caps=maximal(a&b for a in caps for b in qualified)
    possibilities={key:{"source_valid":count(*restrict(constraints,(FULL_INPUT_MASK,),1<<14,flag)),
                         "eligible":count(*restrict(constraints,caps,1<<14,flag))} for key,flag in (("pinned",True),("free",False))}
    total=count(constraints,caps)
    require(total==context_record["eligible_pin_choices"] and possibilities==context_record["pin_14_comparison"]
            and sum(v["eligible"] for v in possibilities.values())==total and count(constraints,(FULL_INPUT_MASK,))==context_record["source_valid_pin_choices"],
            "The independent exact decomposition disagrees with the issued pin-choice total")
    receipt={"baseline_seal":seal,"sealed_before_projection_sha256":sha256(before_bytes).hexdigest(),"all_feasible_starting_pin_sets":count(constraints,(FULL_INPUT_MASK,)),
             "exact_eligible_pin_sets":total,"pin_14_split":possibilities,"maximal_allowed_pin_masks_before_the_source_constraints":caps,
             "symbolic_recurrence_cache":[count.cache_info().hits,count.cache_info().misses]}
    atomic_record(HERE/"pin_choices_receipt.json",receipt)
    print(json.dumps(receipt,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal",required=True)
    run(parser.parse_args().seal)
