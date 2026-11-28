# Referee brief CLOCK-SELECT-R1

For an independent referee. You are refereeing one closed study of this repository: `CLOCK-SELECT-20261128-001`.

The objects: at a grown closure each distinction has a birth round (first holder) and a completion round (second
holder). The birth rule (A314) decides an unheld pair at its later distinction's birth, and the pair is eligible when one
of the two distinctions was complete by then. The **closing knot's pairs** (K) are the eligible pairs that include a
distinction completed in the closing round. Every other pair commutes. K is one fixed selection per closure (A320).

It claims:
- **By hand:**
  - item 1: no distinction is born in the closing round, so the decision-round reading equals K at later closures and
    is the natural rule at round 1;
  - item 2: at round 1, K is the closure's whole choice minus the start knots';
  - item 3: K's counts at pairs of knots;
  - item 4: where the newborn meets every start knot, K commutes exactly when all start meeting counts share one parity
    (with an even number of start knots when the parity is odd), and it then closes with the parity of the number of
    start meetings (plus n(n−1)/2 when the counts are odd);
  - item 5: the fixtures (census starts 17 and 5088; rings closed by a knot meeting all).
- **G.** All gates hold.
- **P1.** At every closure of the 986 (odd-attaining census closures with no odd whole-choice set, from the whole-choice
  study's referee) where K commutes and closes odd, the closure is round 1 with the newborn meeting every start knot. It
  holds with no case: K closes odd at none of the 986.
- **P2.** K commutes at 160 census closures, all round 1, and closes odd at 7, all where a set of knots already closes
  odd. At the 986 it commutes 74 times, always even. In the samples it closes odd nowhere.
- **Census start 2408** stalls: the join rule cannot make a ring of five one group.

**Your main task is to break the hand items, the counts and their reading.**
- Check items 1–4 by hand.
- Rebuild K at every closure with exact code of your own.
- Recount.
- Say whether "growth's record of rounds picks no odd product where no set of knots carries one" and "the join rule's
  pair condition is what keeps out the closure where it would" say more than the evidence.

## Your job

1. **Read the hand-off.** `research/CLOCK-SELECT-20261128-001/decision.md` states each claim, and `README.md` holds the
   design, the frozen predictions, the review and the results. The code is `clockselect.py`, which imports the
   even-orientation study's `evenorient.py` for growth and starts only. Its outputs are `summary.json`, `gates.json` and
   `rows.jsonl.gz`.
   - Read the whole-choice study's referee report (`research/NATIVE-CARRY-20261128-001/referee-R1/report.md`), whose
     recount supplies the 986.
   - Read the commutation-at-birth study (`research/LOCAL-COMMUTE-20261127-001/`) for A314, A3 and the natural rule.
   - Read `AGENTS.md` ("Canonical foundation", "Research discipline", "Guardrails") and the glossary at the end of
     `publication/knotlab/INTUITIONS.md` first.
2. **Recount.** Check every listed claim with code you write yourself in this folder. Do not import `clockselect.py`
   or `evenorient.py`. You may call the archived engine through `research/FORBID-EDITS-20261126-001/forbid.py`, and you
   may reuse the earlier referees' independent code if you say so. In particular check:
   - K at every census closure;
   - the 160, the 7 and the 74;
   - items 2 and 4;
   - census start 2408's stall and its cause;
   - whether any other reading of the record of rounds exists that the study missed.
3. **Press.** Take the points above and in the hand-off, then look for what neither lists:
   - a prediction judged kindly, or a threshold or reading changed after the results were seen (compare the freeze
     commit `5f1662344` with the closing one);
   - whether "P1 holds with no case" is reported fairly;
   - the weighting (one vote per closure);
   - a headline, summary, notebook entry, goals row or assumption entry (A320) that says more than the tables do;
   - earlier work. Rerun `python3 -B scripts/track.py objects-gate research/CLOCK-SELECT-20261128-001/README.md`, plus
     one objects search of your own and a full-text search.
4. **Report.** Write `research/CLOCK-SELECT-20261128-001/referee-R1/report.md`:
   - first line after the title, the verdict: **Confirmed**, **Confirmed with fixes** or **Refuted**, and whether
     there is a **Block**;
   - **What holds**, claim by claim, each with the count you obtained;
   - **The fixes**, each with its verdict (**Block**, **Narrowing** or **Not a block**), the exact sentence and file to
     change, and the evidence;
   - **What was not run**, never as a negative;
   - **How it was checked**: your files, and the commands that rerun them.
   Keep the report to what a reader needs to act on it. Put tables of counts in JSON files beside it.

## Rules

- **Where you write.** Only inside `research/CLOCK-SELECT-20261128-001/referee-R1/`. Edit no other file. Do not commit,
  stage, stash, reset, switch branches or push. Other sessions are working in this checkout. Do not stop any process
  you did not start, and stop your own only by process number.
- **Compute.** The machine is shared. Use at most 4 worker processes and 8 GB in all, and set `OMP_NUM_THREADS=1` for
  every numpy process. The study's own run took 173 seconds on one thread. Use the repository's `.venv/bin/python`.
- **Independence.** Another agent drafted and closed the study. A refutation is as welcome as a confirmation. Do not
  soften a finding, and do not invent one.
- **Words.** Use the glossary's words: distinction, knot, shared distinction, loose distinction, sample, weighting.
  Say "knot". Do not name the program's own objects by words from a space of two or three dimensions, except the
  literature's names, each marked once as the literature's. Never call anything typical, rare or likely without naming
  its weighting. Do not use a study label or a start number without saying what it is.
- **No names of AI models, agents or tool versions** in any file you write.
- **Publication hold.** If anything you find would amount to an efficient general method for SAT, factoring or
  breaking cryptography, write nothing about it in the repository and say so in your final message only.
- **No claims** about physics, minds, living things, time or space from this work.
