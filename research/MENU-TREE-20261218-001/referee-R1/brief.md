# Referee brief: MENU-TREE-20261218-001

You are the independent referee of a short study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. Do not commit,
do not edit any file outside `research/MENU-TREE-20261218-001/referee-R1/`, stop no other process. Cap every run with
`systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/MENU-TREE-20261218-001/menu.md` (claims), `preregistration.md` (predictions with times, the deviation
and the exploratory R5 frozen after the stop), `bench/menu_tree.py`, `bench/xcheck.py`, `bench/diagnose.py`,
`bench/census.log`, `bench/r5/`. Background: `research/BEYOND-EIGHT-20261215-001/reduction/proof.md` (first section, the
local tables), `research/COMBINE-AGAIN-20261215-001/words.py` (the law: `menu`, `pay`).

Claims:
1. The law's legality of a pair equals nonemptiness of BEYOND-EIGHT's local-table system after the payment, on every pair
   tried (118,839).
2. The advisor's closed form and its generalisation miss 118 pairs, all on the 16 runs; the missing datum is the forced bits
   of knots with at most three places (the four cases tabulated in menu.md).
3. The propagation rule (no empty local table; unit propagation of forced bits through knots and blocks finds no
   contradiction) agrees with the law on every pair tried, and the proof in menu.md (acyclic constraint system;
   generalised arc consistency implies a solution; for two-valued variables it is unit propagation) is correct.

What to do: write your own implementation of the propagation rule and of legality (from words.py or from the local tables),
check it on the census and on runs with new seeds (and on states with illegal pairs, which are the informative ones); check
the four forcing cases and the emptiness cases by hand from the local tables; check the proof carefully (is the system
really acyclic as a hypergraph, with each incidence bit in exactly two tables? does the knot propagation implement
generalised arc consistency? what about knots whose living letters are projected away?); look for a counterexample. Prior
work: `python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude MENU-TREE-20261218-001` with queries in other
words (menu, legal pair, permit, block tree, arc consistency, unit propagation, acyclic). Publication hold check.

Write `research/MENU-TREE-20261218-001/referee-R1/report.md` with a shell heredoc, confirm it exists, and reply with a
summary under 300 words.
