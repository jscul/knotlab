# Do newborns keep producing the kind?

**Question.** A fresh birth writes the knot (p, q, n) with n a new name. Its only constraint on n is that n is not equal to both p and q. So on a set S = O + {n} it removes exactly the words (o, c) for which every allowed state with O = o has p = c and q = c, and it removes no word on old names. Write f(O, p, q) for these words, read from the words on O + {p, q} alone ([newborns.py](newborns.py)).

The newborn's missed words are therefore the common part of the facts on O + {p} and O + {q}, with n in the parent's place and its value flipped (the advisor's lemma). The newborn names, on O, the event that its parents go together.

The strengthening study found one route to the kind not reducible to strengthening: a kind at 150 names whose first change is a newborn's birth ([strengthening](../STRENGTHEN-20261209-001/decision.md), direction 1). This study asks:
- how many kinds begin at a newborn's birth, under both laws;
- what the newborn named: a copy of a parent's fact, a twin of an older kind, or a first naming;
- whether a pair that made a kind through one newborn makes one through later newborns on it, at the rate the law offers newborns;
- whether newborns begin kinds at a steady rate per fresh birth as a history grows, against old writes per old write.

**A standing offer.** A kind S has a standing offer at its name x on the held pair (p, q) when the knot (p, q, x) is held and S's words equal f(S − x, p, q), with x in the new name's place. The next newborn n' on (p, q) then makes S − x + {n'} a kind in one write: a twin, the same fact with one name replaced.

## Forced cells (derivations, used as code checks)

- **The birth's effect is f.** At every newborn's birth read here, words(O + {n}) = f(O, p, q) at the stage before.
- **A newborn kind's first change is its newborn's birth.** Before n's birth, O is a part of the kind, so it is free at every stage (the strengthening study's forced cell), and n is free. So S is free, the first change holds n, and n's first knot is its birth.
- **With neither parent in S, O + {p, q} is never an implied knot before the birth.** If o forces p = q = c, then o forces q = c on O + {q}, a constrained part. Indeed both O + {p} and O + {q} are constrained. With one parent in S, O + {q} can be one.
- **A one-write newborn kind is stored on its parents at the birth,** and both O + {p} and O + {q} miss its eight words with the parent's value flipped, so each is that kind (a parent copy) or has a constrained part (the advisor).
- **A standing offer is exact and cannot break while S is a kind.** words(S) ⊆ f(S − x, p, q) for every follower x, and f only shrinks; a twin has S's 24 words (the advisor).
- **The gate's only refusal of a newborn.** `growth.Held.bad_fan` refuses a fresh offer on (p, q) exactly when p and q are followers of one held pair: a co-follower pair. No other clause can fire on a new name, and the whole-stage reading is skipped for a fresh birth. Knots are never removed, so the refusal is permanent.
  - On a faithful stage a refused pair's followers lie inside every pair it shares as followers (the advisor's lemma, checked on every stage's end), so a pair with three or more followers is never refused.

## The almost-sure statement (both laws)

Both laws draw a uniform held pair at each raw draw and then, with chance 1/10, the next fresh name as the third. The walk law changes only the old third. Take a held pair (p, q) on a history that never stalls.
- At each raw draw, the chance of a fresh offer on (p, q) is 1/(10 P), where P is the number of held pairs. P is at most three times the number of knots, which is at most one more than the births.
- These chances sum to infinity over any infinite run of births (a harmonic series). By Lévy's extension of the Borel–Cantelli lemma, fresh offers on (p, q) come infinitely often almost surely.
- Each such offer is accepted unless (p, q) is by then a co-follower pair.

So, almost surely, every held pair either becomes a co-follower pair or receives infinitely many newborns.

**The compensator.** Given that a draw is an accepted fresh offer, its pair is uniform over the A pairs the gate admits a newborn on. So the sum of 1/A over a stretch's fresh births, while the pair is admitted, is the newborn count's compensator: realized minus compensator is a martingale, and totals over many pairs are testable. It grows only like the logarithm of the births.

**The corollary is a race.** A standing offer makes twins at the rate its pair receives newborns, and it breaks when its kind ends. At the strengthening study's recorded ending rates (about 0.18 law A and 0.30 walk per e-fold of births, against about 0.21 and 0.31 newborns per admitted pair; the advisor's arithmetic), an offer yields about one twin before it breaks. So "infinitely many twins" is likely a null event, and a stretch of about half an e-fold cannot separate "newborns keep producing at the law's rate" from "they stop". This study therefore states production as rates against the compensator and as a trend per fresh birth, not as counts.

## Part 1: the kinds at 150 names begun by a newborn (the rate sample, both laws)

Every kind at 150 names on the rate sample's holding histories (146 law A, 41 walk law) whose first change is a newborn's birth (361 and 38). For each one, regrown to 650 births:
- its newborn, paying pair, and how many names of the kind the birth knot holds;
- the words on O + {p, q} just before the birth, and whether that set was an implied knot;
- O + {p} and O + {q} just before the birth (a parent copy when one is a kind);
- a follower twin (S − n + z a kind just before, for a follower z of the pair);
- a weak twin (an earlier newborn on the same pair named the same relation on O: f unchanged between the two births);
- the words after the birth, and the check against f;
- whether later writes to the 150-name read hold the newborn;
- whether S is still f(O, p, q) at the 150-name read and at 650 births (a standing offer at its newborn);
- every later newborn n' on (p, q) to 650 births: O + {n'} at its birth and at 650 births, with the check against f; and the pair's compensator from the birth to 650 births.

