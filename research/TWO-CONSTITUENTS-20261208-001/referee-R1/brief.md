# Referee brief: TWO-CONSTITUENTS-20261208-001

Independent referee for a committed study in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/TWO-CONSTITUENTS-20261208-001/referee-R1/ (your code, results, logs; return the full report in your reply if the
harness refuses report.md). Do not edit other files, commit, or stop other processes. .venv/bin/python from the repository
root; prlimit --as=8589934592; at most 20 minutes and one or two cores per run (shared machine). Your own checks must not
import the authors' modules, except to run the frozen reader, the generator or the archived readout as a black box, saying so.

Read instrument.md (frozen; frozen.sha256), gen94.py, window_census.py, analyse.py, analysis.json, deep_checks.py,
deep_checks.json, finding.md, decision.md, tapes/*.log, census/*.log and census/*.json.

1. Generator. Check that gen94.py's closed arm refuses exactly the offers whose three names are all originals (A468) and
   otherwise leaves the A461 draw and the archived gate unchanged; a black-box rerun of one tape prefix per arm is enough.
2. Driver. Check that window_census.py reads exactly as the frozen tape_census.py (same Census, strict tests and seeded
   sample) and differs only in writing at every window; compare on one open tape prefix.
3. Counts. Recount from the census JSONs, with your own code: credits by depth and arm, credits joining the constituents
   (A = originals 0-46 without 4, B = 48-93), the frozen cross writes (output tagged by the union of its readings) and the
   by-reading cross writes.
4. The two depth-two credits (closed s1 birth 263, closed s2 birth 106). With your own SAT code on literal stages rebuilt
   from the tapes: full panel before, exactly the word and complement lost after, each of the four lower causes returning
   the word, each parent closing's omission returning it. Then the four-to-three question: is there a complete original
   at which the operand pair takes all four values before the write? Confirm or refute the stated cause (the pair already
   shares a knot with an original third). Check the calibration claim that the built join passes the same tests.
5. Overclaims in finding.md and decision.md, in particular how "first native depth two" is stated given the four-to-three
   failure, and whether the open/closed contrast is stated within what two events can show.
Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
