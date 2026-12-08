# Is a depth-two join ever ready at one write? Pre-registration

Epic `READY-DEPTH-TWO-20261208-001` (`ONE-HISTORY-DEPTH-20261207-001#1`, with the useful part of #4; goals G18, G17),
2026-12-08. Frozen before the checkpoint run; a pilot on law A seed 2 (an earlier version of the test) was seen. The
canonical K1–K3 test is unchanged.

## The question

The one-history census found depth one only, with little power: the reader's listable depth-two parts were dead readings
from the start, and depth-two opportunities were few. This study asks the question directly at single writes. At fixed
checkpoints of a history read against its first W names, which writes could the law make right now that would join two
live depth-one parts into a depth-two closing? If there are none, depth two is *unpayable* for this kind of part; if
there are some but the law's chance of drawing one is small, it is *unoffered*; if the tape actually made one and the
reader did not credit it, it is *unread*.

## In standard terms

A random not-all-equal 3-system grown under a whole-stage gate, with its first W variables as inputs. Two earlier
constraints each force a variable from a small set of inputs (a depth-one part). Count the constraints the process could
add next that force a third variable from the union of the two input sets, with the union a minimal (prime) blocked
pattern on a full panel, each part needing its own two input constraints, and that the gate admits; weight each by the
process's one-step proposal probability.

## Prior work in the program

- `ONE-HISTORY-DEPTH-20261207-001` — the census this follows: depth one only in 80 cases; its referee's reader-free search
  (claim 3) joined the actual readings of closings on one tape and found none at depth two to width 3W.
- `RUNNING-CLOSINGS-20261207-001` — the reader (A464) and its planted second closings.
- `SUBSTITUTE-UPPER-THIRDS-20261206-001`, `RANDOM-UPPER-JOIN-20261206-001` — the archived depth-two and depth-three joins,
  the A461 clock and the 1/n price of a named old third.

## Settled by construction (stated, not tested)

- One sign suffices: reversing every name maps allowed states to allowed states, so a write is ready at sign 0 exactly
  when it is at sign 1 (the advisor's correction of the pilot, which counted every ready write twice).
- A third g that is a base name cannot give depth two under the reader's rule (it is a depth-0 operand), and words whose
  prime sub-words use only one part's letters are one part's reading, not a join.

## The test (probe.py)

At a stage (base lower plus the births so far), parts are the reader's credited closings so far (census of the whole tape,
`parts/`), each with its output, its reading (the lost word's measured letters, forcing the output) and its two lower
causes; only parts whose reading still has a state count. For two parts P, Q:

1. separate: different outputs, disjoint lower causes, neither output an operand of the other closing nor born on the
   other output;
2. oriented to force both outputs to 0, the readings merge without a clash, neither lies inside the other, neither
   measures the other's output, the joined reading J has a state and its own panel is full;
3. a third g, born after the base, with the triple (out_P, out_Q, g) not held and holding a held pair (a legal offer), not
   refused by the gate's three-held-laws lookup, and (J, g = 0) allowed before the write;
4. J with g = 0 is itself the prime lost word after the write (every one-letter removal allowed after); a shrunk prime
   sub-word is recorded when it is not;
5. the panel J + g is full before and loses exactly the word and its complement after;
6. two of each part's own causes are separately necessary, each with the crossing: with the cause dropped, its own output
   can take the other value while the other output holds;
7. the archived whole-stage gate admits the write.

A write passing all seven is *ready*. Hazard per raw draw: Σ over ready writes of (held pairs in it)/P · 9/10 · 1/n.
`verify_ready.py` rechecks every ready write with a second solver, the omission of each part's closing knot, and asks the
reader (`probe`).

## Population and runs

Law A seeds 2, 6, 8 at W = 100 (the main unit) and seed 2 at W = 200; law B (the stored 47-original tape, seed 1) at
W = 100 (the swaps unit, launched when their parts are ready). Each tape is read to its end; ten checkpoints at equal spacing in births after the base; before every actual old write on
three upper-born names in each stretch the same test is applied to that write. Raw draws per stretch come from replaying
each law-A seed (`rawdraws.py`).

## Predictions (frozen; the advisor's credences in brackets)

| # | Prediction | Fails when |
| --- | --- | --- |
| G | The positive control finds each archived depth-two write ready (47/10, 139/10, 139/20) | any is not ready |
| P1 | 0 to 2 distinct ready writes at the first checkpoint of law A seed 2, W = 100 (0.7). Seen before freezing: the timing run of the final test gave 0 (it was 4 distinct, 8 counted, with the earlier lax test), so P1 is reported but not confirmatory | 3 or more |
| P2 | At least one of the checkpoints has a ready write (0.6) | none |
| P3 | The expected number of ready writes drawn, summed over stretches, is below one on each tape (0.75) | 1 or more on some tape |
| P4 | No actual tape write is ready (0.8) | any |
| P5 | The reader credits depth two on fewer than half of the ready writes (0.7) | half or more |
| P6 | The hazard per raw draw at checkpoint 10 is below a quarter of the largest of checkpoints 1–3, on each law-A tape with a ready write (0.65) | any such tape fails |

Decision rule: none ready anywhere → unpayable for this class of parts; ready writes with a small expected count and none
drawn → unoffered; an actual write ready and not credited at depth two → unread; an expected count of 3 or more with none
drawn → the test is too lax or ready writes do not last.

## Compute

The first checkpoint of law A seed 2 took 220 s (98 live parts, 4,753 pairs); later checkpoints have more parts, so
cases run from about 4 to 30 minutes; 50 cases, about 10 to 15 CPU-hours, on 10 workers (main) and 5 (swaps).

## Scaffolds

The parts are the reader's credited closings and their direct outputs (A464): names forced from an output through a later
fresh birth, and uncredited readings, are not parts here (a bound). The base reading (A466) is swapped once (W = 200). The
start (A467) is swapped once (law B). One upper weighting throughout (A428/A461).