For every kind at 150 names, whatever its route: is it still a kind with its first-change write deleted (does the kind need its first change)?

## Part 2: standing offers at 150 names and at 650 births (every kind)

Every kind (at 150 names, then at 650 births), every name x of it, and every held pair (p, q) with (p, q, x) held. This gives (kind, name, pair) triples:
- whether S = f(S − x, p, q) (a standing offer), and whether the gate refuses newborns on the pair;
- for each open offer at 150 names, the pair's compensator to 650 births, the newborns that came, and each twin read at its birth and at 650 births (counted once per set), and whether S was still a kind just before;
- the open offer pairs per admitted pair at 150 names and at 650 births (the twin yield per fresh birth is open offers over A).

Also recorded: the held pairs and the admitted pairs at both stages, and the compensator per admitted pair from 100 to 150 names and from 150 names to 650 births.

## Part 3: the kinds new by 650 births

On each holding history, every kind at 650 births, read by `read_kind_fast`. It is the rate study's reader with:
- an early exit (stop reading a candidate's words once more than 24 are allowed);
- a vectorized candidate search;
- a grade that needs no pin: exactly 24 words, every part free, two conditions. On five names with the global flip that is the kind and nothing else; its pin and class are then read from its words. So a kind first met as another pair's candidate is not lost (the original's recorded skip rule).

