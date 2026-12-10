# Where does a fixed set's hidden information level off, and is it local?

**Question.** The emergent-rate study found that a fixed set of 16 names with no knot among it hides more from its parts at every doubling of the stage, but by less each time ([emergent rate](../EMERGENT-RATE-20261210-001/decision.md)). The owner asked for two of its directions:
- **#1.** What makes each doubling add less, and where does the set level off?
- **#3.** Is hidden information local in bond distance (the link from G6 to G1)?

Both parts read the late-kinds study's 72 stored histories (law A 32, walk law 16, arm D 12, tree start 12), grown by these growers at 9/10 and not selected for holding the kind.

A set's bits are monotone and bounded, so every set converges (the stand-in advisor). The questions are what drives the shrinking gains and what level the sets approach.

## Part A: why each doubling adds less

**A1, one grid** ([levels.py](levels.py), part a1; [analyze_ll.py](analyze_ll.py)). Fixed sets of 16 names start at names 75 and 150, read here, and at names 100 and 300, read by the emergent-rate study. All four are read at 150, 300, 600 and 1,200 names, with the exact split by part size. For each doubling, each set has a gain and the bits it held at the start (its starting bits). Two effects are separated (the advisor's design):
- **The set's own filling.** Within one doubling (one stage), the Spearman correlation of gain with starting bits, per history. A negative correlation means a set that already hides more gains less.
- **The stage.** Names 100 to 115's gain at the last doubling, divided by the previous doubling's gain interpolated at the same starting bits (linear between that doubling's sets). This is per history, with a bootstrap over histories. Below 1 means the stage hides less per doubling as it grows, at equal starting bits.
- **The matched-age gains** (ratio of age 2 to 4, and 4 to 8) are reported as drafted. They mix both effects: on A_0 the drafted verdict flips with the ratio chosen.

The tree start's sets from 75 and 150 lie in its 203-name start tree, so they have no birth and are left out.

**A2, the writes at which words stop** (parts a2 and a2b). Each word the set takes at the first read is followed to the 1,200-name read. The birth at which it stops being allowed is found by bisection on prefixes, with one solver and each knot guarded by its own literal. A word's end needs many knots; the history's order books it at the write at which it stops.
- **Sets read:** names 100 to 115 from 300 to 1,200 names (a2), and names 150 to 165 from 600 to 1,200 (a2b). The second set holds about as many bits at 600 as the first at 300, so it separates stage from starting bits.
- **Every old write in between** is listed with whether it holds a name of the set, its oldest name, its bond distance from the set just before it, and how many of the set's words stop there.
- **Per half (each doubling):**
  - the old writes;
  - the share at which some word stops;
  - the bits each such write takes, log₂ of the words before over after in birth order, which add exactly to the gain;
  - the share of the bits carried by the top 5 writes;
  - each flag among all old writes (the base rate) against the writes at which words stop, by count and by bits.
- **Forced, checked:** no fresh birth stops a word (the newborn lemma), and every count of words stopped is even (the global flip).

**Stop rule (A).**
- If the stage ratio's interval lies below 0.85 at the last doubling, record that the stage hides less per doubling as it grows.
- If the within-doubling correlation is negative on at least two thirds of histories, record that a set's own filling slows it too.
- If neither holds, the cause is not separated at these sizes.

## Part B: locality in bond distance

Two names are one step apart when they share a knot.

**B1** ([locality.py](locality.py)). For every relation the late-kinds study found under a held pin at 600 and 1,200 names, take one member set: its least-name member when that is a kind, else its first kind set. Its summed bond distance is compared with 20 matched sets, keeping the same pin and replacing the other three names:
- **band-matched:** a uniform name of the same birth band;
- **degree-matched:** a name of that band with about as many knots, within a quarter.

The result is the share of matched sets lying farther apart than the relation's own set, averaged per history (0.5 means no locality), over relations with both kinds of match.

**B2.** For the first 16 names and names 100 to 115 at 600 and 1,200 names, the bits the set hides when every knot whose names all lie farther than r steps from it is deleted. Recorded:
- the least r keeping the set's words, against the radius at which no knot is deleted;
- the radius-1 deletion against 5 random deletions of as many knots;
- the bits with every knot on a name below 10 deleted, against 5 random deletions of as many knots.

**Stop rule (B).**
- If every set lies within 3 steps of the whole stage, bond distance has about two usable steps on these growers (their step balls grow exponentially, G1's wall). The verdict is then "not testable as a distance".
- The deletion controls are reported as the test that keeps its power there: near knots against random knots, and first names against random knots.

## Seen before the freeze (law A, A_0)

- **A1.** Within each doubling, a set that already hides more gains less (Spearman −1 at both doublings read). Names 100 to 115's last gain is 0.91 times the previous doubling's gain at the same starting bits. The matched-age gains from ratio 2 to 4 were 2.27, 1.33 and 0.95 bits for sets born at 75, 150 and 300, but 0.66 and 0.88 from ratio 4 to 8.
- **A2, names 100 to 115.**

  | | Old writes | Stopping a word | Bits per such write (mean) | Top 5 carry |
  |---|---:|---:|---:|---:|
  | 300→600 | 508 | 11.8% | 0.0166 | 43% |
  | 600→1,200 | 926 | 8.5% | 0.0091 | 39% |

  - **A set name:** writes holding one were 9.8% and 6.3% of old writes, against 20% and 14% of the stopping writes (37% and 14% of the bits).
  - **A name below 10:** 8.1% and 5.1% of old writes, against 10% and 4% of the stopping writes.
  - None of the 139 stopping writes held both.
  - No fresh birth stopped a word.
- **A2b, names 150 to 165, 600→1,200.** 41 and 53 stopping writes in the two halves, gaining 0.30 and 0.57 bits.
- **B1 at 1,200 names.** Band-matched sets were farther than the relation's own on 0.60 of draws, and degree-matched on 0.57.
- **B2.** The eccentricity is 3, and the least radius equals the radius keeping every knot (2).
  - For names 100 to 115 at 1,200, radius 1 keeps 77% of the knots and 75% of the bits. A random deletion of as many knots keeps 12% of the bits.
  - Deleting the knots on names below 10 (11% of knots) keeps 14% of the bits, against 43% for a random deletion of as many.
- **Timing.** About 50 seconds a history in all.

## Frozen predictions

The advisor's (Opus 5.5 standing in for Fable 5.2), written before the reworked pilot was read, under these growers at 9/10 on the 72 histories (per-history medians unless the code pools).

**A1, law A**

| Quantity | Predicted | Credence |
|---|---|---:|
| Matched gain from 75, 150→300 | 1.6–2.4 | 0.7 |
| Matched gain from 150, 300→600 | 1.1–1.7 | 0.7 |
| Matched gain from 300, 600→1,200 | 0.85–1.1 | 0.85 |
| Matched ratio 150 over 75 | 0.55–0.8 | 0.7 |
| Matched ratio 300 over 150 | 0.6–0.85 | 0.65 |
| The drafted matched-age rule fires (both ratios at most 0.75) | | 0.5 |
| Matched gain ratio from 4 to 8, set from 150 over set from 75 | 0.85–1.35 | 0.6 |
| Within 600→1,200, gain falls with starting bits | on at least 24 of 32 | 0.7 |
| Stage ratio at matched starting bits, last doubling | 0.75–0.95 | 0.6 |

- **Walk law matched ratios:** 0.65–1.0 and 0.5–0.85 (0.55 each).
- **Arm D matched ratios:** 0.6–0.85 and 0.6–0.9 (0.55).

**A2, law A, names 100 to 115**

| Quantity | 300→600 | 600→1,200 | Credence |
|---|---|---|---:|
| Stopping writes | 35–80 | 45–110 | 0.7 |
| Words stopped | 3,500–7,000 | 1,200–2,600 | 0.65 |
| Share holding a set name | 12–25% | 8–20% | 0.7 |
| Share holding a name below 10 | 4–14% | 2–10% | 0.7 |

- The share of old writes stopping a word falls from the first doubling to the second (0.85).
- Bits per stopping write, second over first: 0.4–0.75 (0.7).
- Writes holding both a set name and a name below 10: under 3% (0.85).
- The top 5 writes carry at least 30% of a doubling's bits (0.75).
- No fresh birth stops a word (0.99, forced).
- Set names are enriched at least 1.5-fold over their base rate in both doublings (0.55).
- Names below 10 are at or below their base rate in the second doubling (0.6).

**B, law A**
- Band-matched sets farther than the relation's own: 0.60–0.80 at both sizes (0.65). The other rules 0.55–0.80 each (0.55). Degree-matched: 0.45–0.65 (0.55).
- Eccentricity 3 for names 100 to 115 on all 32 law-A histories at both sizes (0.75); some walk-law history at 4 (0.4).
- The least radius equals the radius keeping every knot (2) on at least 28 of 32 law-A histories at 1,200 names (0.75).
- Share of knots kept at radius 1 (median): 0.78–0.92 at 600 names and 0.70–0.85 at 1,200 (0.7). Share of bits kept at radius 1: 0.6–0.85 (0.6).
- For the first 16 names at radius 1: at least 0.9 / 0.85 of knots and 0.99 of bits (0.7 / 0.8).

## Decision

**Part A:** whether the shrinking gains come from the stage, from a set's own filling, or both; and the writes at which words stop, against their base rates.

**Part B:** whether bond distance can carry locality on these growers, and what the deletion controls show.

A "never" is unverified until refereed.

**Compute.** About 50 seconds a history: 72 histories, 4 jobs each, on 8 processes, about 10 minutes.
