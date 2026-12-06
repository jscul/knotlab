"""Count the necessary N exposure on the fixed stream-6 births 47 through 93."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
SCOPE = "FREE-FROM-BIRTH-24-20261205-001"
SEAL = "c35ee4534c1badeaa9ecb8d5e8bd1fcae1f826d7"
ARCHIVE = f"artifacts/{SCOPE}/{SCOPE}-E001_free/streams/stream-6"
INPUTS = {
    "K.json": "ea5f6ced947ee98f0611fdf3dc5b5b7deb22604da0c678b74c7aa1d47a560a7f",
    "N.json": "77ef92f2c4b6bb5ef6206c91e1a0ebb222057d3bb2b077d030935e2fc06c955f",
    "source.json.gz": "6203c77ff67eda64250ca792d05b33cd300939c56e308af3b3ea93832f928c8c",
}
FIRST, LAST = 47, 93
Q, Q_SIGNS = (3, 4, 18, 25), ("0110", "1001")
CUTS = ("omit_M_K", "omit_D", "omit_J")
INHERITED = ("keep_M_K", "omit_M", "omit_K", "omit_M_K", "omit_J")
WORDS = tuple(f"{w:04b}" for w in range(16))


def need(condition, issue):
    if not condition:
        raise ValueError(issue)


def stamp(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def read(name):
    blob = (ROOT / ARCHIVE / name).read_bytes()
    need(sha256(blob).hexdigest() == INPUTS[name], f"The sealed {name} record differs")
    return json.loads(gzip.decompress(blob) if name.endswith(".gz") else blob)


def clauses(roster):
    return [c for law in roster for c in (tuple(v+1 for v in law), tuple(-v-1 for v in law))]


def pins(axes, word):
    return [v+1 if bit == "1" else -v-1 for v,bit in zip(axes,word,strict=True)]


def allowed_mask(solver, axes):
    return sum(1 << i for i,word in enumerate(WORDS) if solver.solve(assumptions=pins(axes,word)))


def holder_support(rosters, holders):
    """In each cut, bit v marks realizability of h=v with Q=0110."""
    masks = {h:{} for h in holders}
    for cut,roster in rosters.items():
        with Minisat22(bootstrap_with=clauses(roster)) as sat:
            early, late = (pins(Q,sign) for sign in Q_SIGNS)
            for h in holders:
                mask = 0
                for value, literal in enumerate((-h-1,h+1)):
                    possible = sat.solve(assumptions=early+[literal])
                    need(possible == sat.solve(assumptions=late+[-literal]), "A holder sign disagrees under complement")
                    mask |= int(possible) << value
                masks[h][cut] = mask
    return masks


def common(mask):
    return mask["omit_M_K"] & mask["omit_D"] & mask["omit_J"]


def paid_routes(source):
    request = source["first_D_request"]
    need(request["birth"] == 26 and request["payer"] == [13,21] and request["both_shadows_paid_actual"], "Wrong fixed lower shadow")
    chosen, = [r["arms"] for r in source["shadow_chronologies"] if r["pair"] == request["payer"]]
    steps = {r["birth"]:r for r in source["ancestral_chronology"]["steps"][:LAST-24]}
    shadow_steps = {name:{r["birth"]:r for r in arm["steps"][:LAST-24] if r["birth"] >= FIRST}
                    for name,arm in chosen.items()}
    need(set(shadow_steps) == {"requested_intact","omit_D"}, "Wrong paid shadow arms")
    return steps, shadow_steps


def check_paid(step, shadow_steps, event):
    age, payer, knot = event["absolute_birth"], event["held_pair"], event["knot"]
    need(step["birth"] == age and step["drawn_pair"] == payer and step["knot"] == knot, "The ancestral record describes another accepted event")
    need(all(step["arms"][arm]["passes"] and step["arms"][arm]["actual_pair_used"] for arm in INHERITED),
         "An inherited arm lacks the actual payer")
    for rows in shadow_steps.values():
        shadow = rows[age]
        need(shadow["passes"] and shadow["drawn_used"] and shadow["drawn"] == payer and shadow["physical_knot"] == knot,
             "The sealed paid shadow differs from the accepted event")


def cut_rosters(stage, drops):
    return {cut:tuple(k for i,k in enumerate(stage) if i not in indices) for cut,indices in drops.items()}


def explain_birth(before, after, event, cut_positions, step):
    width = 1 + max(map(max, before))
    knot = tuple(event["knot"])
    holders = [h for h in knot if 27 <= h < width]
    fresh = max(knot) == width
    need(fresh == (event["gate_reason"] == "fresh") and event["stage_sha256"] == stamp(after),"The physical birth or freshness differs")
    row = {"birth":event["absolute_birth"],"written_knot":knot,"actual_payer":event["held_pair"],
           "kind":"fresh" if fresh else "all_old","holders":[]}
    if not holders:
        return row
    physical = {}
    with Minisat22(bootstrap_with=clauses(before)) as sat:
        for h in holders:
            physical[h] = [allowed_mask(sat, Q[:slot] + (h,) + Q[slot+1:]) for slot in range(4)]
    full = [h for h in holders if 65535 in physical[h]]
    pre_cuts, post_cuts = cut_rosters(before,cut_positions), cut_rosters(after,cut_positions)
    for phase, rosters in (("before",pre_cuts),("after",post_cuts)):
        need(all(stamp(stage) == step[phase]["raw"][cut] for cut,stage in rosters.items()),
             "A literal cut differs from the sealed ordered roster")
    compatible_pre, compatible_post = holder_support(pre_cuts,full), holder_support(post_cuts,full)
    for h in holders:
        pre, post = compatible_pre.get(h), compatible_post.get(h)
        item = {"holder":h,"role":"payer_member" if h in event["held_pair"] else "third",
                "physical_pre_masks_by_Q_slot":physical[h]}
        if pre is not None:
            need(all(post[k] & ~pre[k] == 0 for k in CUTS),"Adding the actual write creates a forbidden-sign completion")
            item.update(cut_holder_masks_pre=pre,cut_holder_masks_post=post,
                        common_holder_mask_pre=common(pre),common_holder_mask_post=common(post))
        row["holders"].append(item)
    return row


def summarize(rows):
    count = Counter()
    for row in rows:
        holders = row["holders"]
        count["births"] += 1
        count["births_with_direct_holder"] += bool(holders)
        count["holder_incidences"] += len(holders)
        count["direct_panels"] += 4*len(holders)
        live_at = {"pre":False,"post":False}
        for holder in holders:
            count[f"holder_as_{holder['role']}"] += 1
            full = holder["physical_pre_masks_by_Q_slot"].count(65535)
            count["full_16_panels"] += full
            count["possible_orientations_on_full_16_panels"] += 2*full
            for phase in live_at:
                common_mask = holder.get(f"common_holder_mask_{phase}",0)
                count[f"{phase}_compatible_panels"] += full*bool(common_mask)
                count[f"{phase}_compatible_orientations"] += full*common_mask.bit_count()
                live_at[phase] |= bool(full and common_mask)
        for phase, live in live_at.items():
            count[f"births_with_{phase}_compatible_panel"] += live
    return dict(count)


def run():
    k, n, source = (read(name) for name in INPUTS)
    base = tuple(map(tuple,source["source"]["base"]))
    prefix = tuple(map(tuple,source["source"]["births"][:24]))
    births = prefix + tuple(map(tuple,n["births"][:LAST-24]))
    events = n["accepted_events"][:LAST-24]
    m, repeat, founder = source["M"], source["K"], source["founder"]
    need(k["group"] == n["group"] == 6 and len(base) == 34 and len(prefix) == 24 and len(births) == LAST
         and m["birth"] == 24 and repeat["birth"] == k["terminal_absolute_birth"] == n["phase_start_birth"] == 46
         and n["phase_parent_sha256"] == INPUTS["K.json"] and matches_frozen_prefix(k, n, base, prefix, births)
         and tuple(m["Q"]) == Q and tuple(m["Q_words"]) == Q_SIGNS and founder["founder_birth"] == 20
         and source["counts"]["N_actual_payment_and_Q_live_prefixes"] == LAST-FIRST+1,
         "The archive differs from the fixed seventh-stream exposure")
    cut_positions = {"omit_M_K": {len(base)+24-1,len(base)+46-1}, "omit_D": {m["D_index"]},
                     "omit_J": {len(base)+founder["founder_birth"]-1}}
    need(base[m["D_index"]] == (4,13,21),"Wrong starting omission")
    accepted = {e["absolute_birth"]:e for e in events}
    live = {row["birth"]:row for row in source["prefixes"][:LAST-24]}
    steps, shadows = paid_routes(source)
    rows = []
    for age in range(FIRST,LAST+1):
        event, availability = accepted[age], live[age]
        need(event["knot"] == availability["knot"] == list(births[age-1]) and event["held_pair"] == availability["payer"]
             and availability["common_actual_payment"] and all(availability["Q_signs_live"][cut] for cut in CUTS)
             and availability["common_actual_payment_and_Q_live"],"The predeclared exposure birth lacks recorded support")
        check_paid(steps[age],shadows,event)
        rows.append(explain_birth(base+births[:age-1],base+births[:age],event,cut_positions,steps[age]))
    counts = {kind:summarize([r for r in rows if r["kind"] == kind]) for kind in ("all_old","fresh")}
    total = summarize(rows)
    need(total["births"] == 47 and total["direct_panels"] == 200 and total["full_16_panels"] == 196
         and counts["all_old"]["post_compatible_panels"] == 157 and counts["all_old"]["post_compatible_orientations"] == 215,
         "The necessary exposure changed")
    return {"seal":SEAL,"stream_index":6,"fixed_K":46,"audited_birth_interval":[FIRST,LAST],
            "inputs_sha256":{f"{ARCHIVE}/{name}":digest for name,digest in INPUTS.items()},"Q":Q,"Q_signs":Q_SIGNS,
            "counts":counts,"total":total,"births":rows,
            "orientation_definition":"For each physically full-16 pre-birth panel, there are two complementary orientations. Bit v records a cut completion with Q=0110 and holder=v, with its complementary completion at Q=1001. The three cuts are tested separately.",
            "fresh_write_boundary":"A write using a fresh third name extends every earlier allowed state, by setting the fresh name opposite an old payer. Its old target panels therefore cannot lose words on that birth."}


def matches_frozen_prefix(k,n,base,prefix,births):
    return (n["birth_offset"] == k["birth_offset"] == 24
            and k["births"] == n["births"][:22]
            and stamp(base+prefix) == k["whole_source_stage"] == n["whole_source_stage"]
            and stamp(base+births[:46]) == k["stage_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    opts = parser.parse_args()
    data = (json.dumps(run(),sort_keys=True,separators=(",", ":"))+"\n").encode("ascii")
    if opts.write:
        path = Path(__file__).with_suffix(".json")
        if path.exists():
            need(path.read_bytes() == data,"The exposure receipt differs")
        else:
            with path.open("xb") as f:
                f.write(data)
    print(f"Seventh-stream exposure receipt SHA-256 {sha256(data).hexdigest()}")
