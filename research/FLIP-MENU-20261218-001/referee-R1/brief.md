# Referee brief: FLIP-MENU-20261218-001

You are the independent referee of a study in /home/jscul/p-vs-np-contact-first. Read AGENTS.md first. You did not write it.
Do not commit, do not edit any file outside `research/FLIP-MENU-20261218-001/referee-R1/`, stop no other process. Cap every
run with `systemd-run --user --scope -q -p MemoryMax=8G ...`, each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

Records: `research/FLIP-MENU-20261218-001/` — `finding.md`, `preregistration.md` (frozen 08:52Z, hash in
`bench/out/FROZEN.txt`; with its deviations), `advisor_question.md`, `advisor_answer.md`, `bench/`, `bench/out/`, `brief.md`.
Context: `research/THIRD-KNOT-20261218-001/` (finding, referee, `bench/variant.py`), the law `research/COMBINE-AGAIN-20261215-001/words.py`.

Claims:
1. F1: under the odd rule {1,3,5,7} with a third holder, the flip menu (flip both leaves the table unchanged, flip either alone
   does not) is exactly "equal, nonzero syndromes"; proved; 0 disagreements on 922,413 pairs at 2,112 states.
2. It tells apart 79 of 79 groups with equal labelled hank data (THIRD-KNOT's reading) and 5 of 5 under the finer reading.
3. F2: from the seed, every pair the flip menu allows has the same holders, so every birth is a doubled link (proved); all
   1,600 births at distance 0 at caps three and four; short-cycle share 0 against 0.33 to 0.47 for the blind draw; STOP.
4. Only 95 of the 2,112 states are reachable under the flip menu, none with a pair at distance at least 1; under W0 the flip
   menu is empty at all 2,112 states; at cap two every pair is legal.
5. F3 held on all 2,023 four-birth starts (at most 13 births at distance at least 1 per start).
6. The deviations are disclosed and do not change the frozen stop verdict.

What to do: check F1 and F2's proofs line by line; recompute claims 1 to 4 with code of your own at small sizes (including a
few tapes under the flip menu, and the W0 emptiness); look for a counterexample to F2 (a reachable state where the flip menu
allows two names with different holders); press on the scope of the stop (flips of three names not tested; other rules
passing the knot test besides the odd rule and W0). Words: the finding uses "twin" as a working word; say whether it clashes
with the glossary. Prior work check with `python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude
FLIP-MENU-20261218-001`. Publication hold check.

Write `research/FLIP-MENU-20261218-001/referee-R1/report.md` with a shell heredoc, confirm it exists, and reply with a summary
under 300 words.
