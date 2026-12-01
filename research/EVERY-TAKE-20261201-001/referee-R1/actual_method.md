# Actual-state check

All 157 stored stages from 154 histories were read. The test found no
six-unequal-word top in the candidate classes below. An arbitrary grouping
can still fall outside all checked classes.

| Check | Examinations | Result |
| --- | ---: | --- |
| Three disjoint strict bound triples used as the upper groups | 8,160,552 across 135 stages | All eight words for every grouping |
| All regroupings of every such choice | 2,284,954,560 | An equal word for every examination |
| Two structural completions of every distinct sign placement | 179,012 from 89,506 placements | All eight words for every grouping |
| Nine disjoint participating blocks, up to 1,000 rosters per stage | 41,840,120 from 149,429 rosters | An equal word for every examination |
| Structurally strict rosters drawn by the three starting rules | 4,220,160 from 15,072 rosters | An equal word for every examination |
| Unrestricted witness-guided proposals | 4,629 across 157 stages | An equal word for every proposal |

Twenty-two stages admit no three disjoint strict bound triples. Seven
stages admit no roster of nine participating blocks, one has exactly 429,
and the 1,000-roster limit was reached on 149. The unrestricted search
reached its proposal limit on 113 stages and the conflict limit on 44.
It leaves unrestricted arbitrary groupings unresolved. All 157 name
permutations recovered the same eight-word candidate image. The main
roster run took 311.72 seconds and peaked at 210,472 KiB. The unrestricted
pass took 61.77 seconds and peaked at 71,236 KiB.

The question is whether nine disjoint structurally strict blocks on a stored
stage can bind under the two successive majority readings. A structurally
strict block uses three distinctions and shares at most one with any raw law.
An upper group reads the majority of the majority values of three such
blocks. A candidate is a grouping into three upper groups. Its actual top
relation is the set of their joint values over all states allowed by the raw
not-all-equal laws. The six unequal words give the strict top used in the
earlier check. One verified equal-word witness rules out that top in the
stated orientation. A top image with all eight words also excludes a strict
top after any independent complementation of the three outputs.

The primary input is the raw stage law list in `out/run/`. The separate lower
recount supplies the strict bound triples when a class requires them. The
reader checks the saved raw-law hash, compares ordered raw laws with the
independent recount and recomputes the sign placements from the recounted
triples. Recorded crossing-search verdicts, history probabilities and
expected results play no part in candidate selection. All 157 complete
stored stage payloads are in scope. They come from 153 round-twelve
one-take departures and four archived rounds of one ROUTES history. All
16 DEV compressed streams lack a trailer. The scan got 11,722 complete
JSONL records over all streams and zero partial JSONL lines.

The cheapest search tries to exclude all candidates with a set of complete
raw states. If it finds an uncovered candidate, a separate solver queries
the raw laws for an equal-word witness for that grouping. Every returned
witness is verified directly and excludes all groupings for which it gives
an equal top. An equal-excluding candidate receives all eight top queries.
If the candidate search proves unsatisfiability, the witnesses cover the
whole candidate class. Reaching a search budget leaves that class unresolved.

This is a bounded independent check. It begins with an actual archived case
and a built control that binds on actual states. Compute is limited to one
process, one numerical thread and 2 GiB of address space.

The largest-case pilot that rebuilt the lower inventory in the same
process reached the memory cap. The accepted procedure takes the separate
recount as input. Its final three-stage timed pilot covered 47, 58 and 84
distinctions, with all 252,533 three-triple choices and their 70,709,240
regrouping examinations. That pilot took 6.64 seconds at a peak of
120,752 KiB. The raw-only and profile-certificate searches each had a
separate timed pilot at their final settings.

## Candidate choices and weights

| Class | Choice rule | Words checked |
| --- | --- | --- |
| Three strict bound triples as the three upper groups | Every disjoint choice from the independently recounted triples | All eight |
| Three disjoint strict bound triples regrouped | Every disjoint choice in sorted triple order | An equal word under each of the 280 groupings |
| Nine participating blocks | First 1,000 disjoint rosters per stage in deterministic solver order, or all when fewer | An equal word under each of the 280 groupings |
| Arbitrary structurally strict blocks | Up to 32 draws per stage starting with no fixed blocks, one strict bound triple, or the five blocks of one sign pair | An equal word under each of the 280 groupings |
| Crossing-compatible placement of one sign pair | Every distinct placement. Greedily complete once in raw-name order and once in a seeded permutation, deduplicating per placement | All eight on the sampled completions |
| Witness-guided search over arbitrary structurally strict groupings | At most 32 proposals and 4,096 conflicts per proposal for every stored stage | Query an equal word on each proposal and all eight words if it is absent |

