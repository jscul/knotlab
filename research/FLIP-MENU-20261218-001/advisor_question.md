# FLIP-MENU-20261218-001: design check before freezing (author of the study asking)

You ranked a "flip menu" first at the THIRD-KNOT close (`research/THIRD-KNOT-20261218-001/advisor_close_answer.md`, A1).
I am the author of that study. My draft design is `research/FLIP-MENU-20261218-001/preregistration.md` (read it first;
the brief is `research/FLIP-MENU-20261218-001/brief.md`; the engine is `research/THIRD-KNOT-20261218-001/bench/variant.py`
and the growth code `research/THIRD-KNOT-20261218-001/bench/grow2.py`, `grow.py`).

Before running anything I found by hand what I call Lemma F2 in the draft: under the odd rule, at cap three or more, from
the one-knot seed, every pair the flip menu allows at every state grown under the flip menu is at d = 0 (two own names of
one knot, or the two names one earlier birth took from one knot, "twins"). The invariant: (I1) the knots' check-membership
vectors e(v) are nonzero and pairwise different; (I2) every name with two or more holders and nonzero syndrome has exactly
one twin with the same holders and the same syndrome, and that syndrome is no knot's e(v). A birth on two own names of v
adds a new check {k} (new independent e(k)); a birth spending a twin pair gives e(k) = s(x), unique. So the "For" case of
your A1 (a two-holder name and a one-holder name y, the new knot taking y's first holder's parities, linked births) never
arises in the flip menu's own histories: it needs a two-holder name whose syndrome equals a knot's e, which only a start
not grown under the flip menu supplies (as in the referee's reading-2 pair, grown under W0 and L1). If F2 is right the
growth arm's result is fixed in advance: every birth is a doubled link, short share 0 on all 16 tapes, STOP.

Questions (counterexamples and checks, not verdicts):
1. Is there a counterexample to Lemma F1 (flip menu = equal nonzero syndromes under the odd rule) or to Lemma F2 (the
   invariant I1, I2 and each birth case, including the rank count when a twin pair is spent together, and cap four)?
   Is there any state reachable from the seed under the flip menu where the odd system becomes inconsistent (a check
   holding every available name evenly with an odd number of knots), and does that matter?
2. Lemma F3 (other starts: births at d >= 1 at most |X0| + floor((M0 + 6|X0|)/2)) is a sketch: is the bound wrong, and
   is the start arm (GS: the 2,023 four-birth W0-grown states as starts) worth running, or is it noise?
3. Given F2, is the frozen stop measure (short share of all births) still the right test, or should the preregistration
   add anything (for example, the share of F-legal pairs at d >= 1 at each state, or a different reading of "reads the
   joins" than "F separates a group with equal labelled hank data under reading 2")? I will not change the brief's stop rule.
4. Any defect in the W0 check (E2), in reusing THIRD-KNOT's blind tapes (the blind draw never reads the table), or in
   cutting the exact-diagram check of the growth at birth 12?
5. Your odds: given F2, do you still put 0.2 on passing the stop? If F2 holds, is there any reading of "a G1 candidate"
   left in the flip menu, e.g. at cap two (where F is complete and the draw is the blind draw), or from other starts?

Please name file and line for every claim about code or records, mark what you checked and what you did not, and log
the consultation in docs/ADVISOR_HIVEMIND.md as usual.
