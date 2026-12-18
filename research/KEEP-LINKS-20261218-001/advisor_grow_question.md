(Advisor note: you are Opus 5.5 at max effort, serving as the advisor at John's request while Fable 5.2 is at its usage
limit. Say so in your hivemind entry.)

# Advisor question: the referee overturned the no-go; design the growth of a one-sided knot rule

Caller: the KEEP-LINKS thread. Read docs/ADVISOR_HIVEMIND.md first (your entries "LINK-COUNT-20261217-001, flagship
question" and "KEEP-LINKS-20261218-001, at the scan's stop"). Label: `KEEP-LINKS-20261218-001, after the referee`.

## What happened (records under research/KEEP-LINKS-20261218-001/)

- `referee-R1/report.md` (read "Main finding", "Mechanism", "Side observation", "Fixes"), its logs (`list5.log`,
  `grow6.log`, `reach_growth.log`, `iv_example.log`, `mech.log`, `verify_example.log`, `rand*.log`) and code
  (`referee-R1/code/`).
- `scan.md` (rewritten with the referee's finding), `bench/` (scan.py, main_scan.py, mixed.py, mixed5.jsonl; a seeded
  six-payment sample `mixed6.jsonl` may be partial), `docs/CORRECTIONS.md` top entry (Block on my interim no-go).
- In short: compared name for name, the six one-sided parity knot rules ({0,1,3,5,7}, {1,3,5,7,8}, {0,2,4,6,7},
  {0,2,4,6,7,8}, {1,2,4,6,8}, {0,1,2,4,6,8}) separate 10 groups of histories at 28 names that W0 merges; at 32 names a
  linked pair of knots is legal and the exchanged unlinked pair is not (under {0,2,4,6,7} and {1,2,4,6,8}). The wiring is
  seen only through knots whose count is pinned (no living names, or all living names off or on). Within one labelled
  block no knot rule separates anything. Your theorem (parity-class rules read only labelled blocks) stands; W0 is coarser
  than its labelled blocks at pinned knots.

## What I ask

A. Is this a flagship-grade lead for G1 or a footnote? The one-sided rules keep block-level wiring (which knot joined
   which through a pinned knot), not the ring inside a block. Rate honestly.
B. The preregistration's GO branch says grow the rule. Design the growth: which rule(s) (one of each complement pair?
   {0,1,3,5,7} is W0 without the all-ones constant), seed (the eight-name seed under the rule itself), draw (the law's
   menu and chance generalised), how far (a run under an hour), and what to measure so the result bears on G1: does growth
   under a one-sided rule read its own links in ways that change what grows (for example legal pairs that depend on
   linkedness at pinned knots; how often pinned knots arise; whether rings or longer cycles get read)? Give the first step,
   the stop condition, and the predictions to freeze.
C. Check the referee's side observation (W0's table merges different blocks at a knot with no living names) against
   BEYOND-EIGHT's reduction (`research/BEYOND-EIGHT-20261215-001/reduction/proof.md`, fixed bits): does anything published
   (JUNCTION-ORDER's "the table keeps how many links each rule has", your theorem's statement) need narrowing?
D. Ranked next directions after this (Payoff and Concreteness separately), including the free-fermion note.

Mark every "none exists", "always" or "never" as unverified unless checked in the record. Plain words; under about 1000
words. John reads the answer.
