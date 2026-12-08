# Referee report R1: WEAVE-PAID-SEARCH-20261208-001

*Saved by the study's thread from the referee's final message (a background Claude Opus subagent at extra-high effort;
the harness refused its own write of this file), unchanged in substance. Its code and outputs are in this folder (`ref_lib.py`,
`bfs.py`, `orders.py`, `controls.py`, `identity.py`, `rows32.py`, `compare.py`, `totals.py`, `roles_check.py`,
`pattern_and_menu.py`, `credits_check.py`, `distinct_rows.py`, `reader_orders.py` and their JSON). Allowed patterns use
pysat's glucose4 (the study used cadical195). The study's code ran only as a black box in three places:
`same_payer_replay.sources()` (to extract the archived tapes), `accretion.Growth.offered_knots` (compared with its own
menu), and the frozen reader `search.Growing` / `search.grade_candidate` along orders it enumerated. Every run was capped at
8 GB and four processes and finished in under 30 minutes.*

## Verdict: confirmed with fixes

The study's answer holds: no close inside one six-name stretch is a paid depth-two join within the reach. The five
conditions are necessary for a close that `search.grade_candidate` would grade paid; recomputed with the referee's own
not-all-equal tables they match the stored data exactly; the search visits every legal A454 continuation in the reach up to
renaming; the controls reproduce. Several stated numbers are wrong, and one claim of coverage was not true as made: the 32
rows are 2 distinct (stage, close) pairs, not 14; the "1,764 legal orders" were 882 distinct orders out of 6,210 (the order
enumerator fixes which knot births each name, the defect of the logged Narrowing); all 6,210 read with the frozen reader
credit the last close at no depth and pay none, so the verdict stands. The table's "and E'" column omits C' (2,036, not
2,084, at ten births); counts per kept stage overstate distinct closes three- to fifteenfold.

## Claim 1 — necessity: upheld, no counterexample

Read `grade_candidate`, `readout.four_to_three`, `transfer_fixed_original`, `same_original` and `closings_snapshot.Census`.
With x the complete original a check produces and π its restriction to the stretch: the base names only originals and the
upper knots only stretch names and new names (all 70,590 stored survivor knots checked), so "before ∧ x satisfiable" is
"the base allows x and the upper knots have a state at π".

- **0** (three upper-born names, two earlier closes): `paid` needs `per_operand` for both operands, so an earlier credited
  closing with each operand as free name; credited free names are upper-born (reader condition 4); one free name per
  closing, so two closings. Uses: upper-born free name.
- **A**: `four_to_three` needs one complete original where, with f = s, the operands take all four values before t;
  reduces to π; the after part holds by itself; reversing every name makes s = 0 suffice. Uses nothing of the reader.
- **B**: the credited word is (S, f = s); the sibling needs x ⊇ S with before ∧ x ∧ (S, f = s) and after ∧ x ∧ (S, f = ¬s),
  so f takes both values at π; supports are sound one-step forcings (originals through lower knots, which x satisfies; a
  fresh name through its birth knot; a credited free name through its closing), so every upper state at π has p = q = s.
  Uses: soundness.
- **C'**: the cut omits the credited closing holding the operand and needs one x with the word allowed before and with
  that knot omitted and t written; soundness gives p = q = s on every before-state at π; C' allows any upper knot holding
  the operand, weaker, so order-free. Uses: soundness.
- **D**: p's support uses only `sp.up` and the stretch values of x, so `sp.up` forces p = s at π and the rest (⊇ `sq.up`)
  forces q = s; forcing grows with knots; the B pattern is the same x. Uses: soundness, recorded upper knots, line 207.
- **E'**: non-nested readings give a letter ℓ in `sp.S` not in `sq.S`; prime makes (S − ℓ, f = s) allowed after t; there
  `sq.S` still forces q = s, so t forces p = ¬s; at that state's original every before-state has q = s and one has p = ¬s,
  f = s; likewise exchanged. Uses: soundness, non-nested readings, prime words.