A sign pair supplies two crossing triples with one common block and four
other disjoint blocks. Its common block belongs to one upper group. The
other two groups each receive one block from either triple. There are two
placements before any duplicates among sign pairs are removed. Candidate
choices are counted by stage appearance, with one count per examined
grouping in each class. Two choices of three triples can supply the same
nine blocks, so the regrouping count can examine a grouping more than once.
Classes may overlap. The drawn completions and
rosters have the weighting induced by the specified seeds and greedy rule.
For the unrestricted nine-block class there is no enumerated denominator of
possible groupings.

## Checks and limits

For a raw witness panel, one state gives all three upper bits directly.
Global complementation of the raw word is allowed by every raw law and
complements the three readings. Complete states witness the four
complementary word pairs. The all-eight pass queries the original laws for
every outstanding pair. The equal-word pass similarly queries for every
grouping left uncovered. The grouping search orders interchangeable blocks
and upper groups by their least raw name. This picks one representative from
each class of readouts that differ only by their order. The search over
arbitrary blocks has a separate proposer and raw-state solver. An exhausted
budget leaves the universal claim unresolved.

The built 39-law control from the earlier actual-state check supplies one
fixed nine-block roster. The checker recovers its nine-reading relation
and computes each grouped image from that relation, independently of the
direct top queries. The 100 lower words give ten six-unequal and 270
eight-word top images. In each of the ten, every single-law deletion
restores an equal word and no single law determines a reading. The
reduced six-word relation passes K1–K3. [Control check](actual_control_knot.json)

The checker tests a binding grouping and an equal-word grouping
by fixing each in the proposer, and checks that deleting a needed law
restores an equal witness. It also transports a positive and a negative
control under a raw-name permutation, reverses the law order and each of
the block orders, and verifies the raw witnesses and their complements
after transport. One candidate per stage is recoded the same way when
the lower inventory is available.

## Exact test of all completions of some sign placements

Fix the five blocks of a sign pair, with its shared block fixed in one
upper group. Consider allowed raw states in which the shared block reads
one and the other four fixed blocks read zero. Each of the other two
upper groups then reads zero for either value of its remaining block.
An equal top is therefore witnessed whenever the two remaining blocks
of the shared block's group both read zero.

The reader tries a sufficient certificate before choosing any filling.
Three such allowed states with pairwise disjoint sets of ones on the unused
distinctions suffice. A three-place block can read one in at most one of
those states. The two fillers then leave at least one state with both
readings zero. This works for either sign placement and for any choice of
the other two fillers.

On all four rounds of the stored ROUTES history the reader also tests a
less restrictive certificate. It enumerates the structurally strict fillers
and asks whether two disjoint ones could read one between them on every
saved raw state of this fixed profile. An uncovered pair prompts a direct
raw-state query for both readings zero. Either the accumulated witnesses
cover every disjoint pair, a pair is shown to cover the entire profile, or
the 64-proposal limit leaves the profile test unresolved. The first
outcome excludes a six-unequal top for every admissible completion of
either placement. The other outcomes leave the existence of a binding
unresolved. The three-state certificate is also tested on a built sign
pair and on a fixed placement from the built binding control.
All 44,753 sign pairs admit the fixed profile. None met the stronger
three-state condition. The control with three disjoint states passes.
The less restrictive pair search covers every arbitrary completion of 10
of the 530 ROUTES placements.
This consists of four placements in round six, two in round eight and
four in round twelve. The test leaves the other 520 placements open under
this certificate. Those placements still contributed to the separate
two-completion pass in the table above. A direct loop independently checked
31,154,104 eligible disjoint filler pairs against the five certificate
families. [Independent pair check](actual_verify_counts.json)

## Replay

From the repository root, run the following command.

```bash
bash research/EVERY-TAKE-20261201-001/referee-R1/actual_replay.sh \
  research/EVERY-TAKE-20261201-001/referee-R1/crossing_stored_inventory.jsonl.gz
```

The lower input contains the ordered raw laws, strict bound triples and
references to archive occurrences. The audit reads the raw laws directly
even when the lower roster is used to choose a grouping. It reads the
earlier 39-law control as data and imports neither the study scripts nor
an earlier reader. The main count files are [the roster counts](actual_counts.json),
[the unrestricted raw check](actual_raw_counts.json), [the all-stage profile
check](actual_anchor_all.json) and [the ROUTES filler-pair
check](actual_anchor_routes.json).
