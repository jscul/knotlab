# What does a fact turn into as the structure grows?

**Question.** The knot, the five-name kind and the three-condition form are one family: a set allowing every word except those where k independent parity conditions all hold (k = 2, 2, 3). A further condition makes a weaker fact ([layer at scale](../LAYER-SCALE-20261209-001/decision.md)). Allowed words only shrink as knots are written, so a set can only strengthen. Does a weaker native fact become a stronger one as a history grows (fewer conditions), how often, under which law? Is the strengthening led by the weaker fact, or only by more knots landing on the same names? And is it more than the known single-write effect (one write taking a four-name set from 16 words to 12; the 16-to-12 study)?

**A set's trajectory** ([trajectory](trajectory.py)) is the list of births at which its allowed words shrink, found by bisection on prefixes of its history. For each change it records:
- the state after it: the allowed words; whether the set is an implied knot (every part with one name fewer free); and, when the missed words are where k independent parity conditions all hold, that k;
- the words that write removed, and how many names of the set its knot holds.

Every change is one write.

## Forced cells (the advisor's derivations, used as code checks)

- **A kind never passes through a constrained part.** A part free at 150 names was free at every earlier birth.
- **The weaker states are word counts.** With the global flip, two or four missed words are always affine, and six never are. So 30 words is always k = 4, 28 always k = 3, and 26 never has a k. "Through weaker implied knots" is exactly "not made in one write".
- **No writing knot holds three names of a kind.**
- **A kind's eight missed words are maximal.** Every later change constrains a four-name part.
- **The single-write mechanism is general.** A write removes a word exactly when that word already forced the knot's three names equal. Every step is the 16-to-12 study's mechanism in general form.

