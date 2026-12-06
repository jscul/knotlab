"""Count intact complete originals at the actual two-write export by the signed source implication."""

from collections import Counter
import json

from export_check import AXIS_SIGN, ORIGINAL, base_input
from cohorts import enumerate_lower


def run():
    states=enumerate_lower(base_input())
    rows={AXIS_SIGN:Counter(),AXIS_SIGN.translate(str.maketrans("01","10")):Counter()}
    for U in states:
        bit=lambda v:(U>>v)&1
        for word,counts in rows.items():
            t=int(word[-1])
            if tuple(bit(v) for v in ORIGINAL[:-1])!=tuple(map(int,word[:-1])):
                continue
            counts["originals_with_six_other_measured_values"]+=1
            assert all(bit(v)==t for v in (21,19,22,18))
            if bit(8)==t:
                counts["lost_at_older_top"]+=1
                continue
            counts["survived_older_top"]+=1
            # The left output and the top participant equal t. The old top forces
            # the right output opposite, whence its second feeder must equal t.
            # Only the preparer can constrain the new name before the last row.
            before={g for g in (0,1) if len({bit(15),bit(19),g})>1}
            after={g for g in before if len({bit(18),t,g})>1}
            counts["preclose_originals_for_new_lost_word"]+=t in before
            counts["same_original_surviving_sibling"]+=t in before and (1-t) in after
            counts["postclose_originals_for_new_lost_word"]+=t in after
            if t in before:
                assert bit(15)==1-t and before=={0,1} and after=={1-t}
    assert rows[AXIS_SIGN]==rows[AXIS_SIGN.translate(str.maketrans("01","10"))]
    return {"intact_complete_originals":len(states),"by_sign":rows}


if __name__=="__main__":
    print(json.dumps(run(),separators=(",",":")))
