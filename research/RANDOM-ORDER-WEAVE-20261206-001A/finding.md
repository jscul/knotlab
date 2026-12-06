# Half the uniform growth from one knot stops at eleven knots

Under uniform choice among legal payments, the enlarged 461-view law does not complete the endless six-regular weave almost surely. The first reachable finite dead end has eleven written knots, including the seed. Exactly half the probability from ABC stops there. The other half still has a legal move at eleven. The least-size claim comes from complete reachable populations at every smaller size. [Exact fronts and paid witness](bfs/ABC.json.gz) · [Independent literal enumeration](seed_audit.json.gz)

The complete population has one unlabelled roster at each size from one through ten and two at eleven. The independent incidence reader used all 461 donors and every physical payer, with exact ternary words computed directly. It recomputed the menus of 1,000 literal rosters and counted 768 paid histories to size eleven. Of these, 384 stop. These counts include alternate paying pairs that write the same knot. Giving one slot instead to each distinct written knot also sends half the probability to the first stop size.

## A fully paid minimum witness

From ABC, the following knots are written in order. A written third is fresh when first introduced. The old third H on AE had already appeared in AGH. The final payment is the added permission.

| Paying pair | Written knot | Number of legal payments before the write |
| --- | --- | ---: |
| AB | ABD | 3 |
| AC | ACE | 4 |
| BD | BDF | 2 |
| AD | ADG | 2 |
| AG | AGH | 1 |
| AE | AEH | 2 |
| EH | EHI | 1 |
| BF | BFJ | 4 |
| FJ | FJK | 1 |
| DF | DFL | 2 |

This exact payer and third sequence has probability 1/768. Its literal written sequence has probability 1/384 under either weighting. The difference occurs at AEH. Both AE and AH can pay for that same knot, and they fill the payment menu at that stage. The final roster has 12 distinct names, of which only one has a closed six-link. Every one of its 11 singly held pairs lacks an inherited donor and fails the added (3,3) condition. Its development is injective and its ternary projections pass. The complete menu therefore certifies a finite dead end. [Literal audit, raw names and all final payers](seed_audit.json.gz)

## Four previously reopened starts

| Starting roster | Complete unrestricted layers, in additional births | Classes by layer | First terminal in that search |
| --- | --- | --- | --- |
| BE alternative at 78 | 0–6 | 1, 15, 94, 319, 635, 750, 507 | +6, with 18 terminal classes and mass 64/675 |
| AD alternative at 78 | 0–6 | 1, 15, 94, 319, 635, 750, 507 | +6, with 18 terminal classes and mass 64/675 |
| Top-first alternative at 280 | 0–2 | 1, 36, 599 | None in complete layers |
| Right-first alternative at 284 | 0–2 | 1, 18, 309 | None in complete layers |

Each larger branch hit its class cap while forming the third additional layer. The receipts retain 2,048 child classes and distinguish the processed 4,104 of 18,336 payments from the 280-knot route and 4,656 of 9,492 payments from the 284-knot route. Those child subsets were not scored as complete layers. The separate lower-bound proof and paid witnesses establish exact unrestricted minima of +14 at both larger starts. The two smaller searches each scanned 2,321 parents and accounted for 10,492 paid edges. No complete breadth-first result is claimed at +64 for the archived starts. [All breadth-first receipts](summary.json.gz) · [Separate lower bounds](../RANDOM-ORDER-WEAVE-20261206-001/referee/cover.json) · [Separate fully paid upper witnesses](../RANDOM-ORDER-WEAVE-20261206-001/referee/witnesses.json)

## Seeded uniform tails

| Starting roster | Eight terminal lengths, grouped by additional births | Still live at +64 / +65 / +384 |
| --- | --- | --- |
| ABC | 10 × 6, 13 × 2 | 0 / 0 / 0 |
| BE at 78 | 6 × 1, 7 × 5, 8 × 2 | 0 / 0 / 0 |
| AD at 78 | 7 × 3, 8 × 4, 9 × 1 | 0 / 0 / 0 |
| Top-first at 280 | 15 × 1, 16 × 3, 17 × 2, 18 × 1, 19 × 1 | 0 / 0 / 0 |
| Right-first at 284 | 16 × 2, 17 × 3, 18 × 2, 19 × 1 | 0 / 0 / 0 |

Each entry of the form “births × count” counts tapes stopping at that length. All 40 prescribed unconditional tapes ended at exact empty menus before +64. The separately conditioned 65-knot reference start made seven further legal writes and stopped at 72 knots. Its full physical opening from ABC and its odds are recorded. No archived live +64 prefix was exposed by the bounded searches or the sampled paths, so no additional conditioned tail was enrolled there. The 41 tape replays checked 484 selected writes and 1,823 final payers. The sampling counts describe these tapes. The exact probability from ABC at size eleven supplies the almost-sure obstruction. [Sample and opening receipts](summary.json.gz) · [Conditioned reference tape](tails/reference65-0.json.gz)

## Reproduction and limits

Run the following from the repository root. The first two commands can save new receipts without replacing the issued files. The final two independently recompute the seed check and regenerate the aggregate. The largest breadth-first run took 18.2 seconds, the largest tape took 0.48 seconds, and the independent seed check took 3.9 seconds. All runs stayed within the registered caps. The software draws uniformly from the entire physical menu, ordered by written knot then unordered payer. Each seed is the big-endian integer of its frozen SHA-256 label. Symmetry changes the number of representatives and leaves every paying choice in the probability calculation.

```sh
.venv/bin/python -B research/RANDOM-ORDER-WEAVE-20261206-001A/search.py bfs --start ABC --out /tmp/random-weave-abc.json.gz
.venv/bin/python -B research/RANDOM-ORDER-WEAVE-20261206-001A/search.py tail --start ABC --replicate 0 --out /tmp/random-weave-abc-0.json.gz
.venv/bin/python -B research/RANDOM-ORDER-WEAVE-20261206-001A/audit_seed.py
.venv/bin/python -B research/RANDOM-ORDER-WEAVE-20261206-001A/finish.py
```

| Scope | Verdict | Why |
| --- | --- | --- |
| Uniform growth from ABC | **Status:** Successful | The complete minimum carries positive exact probability. |
| Local direction — sufficiency of this law | Retire as a guarantee | Half the mass has already stopped at eleven. |
| Broader exploration — order and physical reading | Known alternatives | The separate receiver study has its own intervention. |
| G1 Space from a law | Obstruction learned | The natural uniform payment scaffold has an early finite stop. |

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- |
| 1 | Separate receiver study | 2/3 — material | 3/3 — bounded | Check a second physical use against all earlier paid orders → fixed limit or verified use | Alternative · deferred |
| 2 | Relate the process to absorption in a Markov chain | 1/3 — explanatory | 3/3 — exact | Sum the two physical child weights of the ten-knot class → first absorption mass | Alternative · deferred |

**STOP.** The exact finite stop settles this law's probability-one question. The probability of eventual completion remains open. In the language of Markov chains, the complete empty menu is absorbing. Counting arrows by paying pair carries the law's weights into the two child classes and gives the exact absorbed mass without sampling.

**Corrections:** None.

**Goals:** G1 Space from a law.

**Assumptions:** Uniform physical payments, the 461-view donor language and the single (3,3) permission.

**Scaffolds:** The draw weighting, the independent seeds, and the bounded archive and reference starts. A development is a diagnostic and supplies no eligibility test.