Every kind not in the 150-name read is traced from the single knot (the strengthening study's trajectory). A kind made by the 150-name read is counted as a miss of that read, not as new. The rest are classed by their first change:
- (a1) a newborn's birth that made the kind in one write, as a follower twin;
- (a2) the same, as a parent copy;
- (b) the same, as a first naming;
- (c1) a newborn's birth finished by later writes, as a weak twin of an earlier newborn;
- (c2) other kinds begun at a newborn's birth;
- (d) an old write.

Also recorded: whether later writes hold the newborn; whether the kind survives deleting its first-change write; the groups of kinds made by one write; and the kinds at 150 names that are not kinds at 650 births, read directly to confirm they ended.

**The comparison (the advisor's).** First-change events (history, first change), counting a group once, of kinds made within 130 births of their first change, in two windows: W1 = (b100, b150] and W2 = (b150, 520], where bN is the birth that brings the Nth name. For each window, the events begun at a newborn per fresh birth, and the events begun by an old write per old write. Kinds made and ended inside the gap between reads are missed in both windows.

## Part 4: the scaffold arm (another chance, no selection)

The rate sample's growers draw an old third with chance 9/10, a scaffold, and its histories are selected for holding the kind at 150 names. The arm grows 16 histories each from seeds 7,100,000 onward, without selection, to 650 births:
- law A at chance 8/10;
- law A at 9/10;
- the walk law at 9/10.

On each one that does not stall, every kind at 650 births is read by the same census and traced. It is classed by its first change, and by whether it survives deleting that write. If the share begun at a newborn moves with the chance or with the selection, the newborn result is about the scaffold, not the model.

## Seen before the freeze (law-A histories 7,000,207, 7,000,203 and 7,000,249; walk law 8,000,005 and 8,000,040)

The first reader's outputs on these histories, which the advisor read, are in [pilot](pilot/); the frozen reader adds the parts after the advisor's check.


- **Part 1:**
  - 24 newborn kinds, from 12 newborns on 9 paying pairs. Every check against f held.
  - With one name of the kind in the birth knot (20 kinds), O + {p, q} was never an implied knot. With two (4 kinds), three were (28 words, three conditions).
  - After the birth: 13 at 30 words, 9 at 28, 2 kinds. Of the 22 finished later, 21 had a later write holding the newborn.
  - Only the two kinds made in one write on 7,000,207 were still f(O, p, q) at 150 names; they share the pair (5, 35).
  - Eleven later newborns landed on the paying pairs, against about 2.8 by the compensator (the advisor's estimate). At birth they gave 28 or 30 words except one twin (birth 367). By 650 births six of the eleven sets were kinds, finished by later writes; four of those were already kinds at 150 names.
- **Part 2:**
  - 3 open standing offers, all on 7,000,207's pair (5, 35); none refused.
  - Of 8,346 (kind, name, pair) triples examined, 1,837 (22%) have a pair the gate refuses newborns.
  - 92% of held pairs admit a newborn at 150 names and 95% at 650 births.
  - The compensator per admitted pair from 150 names to 650 births is 0.10 (law A) and 0.18 (walk law).
  - None came on the open offer's pair (0.097 expected).
- **Part 3 (before the pin-free grade):**
  - Law A: 68 kinds at 150 names, 110 at 650 births, none ended.
  - Of the 42 new kinds, 36 began with an old write and 6 at a newborn's birth. None was made in one write, and none was a twin.
  - 39 of the 42 began before the 150-name read (the advisor's count), which is why the window comparison uses first-change events.
  - New kinds come in groups made by one write: 10 at birth 599 on 7,000,203.
  - The walk law had one new kind, begun by an old write.
- **From the stored trajectories (no run):** among kinds at 150 names, the share begun at a newborn's birth, by when the kind was made:
  - law A: 37% by 70 names (67 kinds), 28% from 70 to 100 (236), 28% from 100 to 150 (956);
  - walk law: 2 of 3, 6 of 8, then 23% (129).
- **Speed:** with the early exit and the vectorized search (before the pin-free grade), the census reader found the same kinds and the same other candidates as the original at 400 and 650 births on 7,000,207 (4 and 15 kinds). It took 13 s against 39 s, and 79 s against 381 s.

## Frozen predictions

Weighting: the rate sample (these growers at 9/10 from the single knot, on the 146 law-A and 41 walk-law histories holding the kind at 150 names). The advisor's (Opus 5.5 standing in for Fable 5.2):

| Prediction | Range | Credence |
|---|---|---|
| Part 1 rows 361 / 38; every birth equals f; no implied knot with neither parent in S | forced | 0.99 |
| One-write kinds 7 / 0; stored on parents at 150 at least 7 | — | 0.95 |
| Stored on parents at 150, law A; at 650 within 3 of that | 7–15 | 0.75 |
| A parent in S: law A / walk | 8–35% / 5–45% | 0.7 / 0.6 |
| With a parent in S, O + {q} an implied knot | at least 50% | 0.6 |
| After the birth, law A: 30 words / 28 words | 45–75% / 20–45% | 0.65 each |
| A later write holds the newborn (multi-write kinds), law A | at least 80% | 0.7 |
| Newborn kinds still kinds at 650, law A | 315–352 | 0.75 |
| Later newborns on paying pairs over their compensator | 0.7–2.0 | 0.65 |
| Admitted share of held pairs, law A: at 150 / at 650 | 88–95% / 91–97% | 0.8 |
| Admitted share, walk: at 150 / at 650 | 82–93% / 85–95% | 0.7 |
| Refused triples: law A / walk | 12–35% / at most 12% | 0.7 |
| Compensator per admitted pair, 150 names to 650 births: law A / walk | 0.09–0.115 / 0.15–0.21 | 0.85 / 0.8 |
| Kinds with an open offer at 150: law A / walk | 7–30 / 0–2 | 0.7 / 0.85 |
| Distinct open pairs, law A; their summed compensator | 2–10; 0.15–1.2 | 0.75 |
| Realized newborns on open pairs within the Poisson 95% band of the compensator | — | 0.85 |
| Twins (distinct sets): 0–6 / none | — | 0.9 / 0.55 |
| Kinds at 150 ended by 650: 101–104 / 23, none a defect | — | 0.85 |
| Kinds the 150 read missed (made by then) | 0–3 | 0.85 |
| New kinds per history: law A / walk | 6–20 / 0.3–4 | 0.7 |
| New law-A kinds begun before the 150-name read | at least 70% | 0.75 |
| Share of new law-A kinds begun at a newborn: below 28% / in 7–25% | — | 0.8 / 0.7 |
| Same share by first-change events, below the base computed the same way | — | 0.65 |
| Walk law: share of new kinds begun at a newborn in 0–35%; below 23% | — | 0.65; 0.55 |
| One-write new kinds, law A: 0–25 sets / walk: none | — | 0.8 / 0.85 |
| Route (c): a later write holds the newborn | at least 70% | 0.7 |

Added by the thread for the parts designed after the advisor's check (my credences, not the advisor's):

| Prediction | Credence |
|---|---|
| Of the 7 one-write law-A kinds, at least 5 are parent copies or follower twins, not first namings | 0.6 |
| Open offer pairs per admitted pair, law A: lower at 650 births than at 150 names | 0.6 |
| Window comparison, law A: events begun at a newborn per fresh birth lower in W2 than W1, and events begun by an old write per old write not lower | 0.55 |
| Deleting the first-change write leaves the kind on under 10% of kinds, both routes | 0.7 |
| Arm: share of kinds at 650 begun at a newborn within 10 points between law A at 8/10 and 9/10 | 0.6 |
| Arm: at least 60% of kinds at 650 begun by an old write, every arm with at least 20 kinds | 0.7 |

## Decision

Per law: the share of kinds begun at a newborn's birth, and what the newborns named (parent copies, twins, first namings); the realized newborns and twins against the compensator; the trend of open offers per admitted pair; and the window comparison of first-change events. Say plainly whether newborns keep producing the kind at the law's rate (newborn-begun events per fresh birth steady, twins at the compensator) or only begin a share of kinds that old writes finish. A "never" is unverified until refereed.

**Compute.** About 150 to 230 seconds a history, mostly the census at 650 births: 187 histories and 48 arm histories on 10 processes, each capped at 8 GB, while another study holds most of the machine. About an hour and a quarter; the arm is cut to 16 histories each to keep it near an hour.
