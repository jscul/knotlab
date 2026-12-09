# Legal writes carry a knot's fact onto six fresh names, which then form an implied knot of the parity kind: the same fact, on three pairs that share no name, not a new law

**A knot K = (u1, u2, u3), read from a fourth name r, is a fact about three distinctions: the distinctions of the pairs (u1, r), (u2, r) and (u3, r) are not all equal. Three copies of a four-name parity stage, laid on those three pairs, write that fact onto six fresh names.** The six names miss exactly the 16 words whose three copied distinctions are all equal, and every five-name part is free, so they form an implied knot of the parity kind. Every write passes the archived gate on the whole stage, with at most one fresh name, and pays a held pair. An implied knot is a set the stage constrains as a whole with every part free.

**So the form reappears on fresh names, but the content is K's own.** A copy can only repeat the base. The six names allow exactly the words whose distinctions some state of the base gives, so they lose whatever K + r loses. In an image (the advisor's): a dictionary, not a second law. Refereed, confirmed with fixes; the referee reproduced all 736 runs with its own code. [Instrument](instrument.md) · [Analysis](analysis.json) · [Lift](lift.py) · [Bases](bases.py) · [Control](control2.json) · [Referee](referee-R1/report.md)

## What was run

**The bases.** Each base is a prefix of a stored history holding a written knot K and a name r with every (ui, r) held, r free of K (the four names miss exactly K's four words).
- **Earliest prefixes of four histories:** law A seed 0 at its 59th knot (30 names) and seed 2 at its 87th; walk law seed 1 at its 127th and seed 3 at its 321st.
- **At 300 births:** three (K, r) drawn with seed 1 from the 11 valid ones on law A seed 0 and the 7 on seed 2, and the one valid on walk law seed 1. Walk law seed 3 has none at 300 births.
- So 11 bases. Walk law seed 1's two bases carry the same (K, r) = ((1, 12, 22), 13).

**The lift.** On every base, all 16 parity stages (6 up to relabelling), each through both of its held pairs of the four names, laid three times: on (ui, r) ("seen" from r), and separately on K's own three pairs ("own").

| Mode | Runs | Grew write by write | As derived | Not grown |
|---|---:|---:|---|---|
| Seen from r | 352 | 288 (9 bases) | 288: 16 words missing, all-equal distinctions, every part free, 3 forced parities | 64 (2 bases): refused at a copy's first write, on the first pair failing the incidence test |
| K's own pairs | 352 | 352 (11 bases) | 352: 24 allowed words (distinctions of weight two), 3 forced parities; every five-name part misses 8, so no implied knot | none |
| Control, frozen | 32 | 0 | — | all refused at the first write: the control base fails the incidence test on (1, 0) and (3, 0) |
| Control, after the run | 6 (referee: 32) | all | nothing missing, every part free | — |

The nine bases that grew in seen mode carry eight distinct (K, r) on seven distinct stages. The incidence test: no pair of other names is knotted with both names of the pair the copy enters on.

## Why it comes out this way (derived, and checked by the runs)

The referee derived both halves by hand for any faithful base. The 736 runs check the derivations rather than discover them.
- **(a) The first write is refused exactly when the incidence test fails.** On a faithful stage, writing (y, z, w) with w fresh on a held pair (y, z) keeps the stage faithful unless some pair (a, b) has both (a, b, y) and (a, b, z) written. Then a = b forces y = z = ¬a, which forces w = a, and (a, b, w) loses its words with a = b ≠ w. Otherwise nothing is lost. The referee also compared the test with the gate on all 2,478 held pairs of the seven base stages: they agree on every one.
- **(b) The rest of a copy then passes,** by the two-name lemma of the almost-sure join study ("Combining two faithful rosters along a pair"), because every stored order is attachable and copies laid earlier never touch a later copy's pair.
- **(c) The far words follow by projection.** Each copy carries exactly the eight even words on its four names and meets the rest of the stage only at its entrance pair. So the six far names allow exactly the words whose distinctions some state of the base gives on K + r. The base filter (K + r missing exactly K's four words) fixes the count at 16.

**What this says about the model.** The archived gate admits such a lift write by write wherever the incidence test passes. That is a property of the gate on any faithful base, not of the 16 stages, the entrances or the bases chosen. The copies themselves are laid by a written writing step on pairs chosen by hand (scaffold [A482](../../docs/ASSUMPTIONS.md#a482--lay-the-knot-lifts-copies-by-hand-on-chosen-pairs)). Under A347 the reading taken is that the lifted stage is a sample with a legal growth: each write is admitted by the gate and pays a held pair. Nothing here shows that law A or the walk law would offer these writes, or grow such a stage unprompted.

## With K deleted

In seen mode, deleting K leaves the six far names full on five bases. On the other four they still miss 8 words, all four law A bases: seed 0 at 59 births and its 300-birth draw 2, and seed 2's 300-birth draws 0 and 1. On each of these, the base without K is faithful and K + r without K misses exactly 0000 and 1111: it is itself a four-name implied knot ("not all four equal"), and K narrows it. The far names copy that second cause, as the derivation says. None of the three walk-law bases shows this.

In own mode the six names are never full: with K deleted they still miss 32 words on the ten bases whose stage stays faithful without K. On one law-A base (seed 2 at 300 births, draw 2, K = (11, 12, 13)) K is implied by the rest of the base. Only own-mode runs grew there, so no seen-mode count depends on it.

## The advisor's predictions, frozen before the run

| Prediction | Credence | Outcome |
|---|---:|---|
| Every grown seen run is exact | 0.97 | holds (288 of 288) |
| A run grows exactly when the incidence test passes; failures at a copy's first write | 0.97 | holds on all 736 runs; a theorem for these copies (derivation (a)) |
| Every base grows, seen mode | 0.80 | fails (2 of 11 refused) |
| Every base grows, own mode | 0.70 | holds (11 of 11) |
| Own mode on every grown run: 24 words, weight two, three parities | 0.95 | holds (352 of 352) |
| K deleted leaves the six names full wherever the stage stays faithful (seen mode) | 0.90 | fails: 4 of 9 bases miss 8 words, and their stage without K stays faithful |
| An earliest base on all four histories | 0.85 | known before the freeze (the timing check) |

The advisor's consultation before the freeze made three more predictions, which the frozen table dropped ([hivemind](../../docs/ADVISOR_HIVEMIND.md)):
- the frozen control refused at a copy's first write (0.95): holds, all 32 at write 0. The same consultation warned that `bases.py` does not screen the incidence test, so this failure was foreseen and not fixed before the freeze;
- own mode, every five-name part missing 8 (0.95): holds, 352 of 352;
- the kinds label (0.95): not run.

The post-run control was chosen after the run, with an incidence filter added: three names that are not a knot, (2, 9, 46), each tied to r = 0 and free of it, on law A seed 0 at 300 births. The six far names miss nothing on all 32 stage-entrance runs (the referee's rerun; the study ran 6).

## Scaffolds and what was varied

- **Which stage** (16, 6 up to relabelling), **which entrance** (two) and **which base** (two laws, four histories, earliest or at 300 births): the result does not change, as the derivation says it cannot.
- **Which pairs:** seen from r gives the implied knot; K's own pairs give a 24-word set with a forced six-name parity, not an implied knot.
- **The copies laid by hand** (A482): not varied. Its replacement by the model is a count of lifts the laws grow unprompted.

## Not shown

- **A second level.** Laying copies again on the far pairs carries the same fact once more. A second level with every part free would need a set of this family with no knot behind it.
- **How often the laws would grow such a stage by themselves.**
- **A grown base on 10 names or fewer.** The smallest base used has 30 names.
- **The lift's kind natively.** It misses eight pairs of words. None of the kinds study's 8,167 six-name implied knots misses more than five (the advisor's count, checked by the thread on `KINDS-UP-20261208-001/implied_knots.json`), so the kind was not seen natively there.

**Cost.** About a minute on 12 cores for all 736 runs; the referee's rerun took four minutes on two cores.