All are functions of the stage, so free of the order and the support book. Empirical probe (`credits_check.py`): 480 legal
orders of eight survivor stages read with the frozen reader; all 520 credited closings (depth one) meet E' and meet D with
B's sibling part replaced by "the word is allowed before"; no violation. Not captured (acceptable, the conditions are only
necessary): the reader's 2^d lower causes, that each operand's closing must itself be credited, and the reader's forward
derivation along births.

## Claim 2 — the exact computation: confirmed

Own tables (different state indexing) and solver. Stretches 0 and 11 of sample 0 to nine births: per-depth A, B, AB, ABC,
ABE equal the stored tallies at depths 6 to 9; allowed-pattern counts match on all 137 stretches. All 32 rows meeting D and
E' (`rows32.py`): the free names meeting all five equal `separate2.json`. D and E' agree on every survivor of the three full
runs of claim 4 (137 + 78 + 40 rows). No stored continuation or close names an original outside its stretch.

## Claim 3 — completeness: confirmed

Two enumerations: an own A454 menu with a true canonical form (colour refinement on new names, then every tie order), and
the study's order and merging key re-implemented. On stretches 0 and 11 to eight births and 22 to nine they give the same
distinct stages at every number of births (`stage_sets.json`); the study's merging loses nothing; kept counts reproduce
`states_at_depth`. Distinct stages at eight births: 76,937 and 77,342 against 110,254 and 111,986 kept. The own menu equals
`Growth.offered_knots` restricted to the stretch on all 6,505 kept stages of up to five births on stretches 0, 11, 22.

## Claim 4 — counts: reproduced, with a mislabelled column and understated duplication

Per-stretch tallies equal the stored files: sample 0 stretch 0 at ten births 71,718 / 71,718 / 2,431 / 117 / 117 / 0;
stretch 22: 81,616 / 81,616 / 6,259 / 68 / 68 / 68, D 8, D∧E' 8; sample 1 stretch 0 at nine: 11,439 / 11,439 / 922 / 40 /
40 / 0; identical survivor lists. Totals from `exact2/*.json` (`totals.py`) equal `analysis.json`. The `ABE` tally counts
A, B and E' with one free name without C': at ten births on sample 0 it is 2,084; with A, B, C' and E' it is 2,036 (the 48
failing C' all meet E'); at nine births they agree (270; samples 1 and 2: 180, 270). Duplication at ten births: stretch 0,
71,718 candidates per kept key against 19,624 distinct up to renaming (3.7×); stretch 22, 81,616 against 26,587 (3.1×);
stages at nine births on stretch 0, 454,537 kept against 294,944 distinct. Rows against distinct (stage, close) pairs, also
merging overlapping stretches (`distinct_rows.py`): A, B, C' 7,275 → 606 (50 / 462 on sample 0 at nine / ten births; 48 and
46 on samples 1 and 2); and D 112 → 10; and D and E' 32 → 2.

## Claim 5 — controls: reproduced

Archived paid joins (47: close (49,52,53); 139: (141,144,145)) meet A, B, C', D, E' with their own free name (53, 145); the
partners meet A only. Planted credits (15/100 free 101; 10/200 free 201): the credited free name meets B, C', D, E' and
fails A; the other partner likewise; the centre meets A only.

## Claim 6 — the reader on the 32: the verdict holds; "every legal order" was not every legal order

`grade_survivors.legal_orders` lets a new name be born only by its birth knot in the kept representative, and which knot
births a name is not a function of the stage. The referee's re-implementation of that rule reproduces the per-row counts
(1,764 in all); its own enumeration (`orders.py`) lets any knot birth a name. The 32 rows are 2 stages, one per family, each
kept eight times per stretch and seen from two overlapping stretches; each stage has 3,105 legal orders ending with the
close; the study read 441 distinct orders of each, each twice. All 6,210 read with the frozen reader
(`reader_orders.json`): the last close is never credited at any depth and none is paid; the wider book (cap 48, six-letter
originals) on six orders per stage likewise. In 2,880 of the 3,105 orders of each stage the reader has no candidate reading
(no two supports agreeing on one bit with separate, non-nested readings); in the rest every candidate word fails "not lost"
and a few "not prime"; in 2,575 orders fewer than two earlier closings are credited at all. The refusal comes from the
reader's form of credit (forward along births, through credited closings), not its book: a condition the exact test does
not capture, since D uses forcing over the whole stage.

