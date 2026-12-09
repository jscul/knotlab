# A gate-passing stage on 12 names gives four names a full parity class, and the pair law can grow it; none exists on 11 names or fewer

**A stage of 21 not-all-equal knots on 12 names passes the archived gate and gives the four names {0, 1, 2, 3} exactly the even words. Every part is free, and the pair law can grow it one write at a time from a single knot.** A four-name implied knot (constrained as a whole, every part free) missing four pairs is a full parity class. On this stage names 0 and 3 are equal exactly when names 1 and 2 are. It is the first full parity class on four names the gate is known to accept.
- **Smaller stages are ruled out.** No gate-passing stage on 10 names or fewer holds either class: the frozen series decided this exactly. The referee's independent encoding adds none on 11 names for either class, and none on 12 for the odd class.
- **Found by the referee, replicated here.** The stage was found by the referee's encoding at 12 names. We replicated it:
  - the archived reader accepts it, and a full reading of all 220 three-name sets finds no wrong words;
  - it misses exactly the 8 odd words on {0, 1, 2, 3}, with every part free;
  - {0, 1, 2, 3} is its only four-name full class;
  - the listed order holds a held pair at every write, every prefix passes the gate, and our order search finds an order too.
- **It fixes one parity and no other.** Over its 66 allowed states, the only forced exclusive-or of any set of names is x0 ⊕ x1 ⊕ x2 ⊕ x3.
- **A smaller form.** Without the knot (3, 4, 6) it is still faithful, still holds the even class with every part free, and keeps its order: 20 knots, 10 of them old writes. The advisor found this by hand, and it is checked here.
- **What it is not.** It is a stage found by search, not one grown by sampling. It can be grown under the law with positive chance, but how often law A or the walk law would grow it is unread. No stored history fixes a parity (the whole-stage check on 24 histories).

Computed. [Instrument](instrument.md) · [Encoding](parity_sat.py) · [Frozen cells](out/) · [Replication](even12_replication.json) · [Referee](referee-R1/report.md)

**The stage, in a grown order.** (0,3,10), (0,3,11), (0,8,11), (0,8,9), (0,9,10), (2,9,10), (1,2,9), (1,2,7), (1,6,9), (1,6,11), (1,7,11), (2,5,7), (2,5,10), (3,4,10), (3,4,6), (3,4,7), (3,7,11), (4,5,7), (4,5,10), (6,8,9), (6,8,11).
- It uses all 12 names, has no knot inside {0, 1, 2, 3}, and has 66 allowed states of 4,096.
- In the grown order, 9 writes bring a fresh name and 11 have an old third.
- **The advisor's even pair rule holds.** Names 7 and 9 each hold the pair (1, 2), names 10 and 11 each hold (0, 3), and no other outside name holds a pair of the four.

**By size.**

| n | Odd class | Even class | Decided by |
|---:|---|---|---|
| 5 to 8 | none | none | the frozen series (under 0.1 s); the referee's search with no SAT solver |
| 9 | none | none | the frozen series (5.9 s, 8.9 s); the referee with three solvers, checked proofs |
| 10 | none | none | the frozen series (634 s, 1,042 s); the referee, checked proofs |
| 11 | none | none | the referee's encoding, two solvers (the frozen cells timed out at the hour) |
| 12 | none | **found** | the referee's encoding (odd by two solvers); the even stage replicated here |

- **Why "none" covers every stage.** Any four names can be named {0, 1, 2, 3}. Names in no knot add nothing. The class itself rules out a knot inside the four.
- **The two encodings agree** wherever both decided (5 to 10 names). The referee's numbers of stages for the known classes match its search with no SAT solver exactly.
- **What the 11- and 12-name decisions rest on.** They use the referee's symmetry clauses, which are sound by argument and by a closure check at 6 to 8 names. The referee's proof certificates were checked by its own checker, for 8 to 10 names; no certificate exists for 11 or 12, nor for the frozen run.
- **The stop.** The frozen 11-name cells stopped at the hour; their timestamps show timeouts, not failures.

**Controls.**
- **The three-matchings class** is found at 5 names (its only stage there), faithful, with a grown order.
- **B394's (0, 2) table** has no stage on 7 names or fewer and 6,432 on 8 names, 3,552 of them growable (the referee's count). The one stage our solver returned happened to have no grown order.
- **The advisor's 22-name construction** holds the odd class but fails the gate on three triples.

**The advisor's frozen predictions** (rescored with the referee's runs).

| Prediction | Credence | Outcome |
|---|---:|---|
| Three-matchings control found at 5 names | 0.97 | holds |
| No odd stage on 7 names or fewer, no even on 6 or fewer | 0.97 | holds (odd: none on 12 or fewer; even: none on 11 or fewer) |
| This search finds an odd stage / an even stage | 0.05 / 0.06 | the frozen search found neither; it stopped at 11 names on the hour cap |
| Either class exists on 12 names or fewer | 0.17 | holds (even, 12 names) |
| The search decides 9 names / 10 names within the hour | 0.55 / 0.25 | both hold |
| A found stage breaks none of the three rules; has an order | 0.95; 0.50 | both hold for the 12-name stage |
| A faithful full class exists at some size | 0.80 | holds |
| A reachable full class within 30 names | 0.25 | holds (reachable at cadence one from a single start knot) |

**Not shown.**
- **How often the laws grow it.** Neither the chance under law A or the walk law, nor whether it is attachable in the sense of the walk-law recurrence result.
- **Other 12-name stages.** They were not counted.
- **An odd class beyond 12 names.**

**Cost.** The frozen series took under 30 minutes up to 10 names, and each 11-name cell an hour. The referee's runs took under 20 minutes each.
