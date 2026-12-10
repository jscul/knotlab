# Referee brief: GENERATORS-FIXED-20261210-001 (with no order, does a pattern keep producing patterns; does anything stack by itself?)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/GENERATORS-FIXED-20261210-001/referee-R1/
(if the write of report.md is refused, return it in full in your reply). Do not edit other files, commit, or stop other
processes. Use .venv/bin/python under `prlimit --as=8589934592`; at most 20 minutes and one or two cores per run. Do not
import the authors' modules (anything in research/GENERATORS-FIXED-20261210-001/*.py); write your own code. You may use
the archived gate (experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/growth.py) or your own
faithfulness test, and FAMILY-SHAPE's stored draws and splits (research/FAMILY-SHAPE-20261210-001/runs/files/).

**The study.** Read instrument.md (frozen, with the advisor's design check), proof.md, finding.md (draft; its G3 lines
and prediction scores are being filled), pilot/ and runs/, and the advisor's GENERATORS-FIXED entry in
docs/ADVISOR_HIVEMIND.md. A faithful stage: each knot (not-all-equal on three names) shows exactly its six mixed words and
every other triple all eight. "Producing" is read as implying over a medium (proof.md L1).

Check, with your own code, and press the claims:
1. **L1, L4, L7** (proof.md): L1 (S + t implies exactly the unwritten u with Mono(u) ⊆ Mono(t) when S + t loses no mixed
   word); L4 (complete three-part stages: state count 2(2^p+2^q+2^r−3), faithful, every knot implied by the others, no
   triple addable — including the three-in-a-part case); L7 (closed subsets and intersections of faithful stages are
   faithful). Proof by hand or a counterexample.
2. **L5/L6, the endless-chain reading.** Is reading the two-way endless chain from windows exact when every block state
   extends both ways? Are "implied at every distance" and "no lost word at any distance" decided once the reachable
   window set repeats? What do windows of width W miss (triples spanning more blocks)? Is L6 (a chain carries only
   copies, eventually periodic) right?
3. **The stream.** Blocks (w,x,y,z) = names 4i..4i+3; knots (w_i,y_i,x_{i+1}), (w_i,x_{i+1},y_{i+1}), (x_i,x_{i+1},z_{i+1}),
   (y_i,w_{i+1},z_{i+1}), (z_i,y_{i+1},z_{i+1}). Claim: the chain is faithful; adding (w_0,y_0,z_0) implies exactly
   (y_k,w_{k+1},x_{k+2}) for every k ≥ 0 (and nothing else among triples spanning up to four blocks), loses no word, the
   copies share no name, and each copy needs the seed (not implied by the chain with the other copies and without the
   seed). Recheck by brute force on finite stretches (as long as you can) and by your own endless-chain argument; look
   for implied triples spanning more than four blocks.
4. **The line.** Blocks (a,b,c); knots (b_i,b_{i+1},c_{i+1}), (c_i,a_{i+1},c_{i+1}), (a_i,a_{i+1},b_{i+1}). Claims: block
   i+1 one-colour forces block i one-colour (opposite); faithful with 3^L − 1 states on L blocks; adding block 0's
   triple implies every later block's triple and nothing backwards; the implied set is a sequence of K(2,2,2)s; most
   implied triples are held by the others without the seed.
5. **The census (G1).** runs/g1_101.out (seed 101, 20,000 draws): 14,689 distinct, 10,785 extending both ways, 3,799
   faithful on windows of three blocks, 9 carrying, all three-part lines, none a stream. Reproduce the counts on at least
   a sample with your own code (same drawing rule as census_tr.py, which you may read but not import), and check that the
   9 carriers are carriers.
6. **Under the count (G3).** On FAMILY-SHAPE's draws at 21 names (all) and at least 10 three-part draws at 27: for every
   unwritten crossing triple t, whether S + t is order-only and the number of triples it implies; the share Pasch
   completion alone reaches; near-complete Pasch halves per unwritten crossing triple against random sets of crossing
   triples of the same size on the same split. Compare with runs/pasch_*.jsonl and the mk files (pilot/mk_21_*,
   runs/mk_27_* when present). Also: any two names at most three steps apart on every draw (two on 211 of 250)?
7. **One layer up (R1) and W(H) (R2).** Recheck the majority / unanimity / parity top relations on at least 20 three-part
   draws (pilot/top_*.jsonl) and the density runs (runs/density_*.jsonl) on a sample. Recheck runs/widen_6.json (7,453
   faithful stages on 6 names using every name; W(H) with parts of two names faithful exactly for the 3,505 three-part
   ones) at least at 5 names fully and on a sample at 6, and the proved direction. Is "W(H) faithful iff H three-part"
   plausible beyond 6 names? A counterexample on 7 names would be decisive.
8. **Reading and wording.** Is "the medium holds the far facts; the seed adds about one bit" fair (quantify)? Is calling
   the stream the fixed structure's counterpart of a gun's stream fair, given the medium is supplied? Novelty against the
   program's travelling facts on periodic bases (FOLD-20261112-001, SHIFT-LOCK-20261112-001, COMMON-FOLD-20261112-001)
   and the literature (one-dimensional subshifts of finite type and transfer graphs; K(2,2,2)-bootstrap percolation and
   weak saturation; Scott information systems): what is known, what is added. The glossary's words; no words from a
   space of two or three dimensions for the program's objects; classical names once, marked.
9. Score the frozen predictions A1–A7 and T1–T10 from the records.

Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
