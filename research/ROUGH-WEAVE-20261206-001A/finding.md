# A local rule keeps growing and closes distinctions at many different counts

All sixteen independent growths from one knot reached 65,536 knots. Each of the 80 recorded prefixes was a patch with one selvage. At the largest size the 16 patches contained 221,676 closed distinctions among 826,932 distinctions in total. Every even ring length from four to 34 occurred. A ring of six occurred 57,472 times, or 25.9% when each closed distinction at this size has one vote. A ring of four occurred 121,339 times, or 54.7%. The pooled step counts and the exact logical readings of other observations belong to the companion studies. [Sample counts](run.json) · [Complete chronological knot rosters](samples/index.json)

## Why the local rule keeps a patch open

The seed is one not-all-equal knot. A pair held by one knot can always write a second knot with one fresh distinction. A distinction x with two singly held partners a and b can write abx if it currently belongs to an odd number of knots of at least three, ab is absent, and x is the only common co-knotted neighbor of a and b. A previously unwritten triple with all three pairs singly held also qualifies if all three names have exactly the other two as singly held partners and pass the same count test. Each distinct newly written knot receives one slot. The law reads at most two co-knotted steps from its payer. Labels and the list of previous births are observation conventions. [Frozen rule](../ROUGH-WEAVE-20261206-001/instrument.md) · [Local generator](accretion.py)

Starting with one knot, a fresh birth replaces one singly held pair by two and adds one distinction. On an ordinary old birth, the two singly held pairs ax and xb are adjacent in the existing selvage and ab is absent. The birth replaces those two pairs by ab. It closes the path of incident knots at x to a ring and extends the paths at a and b. Each move preserves the single selvage and its Euler count of one. The growth law itself never needs the order of that selvage. Supplying two knots that share only one name shows why the starting condition matters. Six fresh writes are legal from that non-patch, and the legal extension shown leaves the incident knots at its shared name in two components. [Independent local fixture](checks.json)

Every existing set of three pairwise co-knotted names has been written. A fresh birth preserves this property because its newborn has just two partners. An ordinary old birth adds only the pair ab. Its only common old neighbor is x, and abx is exactly the new knot. Consequently the all-three final permission has no reachable candidate. A final triple would already have all its pairs and would still be unwritten. Every reached prefix therefore has fresh opportunities, every schedule can continue, and an infinite schedule must use infinitely many distinctions because a triple can be written only once. **This is an all-schedules result about continued writing.** A finite boundary fraction or a distribution of ring lengths alone does not decide the ball-growth exponent or whether a given name eventually closes. [Independent structural analysis](../ROUGH-WEAVE-20261206-001P/step_balls.md)

## The allowed states recover the written triples

Begin by giving the three seed names different colors for checking. At a fresh birth assign the missing color to the new name. At an old birth the colors other than that of x alternate along the path of its incident knots. An odd number of knots along this path puts different colors at its two ends, so the new knot preserves the three-coloring. Colors are never inputs to growth.

To realize any of the six allowed words on a written triple, assign its desired bit to each whole color class. For an unwritten triple all eight words can be realized. If the three names use one or two colors, leave the repeated color class individually free by giving the other two classes opposite bits; choose the singleton class value as prescribed if present. If all three colors occur, the six mixed words are already realized. For the all-zero word, choose a nonadjacent pair in the triple, which exists by the preceding three-clique property. Set their two color classes to one, the third class to zero, then change just the chosen pair to zero. Every written knot still contains a zero and a one, since no written knot contains that pair. Complementing this assignment gives the all-one word. The eight-word condition concerns full ternary projections and leaves larger minimally constrained sets open. Direct enumeration of all binary words verifies the complete claim at every class in the small primary census. [Literal projection checks and results](checks.json)

## The released control closes at eight

Releasing only the common-neighbor test admits the following eight knots. Digits are compact identities in order of first appearance.

