# One name that a set's word nearly fixes makes about half of the set's facts beyond four-name parts visible to four-name parts; how much a name explains follows how fully the set's word fixes it, and age and knots add a small, steady excess

The level-and-locality study's direction #1, picked by the coordinator, asked: once the oldest busy names' word is known, how much does a set of later names still hide? The set S is names 100 to 115 at 1,200 names. It was read on 16 fresh stored histories of the late-kinds study:
- law A, 8 (A_ followed by the history's seed);
- the walk law, 4 (W_);
- arm D, 2 (D_);
- the tree start, 2 (T_).

All are grown by these growers at 9/10 and not selected for holding the kind. Unheld, S's pairs see nothing on every history. Its facts beyond four-name parts (H₄) are 2.6 to 5.4 bits.

What a held word explains is read in the union form (the stand-in advisor's). E_m(B) = log₂|C_m(R)| − log₂|∪_b C_m(R(b))| is the bits of S's own refused words that m-name parts see once B's word is known. It cannot count facts that holding makes up. i is the bits B's word fixes in S. The measure has no direction: it does not say whether S reads the name or the name reads S (the referee).

Computed and exact, with every word of B read. Refereed: confirmed with fixes, every recomputed number exact. [Instrument](instrument.md) · [Analysis](analysis.json) · [Reader](explain.py) · [Referee](referee-R1/report.md)

## The pilot measure was dropped

Holding the word of any ten names sharing a knot with S left it hiding 0.04 to 0.29 of its unheld bits from its pairs, busy old or not. At ten names those sets fix about as much of S as each other. The mean also counts facts that holding makes up, which is explaining away: hidden(b) = H + i(b) − seen(b) exactly. So the frozen measure counts only S's own refused words ([instrument](instrument.md)).

## A bound (the stand-in advisor's lemma, checked by hand)

**The lemma.** For any set B of outside names, C_{m·|R_B|}(R) ⊆ ∪_b C_m(R(b)), so E_m(B) ≤ H_m − H_{m·|R_B|}.
- **Proof.** Take a word refused under every b, on parts T_b of m names. Any word of R agreeing with it on the union of the T_b would lie in some R(b), a contradiction.

**What follows for one held name:**
- One held name (|R_B| = 2) explains at most H_m − H_{2m}.
- A name that copies one name of S explains at most H₄ − H₅ beyond four-name parts.
- With one name held, E₂ = 0 is forced wherever H₂ = H₄, which is on 7 of the 16 histories.

## One name

**One name explains a large share of S's facts beyond four-name parts.**
- **The busiest name born before S** explains 0.26 to 0.74 of them, at least 0.30 on 15 of 16 (median 0.53). Its i is 0.84 to 1.00 bit: S's word nearly fixes it.
- **Above what a copy could explain.** On 12 of 16 histories it explains more than any name copying one name of S could. There its value depends on at least two names of S, and holding it brings facts six or more names wide down to four-name parts.
- **E₂ with one name held** is 0 on all but 2 of the 1,602 names scanned. Those two are A_7000002's name 18 and A_7000004's name 61, each at 0.19 bit (a share of 0.04); both hold a knot with two names of S.

**How much a name explains follows how fully S's word fixes it.**
- About 100 names were scanned per history: the 40 names sharing a knot with S that hold the most knots, 40 more such names drawn with equal weight, and 20 names drawn with equal weight from the rest.
- **The correlation with i.** Over the scanned names, the Spearman correlation of E₄ with i is 0.78 to 0.97 (median 0.94). Part of this is forced, since E is 0 when i is 0.
- **Nearly fixed names.** 243 names have i > 0.9 and explain a median 0.40; the other 1,359 explain 0.03.
  - 95% of the nearly fixed names are older than S, with a median of 50 knots, under the scan's mix.
  - 229 of 640 names among the 40 busiest per history are nearly fixed, against 13 of 640 equal-weight names sharing a knot with S and 0 of 320 farther names.
  - Under equal weight over all names outside S (the referee, on 2 histories), 20 of 25 and 22 of 24 nearly fixed names are old, though old names are 8% of all names.
- **At five names.** Thirteen nearly fixed names that explain little beyond four-name parts explain 0.48 to 0.69 beyond five-name parts. Over the nearly fixed names the median E₅ share is 0.74, against 0.40 for E₄ (the referee).

**Given i, knots and age add a small, steady excess.**
- **The partial Spearman correlations of E₄ given i:** with knots, −0.05 to 0.31 (median 0.15; at least 0.3 on 1 of 16); with age, older first, −0.04 to 0.42 (median 0.18).
- **Steady in sign.** Within bins of i, knots and age order E₄ positively on every history (median 0.23 each).
- **Larger at five names.** The partial of E₅ with age given i is at least 0.3 on 12 of 16.
- **Small in size.** i leaves only 4% to 12% of the rank variance, so these partials are 1% to 2% of the whole (the referee).
- **Examples:**
  - On A_7000004 the old name with fewest knots (name 92, 6 knots) explains 0.50, against 0.62 for the busiest.
  - On A_7000003 the busiest old name holds no knot with a name of S and still explains 0.61.
- **Ranking.** The busiest old name ranks first by E₄ on 6 of 16, in the top three on 12, and 13th and 14th on two. The top name is always old (names 1 to 42, with 49 to 310 knots).

**Deleting the name's knots counts something else.**
- **What D measures.** For the busiest old name, D₄ is the bits by which S's facts beyond four-name parts fall when its knots are deleted. It is a net count: deletion lets some of S's hidden words into R and also makes new hidden words. On 2 of 5 histories the referee read, deletion raised S's facts beyond five-name parts.
- **It follows the name's knots.** The D₄ share rises with how many knots the name holds (Spearman 0.80 over the 16 histories, 0.71 within law A). The E₄ share does not (−0.07).
- **No law contrast at matched knots.** The walk law's busiest names hold more knots (144 to 293, against 88 to 153 under law A), which gives the first draft's contrast between laws. At matched knots the laws agree: 0.50 and 0.49 at 153 and 144 knots.
- **How much survives deletion is unmeasured.** Whether what holding a name explains survives deleting its knots is not measured here. That needs the share of the words the hold explains that deletion lets back into R.

## Names added one at a time

The orders add names while B has at most 128 words:
- busy old reaches 9 to 14 names, since after its first three or four free names they constrain each other;
- every other order stops at 7 or 8.

Busy young and near young partly coincide: they share all their names on D_15000001.

**Median E₄ shares, frozen reads:**

| Order | At i = 1 bit | At i = 2 bits |
|---|---:|---:|
| Busy old | 0.54 (one or two names) | 0.80 |
| Quiet old | 0.19 | 0.58 to 0.60 |
| Busy young | 0.22 | 0.58 to 0.60 |
| Near young | 0.22 | 0.58 to 0.60 |
| Random | 0.09 | 0.53 |

Busy old exceeds near young by at least 0.15 on 12 of 16 histories at 1 bit. Busy old reaches 1 bit with names each nearly fixed, and the others with several partly fixed names. E is a union over B's words while i is a mean, so at matched i the order whose names are each fully fixed explains more. This is i's effect again, not age's (the stand-in advisor).

**E₂, what pairs see.** At each order's last point:

| Order | i at the last point | E₄ share | E₂ share |
|---|---|---|---|
| Busy old | 5.6 to 6.5 bits | 0.97 to 1.00 | 0.59 to 0.93 (median 0.82) |
| Other joined orders | 3.5 to 6.1 bits | 0.76 to 1.00 | 0 to 0.35 |
| Random | 1.4 to 3.4 bits | 0.03 to 0.85 | none |

The other joined orders have three exceptions at 8 names on E₂: near young on T_14000002 (0.72) and A_7000000 (0.37), and busy young on T_14000002 (0.49). This contrast compares unmatched i. At matched i, after the freeze, the contrast holds. Busy old's E₂ minus each other joined order's has a median of 0.13 at 3 bits (busy old higher on 14 of 16) and 0.25 to 0.31 at 4 bits (13 to 15 of 14 to 16). At matched names (7), busy old's median is 0.57 against 0 to 0.10 (higher on 16 of 16), at nearly equal i.

**Names chosen only by how fully S fixes them do as well** (the referee, after the freeze, on 2 histories). An order of the names S's word fixes most, from all names outside S, matches or beats busy old on E₂. The same order from young names, or from names with at most 20 knots, does better than the study's young orders. On T_14000002 it reaches busy old's level at 5 to 6 bits.

**So, the direction's question.**
- **Beyond four-name parts.** Once enough of the names S's word fixes most are held, S's own facts beyond four-name parts are all explained. This happens at about 6 bits fixed, where the four-name read nears 1 for any order.
- **Down to pairs.** The informative read is pairs. Holding the old names S fixes most brings about four fifths of S's facts down to its pairs. The young or quiet orders of the study bring much less, at matched bits or at matched names.
- **What decides it.** On the referee's two histories, names chosen by i alone do as well. The old busy names stand out as the names S's word fixes most fully, which is G18's oldest-names pattern read from the set's side.

## The frozen predictions (the stand-in advisor's, by hand before any exact E was read)

| # | Prediction | Result | Held |
|---|---|---|---|
| 1 | seen 0 for ≥ 85% of single names; every name with seen > 0 holds a knot with two names of S | 0.96; yes (71 names) | yes |
| 2 | busiest old E₄ share in 0.25–0.85 on ≥ 12, ≥ 0.30 on ≥ 11 | 16; 15 | yes |
| 3 | names with ≤ 10 knots at E₄ share ≤ 0.20 for ≥ 75% | 0.97 of 708 | yes |
| 4 | Spearman E₄ with i ≥ 0.5 on ≥ 11 | 16 | yes |
| 5 | partial Spearman E₄ with knots given i ≥ 0.3 on ≥ 10 | 1 | **no** |
| 6 | E₂ share < 0.05 at one and two names, every order, on ≥ 13 | 14 | yes |
| 7 | at the last point, busy old's E₂ ≥ 0.6 and random's < 0.15 (medians) | 0.82; 0 (at unmatched i) | yes |
| 8 | at i = 1, busy old's E₄ exceeds near young's by ≥ 0.15 on ≥ 9 | 12 | yes |

**Stop rule: mixed.**
- "Continue" needed prediction 5.
- "Stop" needed both partials below 0.15 on at least 10 of 16. Both are below 0.15 on 6.

The old busy names matter mostly as the names S's word fixes most fully, with a small excess for knots and age that is steady in sign.

**The referee's and the stand-in advisor's fixes, applied:**
- The title no longer claims a direction ("its reading of old names").
- E₂'s two exceptions are given, and E₂ = 0 is marked as forced on 7 histories.
- The excess is described as small but steady, and the five-name partials are added.
- The deletion reading now rests on knots, not the law, and drops "routes"; D is a net count.
- The last-point counts and exceptions are fixed, and matched-i and matched-name reads are added.
- The weighting of the pooled figures is named.
- "One-step" and "far" are replaced.

**Nonclaims.**
- One set per history, at 1,200 names.
- Correlations are over the scanned names under their mix.
- The matched reads beyond 2 bits, at 7 names, and by i alone were made after the freeze; the orders by i ran on 2 histories.
- "About half" may be close to what any single name can explain (H₄ − H₈), which is not read here.

**Scaffolds:**
- **Inherited:** the growers; 1,200 names; S; support bits with equal weight on words; parts up to five names.
- **Holding a word as the operation.**
- **The union form, with four names as the main width.** The five-name read changes the size of the excess, though not its sign.
- **i as the matching count, at the first crossing.**
- **The scanned names and the orders.**
- **The cap of 128 words.** It biases the last-point read only.
