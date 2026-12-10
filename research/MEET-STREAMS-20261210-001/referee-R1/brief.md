# Referee brief: MEET-STREAMS-20261210-001 (two streams meeting; a finite seed whose made set never repeats)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/MEET-STREAMS-20261210-001/referee-R1/
(if the write of report.md is refused, return it in full in your reply). Do not edit other files, commit, or stop other
processes. Use .venv/bin/python under `prlimit --as=8589934592`; at most 20 minutes and one or two cores per run. Do not
import the authors' modules (research/MEET-STREAMS-20261210-001/*.py); write your own code.

**The study.** Read instrument.md (frozen, with the advisor's design check and the predictions), proof.md, runs/,
pilot/, and the advisor's MEET-STREAMS entry in docs/ADVISOR_HIVEMIND.md; finding.md and decision.md will appear while
you work. Context: research/GENERATORS-FIXED-20261210-001/finding.md (producing read as implying over a medium; streams
on repeating chains; a chain carries only copies) and its referee report.

Check with your own code and press:
1. **The link and the meeting** (proof.md): the link's inclusion Mono(Y) ⊆ Mono(X) with the colour flipped; the meeting
   (a Pasch half) gives Mono(z) ⊆ Mono(x) ∪ Mono(y), x with the opposite colour and y with the same.
2. **M1, the meeting between arms:** with your own builder, arms of 3 and 3 blocks (both link forms): the stage
   faithful; seed A alone implies only arm A's blocks, B only B's, both together every block of arm C; no word lost.
3. **The exactness theorem** (proof.md, "Exactness"): the status construction (one-colour blocks in a closed-backwards
   set E, the others not one-colour with odd places 1 and 2 alternating along every stream), the local completion
   table (recompute it yourself, including which cases fail and why odd place 0 is excluded), the duality, and the
   conclusion that the endless medium forbids one-colour on exactly the forward closure of the seeds. Look for a hole:
   a knot not covered, a stream whose alternation clashes, a meeting whose inputs can be forced to odd place 0, the
   middle blocks, the sign σ (is it consistent on the endless medium, and does the construction need it?), and the
   compactness reading of windows.
4. **The doubling pattern:** with your own SAT code, the forbidden blocks for seeds H(0,0), D(0,0), V(i₀,0) on windows
   (W = 18, i₀ = 1, 2, 3; one window with margin behind the seeds) against the closure; the pure closure against SAT on
   random seed sets including the meetings' inner blocks; the unbalanced control (H linked directly) and the direction
   controls (D along (1,2): 1, 3, 9, 27; along (2,1) from 8: 8, 12, 18, 27, then nothing).
5. **The bare medium's faithfulness:** windows 3×3 and 5×5 (no implied unwritten crossing triple) and the tori (240,
   540, 960 implied joining triples on 4, 6, 8: 15 per site). Is the endless medium faithful? A proof or a
   counterexample would settle it; otherwise say what is open. Does the made-set claim depend on it (the closure
   argument)?
6. **Reading and words.** Is "a finite seed implies a set that never repeats" fair, and in what sense new (positions
   only; two kinds of stream)? Is the medium a sample (supplied) and the theorem about the structure? The relation to
   the literature (signal machines, freezing cellular automata, monotone circuits, subshifts) and to the program's prior
   work (NEST-COUNT-20261112-001; GENERATORS-20261120-001's nested products). The glossary's words; no words from a
   space of two or three dimensions for the program's objects.
7. Score the frozen predictions A1–A9 and T1–T4 from runs/.

Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
