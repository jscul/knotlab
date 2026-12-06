"""Give signed before/after certificates for the registered source closures."""

from donors381 import DONORS, path
from records381 import read_at, require, save
from relations370 import Project, digest, literal_state, mask, obeys


SCIENCE = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"


def at_stage(base, births, age, marked_M, marked_K, cut):
    d, j, m = marked_M["D_index"], marked_M["J"], marked_M["birth"]
    stage = base + births[:age]
    if cut == "omit_D":
        remain = base[:d] + base[d + 1:] + births[:age]
        erased = (base[d],)
    elif cut == "omit_J":
        remain = base + births[:j - 1] + births[j:age]
        erased = (births[j - 1],)
    else:
        k = marked_K["birth"]
        require(cut == "omit_M_K" and 0 < m < k <= age, "A double cut is not available at this physical stage")
        remain = base + tuple(x for a, x in enumerate(births[:age], 1) if a not in (m, k))
        erased = births[m - 1], births[k - 1]
    require(len(remain) + len(erased) == len(stage), "The retained source-stage identity differs")
    return remain, erased


def certify(group):
    stop = read_at(SCIENCE, path("stops", group))
    source = read_at(SCIENCE, path("sources", group, compressed=True))
    name = "intermediate" if "K" in stop["marks"] else "repeat"
    physical = read_at(SCIENCE, path(name, group))
    base = tuple(map(tuple, read_at(DONORS, path("donors", group))["base"]))
    births = tuple(map(tuple, physical["births"]))
    M, K = stop["marks"]["M"], stop["marks"].get("K")
    axes, signs = tuple(M["Q"]), tuple(M["Q_words"])
    limits = {}
    lower = M["birth"]
    for cut in ("omit_D", "omit_J", "omit_M_K"):
        if cut == "omit_M_K" and K is None:
            continue
        start = K["birth"] if cut == "omit_M_K" else lower
        first, previous = None, None
        for age in range(start, len(births) + 1):
            remain, erased = at_stage(base, births, age, M, K, cut)
            with Project(remain) as view:
                paired = {s: view.obtain(axes, s) for s in signs}
            require(len({v is None for v in paired.values()}) == 1, "An exact closure lacks its complement")
            exists = all(x is not None for x in paired.values())
            require(first is None or not exists, "An old forbidden word reopens after an append")
            if exists:
                witnesses = {s: literal_state(x, remain, axes, s) for s, x in paired.items()}
                require(all(any(not obeys(int(x, 16), (mask(k),)) for k in erased) for x in witnesses.values()),
                        "A signed cut witness obeys all actual omitted laws")
                previous = {"birth": age, "signed_states": witnesses, "roster_sha256": digest(remain)}
            elif first is None:
                require(previous is not None and previous["birth"] == age - 1, "The first closure has no immediately preceding signed openings")
                added = births[age - 1]
                require(all(not obeys(int(x, 16), (mask(added),)) for x in previous["signed_states"].values()),
                        "An earlier explicit cut witness survives the allegedly decisive knot")
                first = {"birth": age, "closing_knot": added, "signed_states_before": previous,
                         "both_absent_after": True, "after_roster_sha256": digest(remain)}
        issued = source["first_Q_closures"].get(cut)
        require((first is None) == (issued is None) and (not first or first["birth"] == issued["birth"]),
                "The exact signed boundary differs from the sealed source lifetime")
        limits[cut] = first or {"both_live_through": len(births), "last_witnesses": previous}
    return {"group": group, "end_of_source_tape": len(births), "Q": axes, "signs": signs,
            "K": K["birth"] if K else None, "literal_source_first_closures": limits,
            "J_closure_already_at_registered_K": bool(K and limits["omit_J"].get("birth") == K["birth"])}


if __name__ == "__main__":
    groups = [certify(i) for i in range(8)]
    assert [d["group"] for d in groups if d["J_closure_already_at_registered_K"]] == [0, 1, 2]
    print(save("source_boundaries.json", {"seal": SCIENCE, "groups": groups}))
