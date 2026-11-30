# Why proof-based merging has no first move

In every finite system of unsigned not-all-equal laws, with at least three distinct places per knot and at most two holders per distinction, **any two different raw distinctions take all four joint values**. This includes open and closed systems, disconnected systems and distinct knots with identical supports. The earlier review of not-all-equal growth already proved this from connectivity under single-distinction changes. [Earlier proof](../../NAE-LAYER-20261127-001/referee-R1/lemma_arguments.md#single-changes-connect-every-finite-system-of-this-kind)

## Extending two prescribed values

Prescribe either value at each of two different distinctions, $x$ and $y$. Split the knots into parts using only meetings through unassigned distinctions. Values can be assigned separately in each part. Each knot lists its distinct places once.

- **A part with an unassigned loose distinction.** Reserve that distinction at its holder. Keep a tree of unassigned shared distinctions reaching every knot of the part from that holder. Assign the remaining unassigned distinctions arbitrarily, apart from the reserved one. Work from the ends inward. Each knot can give its last unassigned distinction the opposite of an already assigned place. The reserved distinction settles the last knot.
- **A part with a cycle of unassigned shared distinctions.** Keep the cycle and, off it, one unassigned shared distinction from each remaining knot toward the cycle. Assign everything else in the part and settle those other knots inward as before. An even cycle can alternate the two values, including a cycle of two knots sharing two unassigned distinctions. On an odd cycle choose one knot. Its two cycle distinctions can both take the opposite of an assigned third place there, with alternation at every other knot.
- **A part with neither.** Its $v$ knots form a tree with exactly $v-1$ unassigned distinctions, all shared twice. At least $3v-2(v-1)=v+2$ occurrences must therefore belong to the two prescribed distinctions. They have at most four occurrences between them. One knot would require three distinct prescribed places. With two knots equality is necessary throughout. Each knot then has exactly the places $x,y,z$, where $z$ is their one unassigned shared distinction. Different prescribed values already satisfy both laws. For equal prescribed values, give $z$ their opposite.

Every part extends, proving the assertion. An operation requiring a pair to be equal in every allowed state or opposite in every allowed state has zero eligible pairs.

## Which merge the result settles

The goal comparing growth laws names merging whatever the allowed states prove tied. Its underlying proof-based search uses a refutation to certify equality or opposition of raw distinctions, then rewrites the pattern. Search attention and a bounded proof budget can affect which eligible move gets found. Here there is no eligible move. [Growth-law goal](../../../docs/RESEARCH_GOALS.md#g18--comparing-growth-laws--idle) · [Definition of a certified merge](../../SLOW-LOOP-20261117-001/preregistration.md)

A separate recorded search heuristic uses a history of co-flips and a stall, guesses the current relative value of a co-knotted pair, and may undo its guess. Such a history is extra input to the heuristic, and a guessed identification can discard allowed states. The proof gives no result about heuristic trajectories. A pair of readings with overlapping supports can also be tied. On one three-place not-all-equal knot, majority and parity of those same three distinctions are always opposite, although each raw pair takes all four values. [Speculative search rule](../../SPEC-MERGE-20261117-001/spec_merge.md) · [Truth-table controls](merge_counts.json)

## Finite checks

The literal truth tables for all 7,075 archived census starts gave all four words on **418,293 pairs**. The 6,845 open starts account for 406,465 pairs and the 230 closed starts for 11,828. Separately, on fixed named sets of three through eight distinctions, count every multiset of supports once, allowing identical supports, every arity from three up to the number of names, and every name used once or twice. All **21,309,551 pairs** across **770,054 systems** were free. The 701,823 open and 68,231 closed systems include disconnected ones. Changing names can produce a different entry in these counts. [Full counts and controls](merge_counts.json)

Two identical three-place supports give counts (1,2,2,1) on a chosen pair in the order 00, 01, 10, 11. Reversing the third place at only one of the two knots gives (0,2,2,0). Allowing one two-place law gives (0,1,1,0). Giving four distinctions a third holder in the seven-distinction example with one of its seven laws removed gives (5,0,0,5) on two distinctions of the omitted law. These last three systems test what fails when a hypothesis changes. [Raw supports and word counts](merge_counts.json)

The program reads the archived census starts as data and uses its own truth tables. It imports no study code. A one-process pilot at the same settings took 0.96 seconds. The full check took 6.63 seconds and used less than 20 MiB. Exhaustive listing above eight named distinctions and running the speculative search on these starts were outside this check. [Pilot counts](merge_pilot.json) · [Recount](merge_check.py)

```sh
ulimit -v 1572864
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
d=research/STRICT-CLOSED-20261130-001/referee-R1
.venv/bin/python -B "$d/merge_check.py" --pilot > "$d/merge_pilot.json"
.venv/bin/python -B "$d/merge_check.py" > "$d/merge_counts.json"
```
