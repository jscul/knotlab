"""Read ordered archive rows through the first accepted later incidence, inclusively."""
import gzip
import json
from pathlib import Path
import sys

import source

sys.path.insert(0,str(source.ROOT/"experiments"/source.OLD_FAMILY/"replay"))
import same_input as prior


def rows_until(path, field):
    """Read a compact archived JSON array one element at a time; no later row is decoded on stop."""
    marker=f'"{field}":['
    decoder=json.JSONDecoder()
    with gzip.open(path,"rt",encoding="ascii") as f:
        text=""
        while marker not in text:
            part=f.read(2048)
            if not part:
                raise ValueError(f"Missing {field} in {path}")
            text+=part
        text=text.split(marker,1)[1]
        while True:
            text=text.lstrip()
            if text.startswith("]"):
                return
            if text.startswith(","):
                text=text[1:].lstrip()
            while True:
                try:
                    row,end=decoder.raw_decode(text)
                    break
                except json.JSONDecodeError:
                    part=f.read(2048)
                    if not part:
                        raise ValueError("Unfinished archived row")
                    text+=part
                    text=text.lstrip()
                    if text.startswith(","):
                        text=text[1:].lstrip()
                    elif text.startswith("]"):
                        return
            text=text[end:]
            yield row


def design(commit):
    declaration=source.ROOT/"research"/source.FAMILY.parent.name/"preregistration.md"
    contract=source.FAMILY/"contract.json"
    source.seal(commit,[declaration,contract])
    assert source.read(contract)["status"]=="Frozen"
    return {"commit":commit,"declaration":source.ref(declaration),"contract":source.ref(contract)}


def pick(commit):
    declared=design(commit)
    locked=source.select()
    ancestor=source.read(source.PRIMARY)
    trace_ref=ancestor["clock"]["raw_sources"][2]
    path=source.ROOT/trace_ref["file"]
    assert trace_ref["sha256"]==source.ref(path)["sha256"]
    source.seal(prior.CLOCK_SEAL,[path])
    base,initial=prior.src.base_and_births()
    early=prior.get(prior.src.ORIGIN)
    setup=prior.referenced(early["registered_prefix"])
    first=prior.referenced(setup["raw_traces"])["histories"][0]
    clock=first["rows"]+prior.referenced(early["new_offers"])["rows"]
    births=list(initial)
    late=[]
    germane=[]
    saved_through=source.START
    target=None
    stream=rows_until(path,"rows")
    try:
        for row in stream:
            _,birth,_,_,law,verdict,_=row
            assert row[0]==len(clock)+1 and birth==len(births)+1
            clock.append(row)
            if birth>saved_through:
                late.append(row)
                if source.HOLDER in law:
                    germane.append(row)
            if verdict=="accepted":
                births.append(tuple(law))
                if birth==saved_through:
                    assert source.digest(clock)==locked["source_raw_prefix_sha256"] and source.digest(base+tuple(births))==locked["source_397_stage_sha256"]
                elif birth>saved_through and source.HOLDER in law:
                    target=birth
                    break
                elif birth==source.CAP:
                    break
    finally:
        stream.close()
    assert len(births)==(target or source.CAP) and clock[-1][5]=="accepted"
    assert [r[1] for r in germane if r[5]=="accepted"]==([] if target is None else [target])
    return {"design":declared,"base":base,"births":tuple(births),"raw":clock,"late":late,"germane":germane,
            "target":target,"first_setup_trace":first,"source_198":early,"raw_ref":trace_ref}