| Birth | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Written knot | 012 | 013 | 024 | 034 | 125 | 135 | 245 | 345 |
| Available slots before this birth | seed | 3 | 4 | 6 | 4 | 7 | 6 | 4 |

At seven knots the unwritten 345 already excludes 000 and 111. The complete six-name assignment sets at seven and eight are identical and contain exactly 18 words. The last triple has three possible witnessing centers and receives a single slot. Giving one name two additional supplied knots can keep it at an eligible odd count while adding extra singly held partners. On that malformed input the full local rule refuses the putative final, as do both independent menu implementations. [All 18 words, paid receipt and malformed final](checks.json)

The exact census counted every physical class, retaining transition multiplicities. Every class through size seven was live. At eight one released-rule class stops, with first-terminal probability **11/1,512** and survival probability **1,501/1,512**. An independent calculation used the six ways to name the terminal roster in order of first use and summed their probabilities as 11/9,072 each. The completeness of this direct check follows from the ring counts. A closed eight-knot roster has six names by its Euler count and 12 co-knotted pairs. Every name has even count at least four, so every name has four partners. The three missing pairs partition the six names. All eight choices of one name from each missing pair are written. Fixing the three seed names leaves six possible assignments of the three fresh labels. [Exact class masses and independent target calculation](checks.json)

| Written knots | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary physical classes | 1 | 1 | 1 | 4 | 5 | 17 | 36 | 119 | 334 | 1,131 |
| Primary first-terminal mass | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Released physical classes | 1 | 1 | 1 | 4 | 5 | 17 | 37 | 121 | · | · |
| Released first-terminal mass | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11/1,512 | · | · |

On the three earlier regular single-strip examples, the released rule admits every recorded birth of the 8-, 32- and 72-knot finished samples. The main rule first refuses births 7, 31 and 71 respectively. The archived sequences chose a ring and a turn using their supplied target. Here their actual writes serve as a replay comparison only. An earlier free-growth study selected among old thirds using a chosen closing bias and a complete logical test. Its rejection process and its weighting differ from the uniform distinct legal writes used here. [Archived move generator](../../proofs/GROW-COIN-20261107-001A/GROW-COIN-20261107-001A-P001_refinement_shares_its_coin_accretion_must_carry_it/growth_lib.py) · [Earlier free-growth proposals](../../experiments/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.py)

## The sampled patches

| Knots per tape | Tapes reaching size | Closed names over 16 tapes | Single selvage, number of pairs per tape | Distinct ring lengths on each tape |
| ---: | ---: | ---: | ---: | ---: |
| 256 | 16 | 827 | 128–176 | 4–7 |
| 1,024 | 16 | 3,508 | 544–634 | 6–8 |
| 4,096 | 16 | 13,986 | 2,262–2,442 | 7–10 |
| 16,384 | 16 | 55,359 | 9,290–9,716 | 8–10 |
| 65,536 | 16 | 221,676 | 37,418–38,156 | 10–14 |

At the largest size each tape had 51,478–51,847 names and 13,691–14,060 closed names. Across those sixteen tapes, 78.86% of the paid births after their seeds were fresh. Each fixed tape was drawn unconditionally. The five sizes within a tape are nested prefixes. The stored data total 7,849,106 compressed bytes. They reconstruct the exact physical population on which a later comparison could operate. Each file contains its ordered `knots` array and digest; the index also gives the digest of the whole compressed file. The sampling panel took 27.6 seconds in one process, with 661 MiB peak resident memory. [Raw counts for each prefix](run.json) · [Sample index](samples/index.json) · [Reproduction and timing](design.md)

From this directory, run `python3 -B sample.py` to reproduce the sixteen files and `python3 -B checks.py --limit 10 --release-limit 8 --verify-samples --output checks.json` to verify the census, control and saved checkpoints. The latter check took 22.7 seconds including a second reading of all 80 sample prefixes. [Sampler](sample.py) · [Exact independent checks](checks.py)
