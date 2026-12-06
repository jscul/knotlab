"""Independent additional-native-prefix and projected-word audit of the released connector."""

from hashlib import sha256
import gzip
from itertools import product
import json
from pathlib import Path
from subprocess import check_output
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"research/COMPOSE-GROWN-JOINS-20261206-001/referee"))
from replay import base_input,fixed,held,laws,model_original,replay,signed_models

RELEASE="ba9d9a1495"
SOURCE="artifacts/DEEPER-GROWN-JOINS-20261206-001C/DEEPER-GROWN-JOINS-20261206-001C-E001_grown_before_close/source.json.gz"
SOURCE_HASH="cade763a727ce3d20fabb68fc743c3c0ddf3e6b0ab1783ccd6df14e8ede51ebd"
RESULT="artifacts/GROWN-LOWER-SUPPLY-20261206-001A/GROWN-LOWER-SUPPLY-20261206-001A-E001_connecting_pair/connecting.json.gz"


def sponsor(anchor,pivot):
    return ((anchor,pivot,True),((anchor[0],pivot),pivot+1,True))


def priced(earlier,target,later,anchor):
    """Pay a true or private-pair older write and replay every later real write."""
    pivot=max(set().union(*earlier))+1
    move=lambda v:v+2 if v>=pivot else v
    rest=tuple((tuple(sorted(map(move,p))),move(z),fresh) for p,z,fresh in later)
    real,third,fresh=target
    assert not fresh and max((*real,third))<pivot
    for role,donor in (("true",real),("neutral",(pivot,pivot+1))):
        seq=sponsor(anchor,pivot)+((donor,third,False),)+rest
        replay(earlier,seq)
        yield role,earlier+laws(seq),move


def connectors(stage,partner,axes):
    b=max(set().union(*stage))+1
    c,d=b+1,b+2
    continuation=((tuple(sorted((11,partner))),b,True),((11,b),c,True),((b,c),d,True))
    accepted=replay(stage,continuation)
    earlier_words=list(signed_models(stage,axes))
    final=stage+laws(continuation)
    assert earlier_words==list(signed_models(final,axes))
    return final,(b,c,d),{"ternary_checks":[row["exact_ternary_projections"] for row in accepted],
                           "donors":[row["actual_donor_indices_in_local_roster"] for row in accepted],
                           "old_table_count":len(earlier_words),"old_table_sha256":sha256(" ".join(earlier_words).encode()).hexdigest()}


def fixed_local(stage,axes,bcd,U,word,partner):
    r=(U>>11)&1
    a=(U>>partner)&1
    b,c,d=bcd
    req=model_original(hex(U))[1]+fixed(axes,word)
    pair=signed_models(stage[:-1],(b,c),req)
    trio=signed_models(stage,(b,c,d),req)
    direct={"".join(map(str,(x,y,z))) for x,y,z in product((0,1),repeat=3)
            if len({r,a,x})>1 and len({r,x,y})>1 and len({x,y,z})>1}
    assert set(trio)==direct and set(pair)=={w[:2] for w in direct}
    mixed=f"{1-r}{r}"
    assert mixed+"0" in trio and mixed+"1" in trio and str(r)*2 not in pair
    return {"original":hex(U),"old_word":word,"r_a":(r,a),"pair":pair,"third":trio}