## Claim 7 — the intuition: holds, and is a theorem for every A454 stage

`identity.py`: states = 2 × choices on 11 A454 stages of 20 to 100 names (samples 0, 1, 2, 5, 7, 9) and on the 60-name base
with a 32-row continuation and close (65 names). It fails on a ring of six knots (names − pairs + knots = 0), which A454
never makes: 20 states against 2 × 18. Reason: a state picks one agreeing pair per knot; a choice labels every held pair
agreeing or differing, two differing per knot; such a labelling comes from exactly two states when every closed run of
pairs is accounted for by knots (in the literature's terms the first cohomology mod 2 vanishes); A454 stages satisfy this
(names − pairs + knots = 1 with one selvage cycle, as `accretion.audit` asserts). "Perfect matchings of the graph of knots
and their shared pairs" is imprecise: a knot whose agreeing pair is held once is unmatched, so these are perfect matchings
only after each once-held pair gets its own extra end.

## Claim 8 — overclaims and words

- "14 distinct stages" (decision, finding, corrections entry): 2.
- "in any of their 1,764 legal orders": 882 distinct of 6,210; the conclusion survives the full reading.
- "free of the reader's order and support book" and "necessary": correct for the five conditions; the last step on the 32
  is order-free only after the full reading.
- "none within this reach": holds, given necessity, completeness and the full reading.
- "first at nine/ten births": holds on the bases run; "separate prime readings at ten" was seen on sample 0 only, and
  "needs at least ten births in one stretch" holds only on the three 60-name bases searched.
- "the two operands are almost always forced through each other (7,263 of 7,275)" is the rough ancestry count; the exact D
  count is 7,163 of 7,275 rows failing D (596 of 606 distinct).
- "counts per kept stage (some stages kept twice)" understates (claim 4).
- Words: "edge" for the bound of the reach appears five times; use "bound". "planar" and "vertices" occur only as the
  literature's, marked.

## Fixes

1. "14 distinct stages" → "2 distinct stages (each kept eight times per stretch, on two overlapping stretches per family)"
   in `decision.md`, `finding.md` and the corrections entry.
2. "any of their 1,764 legal orders" → "all 6,210 legal orders of the two stages (3,105 each; the study's enumerator read
   882 distinct orders, fixing each name's birth knot; the referee read the rest)"; log as a correction, Not a block, with
   the existing Narrowing's lesson; fix `grade_survivors.legal_orders`'s docstring; the first version's "3,416 legal orders"
   of 18 survivors has the same gap (immaterial, E' refuses all 18).
3. The finding's table: head the column "A, B and E'" or give 270 / 2,036 for A, B, C' and E'.
4. State the duplication (about 3–4× at ten births) and the distinct survivor counts 606, 10, 2.
5. Use the exact D count (7,163 of 7,275; 596 of 606) for "forced through each other".
6. Limit "needs at least ten births" and "separate prime readings at ten" to the bases searched (sample 0 for ten births).
7. State the identity as holding on every A454 stage, for the reason in claim 7, and fix the matching wording.
8. "edge" → "bound" in five places.

## Not checked

The reader-graded search at seven births and the partial reversed-order runs; `control.json`, `ancestry.py` and the
first-version `exact/` files; stretches other than 0, 11, 22 of sample 0 and 0 of sample 1 by an own search (others:
stored totals only); D on survivors outside those runs and the 32 rows; the wider book beyond six orders per stage;
sufficiency of the conditions; anything beyond the reach.
