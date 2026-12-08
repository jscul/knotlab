# Referee brief: ONE-LAW-CHANCE-20261208-001

Independent referee for a study in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/ONE-LAW-CHANCE-20261208-001/referee-R1/ (your code, results, logs, report.md; return the full report in your reply
if the harness refuses report.md). Do not edit other files, commit, or stop other processes. .venv/bin/python from the
repository root; prlimit --as=8589934592; at most 20 minutes and one or two cores per run (shared machine). Your own checks
must not import the authors' modules, except to run the grower as a black box, saying so.

Read instrument.md (frozen; frozen.sha256), grow_chance.py, mk_tape.py, read_olc.py, cells.json, recheck.json,
check_reader_join.py, reader_join.json, rows/, census/*.json, tapes/*.json, histories/.
1. Grower and tapes: grow_chance.py must be the one-history grower with only the old-third chance changed; black-box rerun
   one history per chance and the 9/10 seed 2 (compare with research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s2_b3000.json.gz);
   check mk_tape.py's reading (frozen lower = knots before name 100; upper births to name 500; kinds).
2. With your own SAT code on the literal stage rebuilt from tapes/A_c0.5_s5.json (base, then accepted knots; cause
   indices into that list; a closing at birth p sits at index len(base)+p-1), check the depth-two join at birth 545:
   full panel before, exactly word and complement lost after, each of the four lower causes and each of the closings at
   births 172 and 205 returning the word, four-to-three (a complete original at which (130,135) takes all four values
   before with 255 fixed, three after), the pair never held. Also check whether each part is a valid depth-one reading: find
   which of the four causes and which originals belong to each side.
3. Recount cells.json (histories with a join, rows at nominal depth two, first failing rungs) and the stalls.
4. Overclaims, in particular how the frozen verdict (no arm pays) and the one reader-found join are stated, and whether the
   comparison with the stopped-lower arms of the spare-bits study is fair (different lowers, different reach).
Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