So the informative questions are the ones that can fail:
- (i) the share of kinds made in one write from a free set;
- (ii) whether the set together with the writing knot's names was itself an implied knot just before the write, so that a fact strengthens by shedding a name and a condition;
- (iii) shared causes: at 150 names, deleting each writing knot and seeing which missed words return;
- (iv) forward rates from each word count, against the shares independence would give. From 30 words, 10 of 15 further losses would keep every part free; from 28, 6 of 14; from 26, 3 of 13; for the six-name form, 12 of 28 (the advisor's counts).

## Part 1: what each kind was before it was a kind

Every five-name set of the kind at 150 names on the rate sample's growing histories (146 law A, 41 walk law; 1,259 and 140 sets) is traced from the single knot to 650 births. Per law:
- how many kinds formed in one write from a free set;
- how many passed only through weaker implied knots (for example k = 4, missing one complementary pair, then k = 3);
- how many passed through a state with a constrained part;
- the words lost per write, and whether the writing knot holds names of the set;
- what the kinds became after 150 names;
- (ii), (iii), and whether each writing knot is a fresh birth;
- the kind's word counts at the rate study's reads, against its stored counts (an independent check of both readers).

## Part 2: forward from the three-condition form, with a matched control

Every six-name set of the three-condition form found at 150 names by the layer census (84 law A, 5 walk law) is traced from 150 names to 650 births. At the end, each of its five-name parts is read: does a part reach the kind's 24 words or fewer?

**The matched control,** per set: the same set with one free name (in the parity, in neither pin) replaced by a name of the stage with the same number of knots at 150 names and absent from the set (seeded). It is traced the same way, and its five-name parts are read at the end. Does the weaker fact tighten more often than a set of matched exposure? The advisor warns this control is not a non-fact, and that the form already carries half of a kind's missed words.

**The one knot away.** For pins (a, b) and (a, c), writing the knot (a, b, c) makes a kind on five of the six names in most sign cases (the advisor). Is it admitted by the gate at 150 names, and is it written by 650 births?

## Part 3: does the weaker fact lead to the stronger? (case-control)

On each history, 3,000 five-name sets drawn (seeded) from names below 40 are read at the 100-name stage: their state (free, an implied knot with its condition count, or other) and their exposure (knots on their names, in bands of 20). Every kind at 150 names lying wholly on names below 40 is read at the same stage.

The rate at which a set in a given state at 100 names is a kind at 150 names is (kinds in that state) / (the sampled share in that state × all five-name sets of names below 40), per exposure band. The advisor's warning: with equal independent chances per pair, the ratios to free are about 12, 190 and 3,100 at p = 2% from 30, 28 and 26 words, so a large ratio is what independence alone gives; it is reported as a description, not as evidence that the weaker fact leads. The sampled free and implied-knot sets are also read again at 150 names, for (iv).

## Seen before the freeze (timing on law-A history 7,000,002)

- **Part 1:** all nine kinds formed through weaker implied knots, one write at a time. Each write removed 2 or 4 words, and the typical path was free, then k = 4 (one complementary pair missing), then k = 3, then sometimes a non-affine 26-word implied knot, then the kind. Some writing knots hold no name of the set.
- **Part 2:** of six three-condition sets, three changed by 650 births (to 54 words, two with a part constrained), and no five-name part reached 24. Controls changed as often.
- **Part 3:** among the sampled five-name sets at 100 names, about 20% are k = 4 implied knots and about 4% are k = 3. Read again at 150 names, of the 30-word sets that lost words, 50 of 135 stayed implied knots (37%, against 67% for independence).
- **The added readings (same history):** the set with the writing knot's names was never an implied knot just before a write; deleting a writing knot at 150 names sometimes returns more words than its own loss (a cause shared with a later step) and sometimes none (another knot also causes it); the six sets' pin triple (0, 60, 108) is refused by the gate at 150 names and never written; the kinds' word counts at the rate study's reads equal the stored ones.

## Frozen predictions (the advisor's)

Weighting: the rate sample (these growers at 9/10; the holding histories).

| Prediction | Credence |
|---|---:|
| Through a constrained part: 0, both laws | 0.99 |
| One write from free, law A: 0.5–8% of 1,259 / under 10% / at least one | 0.65 / 0.9 / 0.9 |
| One write from free, walk law: at most 8 of 140 / none | 0.75 / 0.3 |
| Through weaker implied knots only, law A: at least 92% | 0.8 |
| Words lost per write, law A: 2 on 68–86% of writes; 4 on 12–28% | 0.7 each |
| 6 or 8 words on under 5% of writes | 0.8 |
| Writes per kind, law A mean 3.0–3.6; the two laws' means within 0.4 | 0.75 / 0.65 |
| Writing knot holds no name of the set on 20–40% of writes; two names on 22–42% | 0.7 each |
| First state after free is 30 words on 45–70% of law-A kinds | 0.65 |
| 3–12% of law-A kinds changed by 650 births; at least 90% of first changes leave 22 words | 0.7 / 0.8 |
| Free numerator in Part 3: law A empty / 1 to 8; walk law 1 to 4 | 0.2 / 0.65; 0.8 |
| Law-A rates ordered free < 30 < 28 < 26 words | 0.85 |
| Rate ratio 28:30 words between 2 and 12; 26:28 between 15 and 200 | 0.7 / 0.65 |
| Ratio 30 words:free above 5, or the free cell empty | 0.85 |
| Under 1 in 200 of the 26-word implied knots at 100 names is a kind at 150 (law A); under 1 in 1,000 | 0.8 / 0.5 |
| A 30-word set loses a further pair by 150 more often than a free set of its band loses its first | 0.8 |
| From 30 words, the first further loss keeps every part free on under 67% | 0.7 |
| Part 2, law A: 35–70% of sets changed; controls within 15 points; sets above controls | 0.7 / 0.65 / 0.45 |
| A five-name part at 24 or fewer: any law-A set / the walk law's five | 0.2 / 0.05 |
| Any set becomes a six-name two-condition implied knot | 0.05 |
| Any of the pin triples written by 650 births; if written, the part reads 24 or fewer | 0.07 / 0.97 |

## Decision

Per law: the share of kinds formed through weaker facts; the case-control rates by state and exposure; the forward rates against the control. Say plainly whether each strengthening step is a single write adding one or two complementary pairs of missed words (the known single-write mechanism) and what, if anything, is more. A "never" is unverified until refereed.

**Compute.** About 3 seconds a history for Parts 1 and 2 and 7 for Part 3: a few minutes on 12 processes, each capped at 8 GB.