def full():
    raw=check_output(["git","show",RELEASE+":"+SOURCE],cwd=ROOT)
    assert sha256(raw).hexdigest()==SOURCE_HASH
    archive=json.loads(gzip.decompress(raw))["cases"][0]
    base=base_input()
    steps=tuple((tuple(p),z,fresh) for p,z,fresh in archive["steps"])
    axes=tuple(archive["axes"])
    r=11
    partners=sorted(next(v for v in pair if v!=r) for pair in held(base) if r in pair)
    partner=partners[0]
    signed=tuple(archive["relation"]["lost"])
    variants=[("intact",base,steps)]
    variants+= [(f"source_{i}",base,steps[:site]+steps[site+1:]) for i,site in enumerate((3,7))]
    variants+= [(f"lower_{i}",base[:site]+base[site+1:],steps) for i,site in enumerate(archive["lower_cuts"])]
    literal={}
    patterns={}
    prices={}
    anchor=tuple(archive["matched_top"]["common_anchor"])
    for label,lower,seq in variants:
        replay(lower,seq)
        pre=lower+laws(seq[:-1])
        original=lower+laws(seq)
        end,bcd,literal[label]=connectors(original,partner,axes)
        free,bcd0,_=connectors(pre,partner,axes)
        assert bcd==bcd0
        patterns[label]=[]
        for w in signed:
            role=w if label!="intact" else w[:-1]+str(1-int(w[-1]))
            if label=="intact":
                U=int(archive["fixed_original"][w]["original"],16)
                assert set(signed_models(free,(33,),model_original(hex(U))[1]))=={"0","1"}
                assert set(signed_models(end,(33,),model_original(hex(U))[1]))=={role[-1]}
            else:
                models=archive["individual_interventions"][label][w]["outputs"]
                old=int(next(iter(models.values())),16)
                U=old&((1<<27)-1)
                assert set(signed_models(end,(29,32),fixed(axes,role)))==set(models)
                t=int(w[-1])
                feeders=[1-t]*4
                if label.startswith("lower"):
                    feeders[int(label[-1])]=t
                own=int(label[-1])//2 if label.startswith("lower") else int(label[-1])
                expected=feeders+([1-t,t] if own==0 else [t,1-t])
                assert set(signed_models(end,(27,28,30,31,29,32),fixed(axes,role)))=={"".join(map(str,expected))}
                if label.startswith("lower"):
                    cut=base[archive["lower_cuts"][int(label[-1])]]
                    assert len({(U>>v)&1 for v in cut})==1
            patterns[label].append(fixed_local(end,axes,bcd,U,role,partner))
        for side,state,_ in priced(pre,seq[-1],(),anchor):
            _,_,prices[f"ending/{label}/{side}"]=connectors(state,partner,axes)
    for i,entry in enumerate(archive["matched_earlier"]):
        if i<2:
            site=entry["retained_site_index"]
            prefix,old,later=base+laws(steps[:site]),steps[site],steps[site+1:]
            label=f"source_{i}"
        else:
            site=archive["lower_cuts"][i-2]
            prefix,old,later=base[:site]+base[site+1:],(tuple(entry["true_lower_payer"]),entry["true_lower_third"],False),steps
            label=f"lower_{i-2}"
        for side,state,move in priced(prefix,old,later,tuple(entry["anchor"])):
            encoded=tuple(map(move,axes))
            _,_,prices[f"earlier/{label}/{side}"]=connectors(state,partner,encoded)
            p,third,fresh=steps[-1]
            later_close=(tuple(sorted(map(move,p))),move(third),fresh)
            for later_side,second,_ in priced(state[:-1],later_close,(),anchor):
                _,_,prices[f"nested/{label}/{side}/{later_side}"]=connectors(second,partner,encoded)
    assert len(prices)==50
    # Pay both arms against the same original new name and carry all later offers.
    new=(((partner,11),34,True),((11,34),35,True),((34,35),36,True))
    new_prices={}
    for i,(pair,new_name,_) in enumerate(new):
        common=base+laws(steps)+laws(new[:i])
        preparation=((pair,new_name,True),)
        replay(common,preparation)
        donor=11 if 11 in pair else pair[0]
        move=lambda v:v+(v>=new_name)
        rest=tuple((tuple(map(move,p)),move(z),fresh) for p,z,fresh in new[i+1:])
        for side,paid in (("true",pair),("fresh",tuple(sorted((donor,new_name))))):
            first=((paid,new_name+1,True),)
            pre=common+laws(preparation)
            last=pre+laws(first)
            replay(pre,first)
            if i==1 and side=="fresh":
                assert rest[0][0] not in held(last)
                new_prices[(i,side)]="next payer unavailable"
            else:
                replay(last,rest)
                new_prices[(i,side)]="paid through last birth"
    official_raw=(ROOT/RESULT).read_bytes()
    issued=json.loads(gzip.decompress(official_raw))["evidence"]
    assert issued["stop"]=="first_usable" and len(issued["outcomes"])==1
    assert partners==[m[0] for m in issued["menu"]]
    actual=issued["outcomes"][0]
    assert actual["original_partner"]==partner and actual["only_new_next_payer_donors"]==[len(base)+11]
    for label,ents in patterns.items():
        for observed,saved in zip(ents,actual["fixed_complete_originals"][label],strict=True):
            assert observed["old_word"]==saved["word"] and observed["original"]==saved["complete_original"]
            assert set(observed["pair"])==set(saved["before_next_fresh_pair_words"])
            assert set(observed["third"])==set(saved["after_next_fresh_words"])
    for (i,side),result in new_prices.items():
        saved=actual["fresh_introducing_diagnostics"][f"birth_{11+i}"]["arms"][side]
        assert saved["passes"]==(result=="paid through last birth")
    for label,case in literal.items():
        assert case["old_table_count"]==(126 if label=="intact" else 128)
    assert all(v["old_table_count"]==(126 if (k=="ending/intact/true" or
                    k.startswith("earlier/") and k.endswith("/true") or
                    k.startswith("nested/") and k.endswith("/true/true")) else 128) for k,v in prices.items())
    return {"original_partners_in_order":partners,"selected":partner,"start":SOURCE_HASH,"production_sha256":sha256(official_raw).hexdigest(),
            "literal_rosters":literal,"signed_replays":patterns,"matched_terminal_rosters":prices,
            "connector_prices":{f"{i+11}/{s}":result for (i,s),result in new_prices.items()},
            "scope":"The retained W relation and immediate fresh use. No fifth causal original or second four-cause region is certified."}


if __name__=="__main__":
    print(json.dumps(full(),separators=(",",":")))
