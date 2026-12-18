"""Is the second history the first one in another order, renamed by birth rank?

(i)   schedule identity: reorder the first history's payments by the stated
      order and rename every name by birth rank; compare with the second
      history payment by payment;
(ii)  table identity on all living names (all parts, all groups), names
      matched by the same renaming;
(iii) every inverted pair of payments acts on disjoint names and neither
      uses a name issued by the other (so the order can be reached by
      exchanging adjacent independent payments; the commutation lemma is
      proved in the review note);
(iv)  under naming by birth rank, the final tables of the two histories
      differ exactly by exchanging the names of P and Q; every step's part
      sizes, menu and price agree.
"""
import json
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_histories as fh  # noqa: E402

ORDER = list(range(1, 11)) + [13, 14, 11, 12, 15, 16] + list(range(37, 57)) + \
    list(range(17, 37)) + list(range(57, 78)) + [79, 78, 80]


def fresh_of(j):
    return list(range(8 + 6 * (j - 1) + 1, 8 + 6 * j + 1))


def main():
    st1, rec1, info1 = fh.build(1)
    st2, rec2, info2 = fh.build(2)
    pairs1 = [tuple(r["pair"]) for r in rec1 if r["legal"]]
    pairs2 = [tuple(r["pair"]) for r in rec2 if r["legal"]]
    assert sorted(ORDER) == list(range(1, 81))
    # name map: seed fixed; fresh names of h1 payment j -> position k
    nmap = {n: n for n in range(1, 9)}
    bmap = {0: 0}
    for k, j in enumerate(ORDER, start=1):
        for a, b in zip(fresh_of(j), fresh_of(k)):
            nmap[a] = b
        bmap[j] = k
    renamed = [(nmap[a], nmap[b]) for (a, b) in (pairs1[j - 1] for j in ORDER)]
    schedule_identity = renamed == pairs2
    first_diff = None
    for k, (x, y) in enumerate(zip(renamed, pairs2), start=1):
        if x != y:
            first_diff = (k, x, y)
            break
    # (iii) inversions independent
    pos = {j: k for k, j in enumerate(ORDER)}
    inversions = []
    bad = []
    for j in range(1, 81):
        for jp in range(j + 1, 81):
            if pos[jp] < pos[j]:
                inversions.append((j, jp))
                pj, pjp = set(pairs1[j - 1]), set(pairs1[jp - 1])
                if pj & pjp or (pjp & set(fresh_of(j))) or (pj & set(fresh_of(jp))):
                    bad.append((j, jp))
    # (ii) table identity: parts as sets of names with relation over groups
    def parts_named(st, gmap=None, nm=None):
        out = {}
        for i, p in enumerate(st.parts):
            gids, rows = st.part_relation(i)
            g2 = [gmap[g] if gmap else g for g in gids]
            order = sorted(range(len(g2)), key=lambda k: g2[k])
            rows2 = frozenset(tuple(r[k] for k in order) for r in rows)
            members = tuple(tuple(sorted((nm[x] if nm else x) for x in st.groups[gids[k]])) for k in order)
            out[members] = rows2
        return out
    P1 = parts_named(st1, bmap, nmap)
    P2 = parts_named(st2)
    table_identity = P1 == P2
    living_identity = sorted(nmap[x] for x in st1.living()) == st2.living()
    # (iv) rank naming: exchange the names of P (birth 78) and Q (birth 79)
    swapn = {x: x for x in range(1, 489)}
    for a, b in zip(fresh_of(78), fresh_of(79)):
        swapn[a], swapn[b] = b, a
    swapg = {g: g for g in range(0, 81)}
    swapg[78], swapg[79] = 79, 78
    P1_rank = parts_named(st1)
    P1_rank_swapped = parts_named(st1, swapg, swapn)
    rank_identity_plain = P1_rank == P2
    rank_identity_after_PQ_exchange = P1_rank_swapped == P2
    diff_parts_plain = [m for m in P2 if P1_rank.get(m) != P2[m]]
    steps_equal = all((a["part_size"], a["e"], a["deg"], a["price"]) == (b["part_size"], b["e"], b["deg"], b["price"])
                      for a, b in zip(rec1, rec2))
    res = dict(order=ORDER,
               schedule_identity=schedule_identity, first_difference=first_diff,
               inversions=len(inversions), inversions_not_independent=bad,
               table_identity_all_parts=table_identity, living_names_identity=living_identity,
               living_count=len(st2.living()), parts=len(st2.parts),
               rank_naming_tables_equal=rank_identity_plain,
               rank_naming_parts_that_differ=[list(map(list, m)) for m in diff_parts_plain],
               rank_naming_tables_equal_after_exchanging_P_and_Q=rank_identity_after_PQ_exchange,
               every_step_part_size_eligible_degrees_price_equal=steps_equal)
    print(json.dumps({k: v for k, v in res.items() if k != "order"}, indent=1))
    json.dump(res, open(__file__.rsplit("/", 1)[0] + "/four_reorder.json", "w"), indent=1)


if __name__ == "__main__":
    main()
