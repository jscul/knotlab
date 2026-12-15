# Keeper-stream controls for whole-closure narrowing

**Upheld.** Independent replay gives minimum retained sizes of six for both positive controls and five for the additional closure from seed 80.

| Keeper history | First narrowing | Inside births | Smaller admissible sets that fail | Minimum sets that work |
| --- | --- | ---: | ---: | --- |
| Seed 80, closure issued at 188 | 839 | 9 | 13 | 189, 253, 324, 557, 596, 738 |
| Seed 81, closure issued at 148 | 1,300 | 26 | 29 | 149, 160, 274, 347, 348, with either 333 or 462 |
| Seed 80, closure issued at 189 | 738 | 6 | 0 | 253, 324, 557, 596, 738 |

The first row has one success among four size-six sets. The second has two successes among 29 size-six sets. In the third, keeping the narrowing birth requires all five inside issuers, so no smaller set is admissible. Both size-six controls keep the originally outward narrowing birth. Every tested payment was legal.

The replay uses the saved referee tapes from the keeper draw and checks every birth of the original closure for its first narrowing. It independently reconstructs which births are inside and which issuers a kept birth needs. For every admissible retained set through the claimed minimum, it skips withheld births and their users, checks every retained payment, and compares the complete final partition from the two-completion replay against the physical-incidence reader. It tests every unpaid name of the closure against that partition. The result records a meeting between an inside and an outside name for each failure with a nonempty closure.

Each of the three previously recorded pairs in each main control has one name inside the closure and one outside. A restored meeting therefore witnesses a failure of whole-closure narrowing when both names remain present. The loss of all three meetings checks those three pairs. For seed 81 the older exhaustive pair reading gives a lower bound of six, and the successful direct checks give the whole-closure upper bound. The two readings agree over all 23 admissible sets for the seed 80 control and over a 73-set probe of the 8,425 sets for seed 81. The seed 81 comparison beyond retained size six was sampled by equal spacing in the size-ordered roster, plus the reported set. Equivalence over all larger retained sets was not run.

The exact minimum run took 11.9 seconds in total with peak resident memory of 27,016 KiB. The first pilot took 6.5 seconds and the larger comparison probe took 15.8 seconds, each on one core with an 8 GiB address-space cap. From the repository root, reproduce the exact minimum with:

```bash
taskset -c 1 timeout 1200 prlimit --as=8589934592 -- .venv/bin/python -B \
  research/NEEDED-HISTORY-20261214-001/referee-R1/control_replay.py
```

[Exact minimum results](control_results.json) · [Initial pilot](control_pilot.json) · [Larger-set comparison](control_comparator_probe.json) · [Earlier sampled-pair reading](../../SINGLE-KEEPER-20261214-001/referee-R1/search_findings.md)
