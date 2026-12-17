[advisor · models used: claude-fable-5-2 · refused edits: 0 · cost $8.57 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

**Status.** By hand from the files cited; I ran nothing. "(record)" marks what I checked in the record. Everything else, and every "always" or "never", is `unverified`.

## A. Ranking

| Rank | Direction | Payoff | Concr. | First step → stop | Goal |
|---|---|---|---|---|---|
| 1 | **The count that keeps the links.** Count each full allowed state once (living and spent names) and take pair counts between living names | 2 | 3 | From `cnt` in `bench/order.py`, C(x,y) = Σ cnt(w)·(−1)^(w_x+w_y) in the seven states, against B → stop if a number differs, or if two histories with different links share a pair-count matrix | G1 (A97), G16 |
| 2 | **What the links compose into**: the rings of a closed two-fold weave, in place of rings through every rule | 1 | 3 | List those rings for every block at 20–28 names, then replay (1,2),(3,9),(10,15),(11,16),(4,27),(33,21) → stop at a block of six or fewer rules with no such weave | G1, G2 |
| 3 | **A table-only law that keeps its links** | 2 | 2 | On the links of draws 3 and 4, vary the rule over the 512 sets of allowed weights: which supports differ under every renaming, and which of those rules still grow → none: park | G1, G19 |
| 4 | Leftovers of this study, as one: C2's rerun, the merged junction, witness ranks at blocks of six | 1 | 3 | C2 | G1 |
| 5 | Referee of BEYOND-EIGHT `proof.md` 14–35 (carried) | 1 | 3 | Side job | all |

**Why 1.** A rule is satisfied by an odd word or a constant one. So a full allowed state is a set S of constant rules, each linked piece of S at one value, with every other rule odd. Counting directly, for R rules each with a living name:

Z = 2^(5R+2) · Σ_S 2^(−7|S| + e(S) + c(S))

Here e counts the links inside S and c its linked pieces. One payment gives 4,226 both by this and by direct count.

- For living names of two different rules, agreements minus disagreements is the same sum over the S that hold both rules in one piece.
- A constant rule costs seven bits and a link inside S returns one, so the count falls about 64-fold per link.
- That is a ruler along the history's links, read from allowed states with no listing and no history record.
- Counting each living word once cannot give it, since draws 3 and 4 share a table.

Payoff is 2, not 3: this is a reader's count, and the law never performs it.

**Your five points.**

- **More than a cyclic order.** In the table, no: its junctions form a tree, and cyclic orders at a tree's junctions compose into one cyclic order of the living names (literature: a plane tree has one face). In the links, yes: a block of k rules has 2(k−1) links, so a closed two-fold weave of the literature's sphere kind on it has k rings, one more per payment. By hand, every block of six or fewer rules has one; the first that might not has seven (direction 2's history, legality unchecked). The law cannot prefer such blocks.
- **A reading by the law.** None, ever, under this law. (record) `COMBINE-AGAIN-20261215-001/words.py` 152–171: legality, price and next table are functions of the missing table. So draws 3 and 4 have the same futures under their renaming, by induction. Direction 3 is the only route.
- **Two hubs, three spokes.** These are three rules joined only to the same two. A ring through all five would need six hub ends and has four. Rows 9 and 10 of `order24.jsonl` still carry exactly one two-fold weave, as do the two-ring rows 16 and 20 (four rules joined all six ways, one link divided). Rows 13 and 17 carry several. Rings through every rule are the wrong generalisation past four.
- **Merged junction.** Its seed keeps one living name. There the sign term of the referee's four-term form returns and my closed form fails. Compute its pair counts in direction 1.
- **Four-state model.** It is the calculus; the object is the count. For pair counts three modes suffice (odd, constant 0, constant 1), with no negative weights.

## B. Predictions to freeze (rank 1)

1. C(x,y) depends only on the rules of x and y.
2. Totals of full allowed states:
   - 4,464,786 in (1,2),(3,4),(9,15), (1,2),(9,10),(3,15) and draw 4;
   - 4,463,762 in (1,2),(3,9),(4,15), (1,2),(3,9),(10,15) and draw 3;
   - 4,463,778 in (1,2),(3,9),(4,10).
3. Pair values, linked | unlinked, in the same three kinds:
   - 2146, 2146, 1074, 1074 | 66, 82;
   - 2146, 1122, 1106, 1090, 1074 | 50;
   - 2178, 1106 four times | 34.
   
   So linked means at least 1024 and doubled at least 2048.
4. The ring's pairing has the least sum of C in the first two kinds (148 against 3220 twice; 1172 against 3220 and 2196). In the doubled-chord state the three sums tie at 2212.
5. Counting each allowed living word once, draws 3 and 4 give equal pair counts under the renaming.
6. At 24 and 28 names, where every rule keeps two living names, linked means C ≥ 2^(5R−10) and doubled C ≥ 2^(5R−9).

What a referee presses first:

- **Which weighting.** Each full setting once. PAIR-FORECAST and COMMON-SETTING appear to count each word once (from the goals text and a search; neither opened).
- **Is it only the record read back?** The links are the history's; the count needs the spent names summed.
- **Known mathematics.** Two kinds of constant rule that cannot be linked is the literature's Widom–Rowlinson model (recalled, not opened).
- **The thresholds.** My bound for dense blocks is rough.
- **Rules with one living name.**

## C. Checks against `order.md`

1. **79–80, "two rules joined to every other".** (record) Fails at rows 9 and 10 of `bench/order24.jsonl`. Row 9 has links 01 01 02 02 04 13 23 34: hubs 0 and 3 are not linked. Rows 13 and 17 fit.
2. **100–102, "ranks 2, 4, 2".** (record) `referee-R1/pfvalues.py` 42–43 relists the names for each pairing, so these are three tables.
   - In one listing, with each branch's names together, the values are [|U| even]·Π x_i(U_i): rank two at all three pairings.
   - Relisting for 02|13 multiplies by (−1)^(|U_1|·|U_2|), which gives the four.
   - So the second bit is exactly the relisting sign. Rerun with one order.
3. **55–56, "a function of the links crossing the pairing".** (record) `referee-R1/report.md` 83–84 has (1,1,2,2) at 10 or 8 by the links inside. Say "of the multigraph and the division".
4. **69 and 111.** (record) `pick24.py` 28 keys on the whole state's links; `pick24.jsonl` sums to 103. Write "24 standing for 103 of 180".
5. **50.** It can be stronger: no later payment separates ring from chord (second point above).
6. **Agreement.** (record) The 20-name table agrees with `order20.jsonl`; the 9 and 15 blocks and their ring counts agree with `order24.jsonl`.

Nothing here bears on SAT, factoring or cryptography. I added one consultation entry and one standing fact to the hivemind, both `unverified`.
