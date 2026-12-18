# Referee brief: KEEP-LINKS-20261218-001

You are the independent referee of a short computational study in the Prespatial Labs repository at
/home/jscul/p-vs-np-contact-first. Read AGENTS.md and the glossary of publication/knotlab/INTUITIONS.md first. You did not
write this study. Try to break its claims with your own code. Do not commit, do not edit any file outside
`research/KEEP-LINKS-20261218-001/referee-R1/`, and stop no other process. Cap every run with
`systemd-run --user --scope -q -p MemoryMax=8G ...` and keep each under about 20 minutes. Use
`/home/jscul/p-vs-np-contact-first/.venv/bin/python -B`.

## Records

- `research/KEEP-LINKS-20261218-001/preregistration.md` (definitions and the advisor's six predictions, frozen first),
  `advisor_flagship_answer.md` (why this scan), `bench/scan.py` (count-vector engine), `bench/check_w0.py` (check against
  the law), `bench/preds.py` and `preds.log` (predictions 1, 2, 4, 5), `bench/main_scan.py` and `main_scan.jsonl` (the
  scan), `bench/scan_summary.log`.
- The law: `research/COMBINE-AGAIN-20261215-001/words.py` (`seed`, `pay`, `menu`, `step`); histories as in
  `research/SHARING-LINKS-20261217-001/bench/histories.py`. Earlier context: research/JUNCTION-ORDER-20261217-001/.

## Claims

1. For a rule W (allowed counts of ones on eight places), the missing table of a state depends only on each knot's number
   of living names and the set D of on-link count vectors; with W0 = {0,1,3,5,7,8} the scan reproduces the law's tables
   and legal pairs in every state through three payments and the eight draws.
2. Predictions 1, 2, 4 and 5 hold as `preds.log` shows (88 knot rules, 85 with a legal pair at the seed, 48 nonempty after
   one payment, exactly when two missing counts differ by two; the D facts for draws 3 and 4; {1}, {2}, {4} separate the
   draws, odd, even and W0 do not).
3. **The no-go.** Among the histories of three and four payments (and the draws), eight groups contain more than one
   wiring (rule multigraph) with equal tables under W0. No knot rule (W passes K1-K3 on its eight places) gives different
   tables, under every renaming of knots, for two wirings of any such group. Rules that are not knots do: 387 of the 412
   that grow through three payments on some history.
4. Growth counts as stated (which knot rules keep a legal pair and a nonempty table along which histories).
5. (iv) Some knot rules give different legality to a linked and an unlinked pair of knots with equal living counts in one
   state; the study reads this as confounded (it uses information the W0 table also keeps, such as each knot's number of
   links). Check whether that reading is right.

## What to do

- Recompute claim 3 independently: your own engine (word-level, from words.py-style projection, or your own count-vector
  code), your own enumeration of histories and of wiring groups, your own table comparison under renamings (including
  renamings that need not map knots to knots, at least where tables have equal word counts). Look hard for one knot rule
  and one pair of wirings the law confuses where the tables differ.
- Check claim 1 at word level on a few states and rules other than W0.
- Press on the reading: is "knot rule" the right class (K1-K3 on one rule's eight places)? Is the test bed (the law's own
  wirings) a fair one for a different rule? Is there a simple mechanism (for instance: a knot rule's allowed counts have no
  two missing in a row, so every rule table projects to all words when one place is forgotten, and growth then behaves
  like parity) and can you sketch a proof that no knot rule's table can tell apart wirings with the same reduced data?
- Prior work: `python3 -B scripts/track.py objects "<query>" --until 2026-12-18 --exclude KEEP-LINKS-20261218-001` with
  queries such as symmetric rule scan, allowed weights, general factor, rule family, law comparison (G18).
- Publication hold check.

Write your report to `research/KEEP-LINKS-20261218-001/referee-R1/report.md` with a shell heredoc, confirm it exists, and
reply with a summary under 400 words.
