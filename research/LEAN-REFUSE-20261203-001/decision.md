# Where the gate refuses, machine-checked: decision

`LEAN-REFUSE-20261203-001` · closed 3 December 2026 · **machine-checked** (Lean 4 kernel); refereed (R1: confirmed with
fixes, no Block; folded in below and logged in `docs/CORRECTIONS.md`).

## Result

The program's proofs that the registered gate refuses are accepted by the Lean 4 kernel, with statements matched to
the records (`README.md`, claim by claim). The file is
[`publication/knotlab/lean/RefusalKernel.lean`](../../publication/knotlab/lean/RefusalKernel.lean): core Lean
4.32.2, no `sorry`, standard axioms; `python3 check.py` in that folder compiles it with the other kernels.

What the kernel checks:
- **A self-forcing set blocks every order.** If each law of a finite three-group set is implied by the others, no growth that adds one
  knot at a time, with the gate reading every stage, completes the set from a start missing a member, under any
  proposal: the stage just before the last member arrives already implies it and is refused. This holds even when the
  stages also hold knots of other shapes (`self_forcing_refused_any`).
- **The eight laws across two distinctions of each group are such a set**, and the tower of any pattern with two laws
  differing only in each group holds them from height 3. A pattern joined by shared pairs that holds two slots of each
  group has such pairs. So **every order of single births from one knot reaching T7's tower, or N7's, at heights
  three and above has a refused intermediate stage**, whatever the proposal, outside knots of any shape allowed
  (`T7_refused_any`, `N7_refused_any`). The completed towers themselves pass the gate (TAKE-UP's Theorem 3).
- **Held pairs stay in their part.** At every positive height, held-pair births from one tower law, using only tower
  laws, keep the founder's first-letter label and miss every tower law with a different label, given a labeling of the
  base laws that is constant on shared pairs and not constant; for the built tower in particular. (With outside knots
  the record's referee gives orders that cross parts; this clause is about tower laws only.)
- **A control:** the gate keeps a single knot.

Three things the check makes plain:
- **The refusal needs one knot a birth, but no fixed batch escapes it at every height.** The eight-law set less two
  laws with no common distinction is kept, and so is the whole set (computed, `scope_check.py`): a rule adding two knots
  between readings of the gate completes it. On the towers (the referee, `referee-R1/tower_bounds.json`): with at most
  two new knots per reading T7's tower at height 3 grows from one knot (171 pairs of held-pair births, each sharing a
  pair with knots already held), and N7's needs three; two fails for T7 from height 4 and for N7 from height 3; any
  fixed cap fails at some height, since breaking one law of the triples across m distinctions of each group breaks at
  least m (m = 2^⌊h/3⌋ for T7). The original rule already requires one proposed knot and a gate reading after each
  birth; batching shows why that requirement matters. So "no fixed batch grows every height" is about the model, and
  "refused exactly from height 3" is about the one-knot cadence, an inherited scaffold (recorded on A342).
- **The two obstructions can both apply to a disconnected pattern.** The refusal needs only a pair differing in each
  group, not connection: T7 with (1,5,6) added is not joined by shared pairs and is still refused (the advisor's
  example, checked by the referee; the theorem covers it).
- **The gate's side of the comparison is now checked on both shapes**: it keeps every set of the built tower's shape
  (`TowerKernel.lean`) and refuses an intermediate stage in every order of single births from one knot reaching T7's
  tower at heights three and above (here), with the same transcription in two files and no theorem joining them.

Not checked: ONE-HELD's Lemma 1, second half (with no self-forcing set some order keeps every prefix) and the kept side
on general three-group stages (TAKE-UP's Lemma 3 and Theorem 3, T7 kept at heights 1 and 2); TAKE-UP's Lemma 4 and
Theorem 6 for k ≥ 1 and Lemmas 5 and 6 beyond the eight-law set; the bridge from "not joined by shared pairs" to the
labeling; T7 from a larger start missing one of the eight (only the general theorem is stated).

## Report

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the gate's refusals in Lean | **Status:** Successful | ONE-HELD Theorem 2's connected case, the held-pair obstruction given part labels, and TAKE-UP's k = 0 refusal machine-checked; refereed, no Block |
| Local direction — machine-checking the tower line | Practically paused | The coordinator asked to stop here; the kept side on general stages remains |
| Broader exploration — growth laws (G18) | Known alternatives | Copying, self-cover and laying rules are proved by hand only |
| Long-term goal — G18 Comparing growth laws | Capability gained | Both sides of the held-pair against one-distinction comparison now rest on machine-checked proofs |

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The kept side on any three-group stage, in Lean | 2/3 — finishes the refereed headline's check | 3/3 — the stage type exists | TAKE-UP Lemma 3 on `stageOf` → Theorem 3, ONE-HELD Lemma 1's second half and "every order or none" from height 3 checked, or a gap logged | Selected · awaiting go-ahead |
| 2 | The five- and seven-law classes at every height | 2/3 — about even | 3/3 — height 4 is 625 and 2,401 laws | Height-4 deletions and a constant lift → a rule from h to h + 1, or a law not needed | Alternative · deferred |
| 3 | Steps apart on the recorded towers | 2/3 — G18's distance question | 3/3 — breadth-first counts | Greatest steps by height on P6^h, S6^h, F5^h, C7^h, T7^h and the 44- and 190-law stages → a bound that does or does not grow | Alternative · deferred |
| 4 | Covers chosen crossing by crossing in the two-choice shape | 2/3 — strict towers no power of one cover | 3/3 | Let the pattern depend on the upper law in `TowerKernel` → strict at every height, or a counterexample | Alternative · deferred |
| 5 | The laying rule's theorems in Lean | 1/3 — no open question rides on it | 2/3 — laid births need a definition | After #1's Lemma 3: TAKE-UP Lemmas 4, 5 and Theorem 6 → "no cap grows every height" checked | Alternative · deferred |
| 6 | Leftovers of this file | 1/3 | 3/3 | The labeling from "not joined", every letter's part, T7 from any start, one gate for both files → done | Alternative · deferred |

The directions are the advisor's (Fable 5.2, extra-high effort, reading the Lean file and the records), with these
checks:
- **1.** Agreed; its Lemma 3 is also used by the copying and template proofs.
- **2.** The advisor's lead (a height-one deletion state that differs on the other two slots of every law meeting
  the deleted one lifts by constant blocks; F5 has one for three of its five laws) is by hand and not checked here.
- **3.** Its "P6^h is at most 3 steps apart at every height" is by hand and not checked.
- **4.** Belongs with the sibling study (a small change at each height); the coordinator asked this thread to leave it.
- **5, 6.** Agreed.

**Corrections:** three Narrowings and one wording fix, from the referee (logged 3 December): this study's summaries
(the formal match is for three-group sets from a start missing a member; the held-pair clause; "both cases"); my
"no record states the scope" was wrong, the original rule states it; older public shorthand that T7's third copy
"cannot be grown" now says "reading after each birth"; lesson 12.3's "any stage with no tied pair" now says "any
faithful stage". The serial refusals stand. No Block.
**Goals:** G18, a checkpoint row: the gate's refusals are machine-checked; the least batch per reading at height 3 is
two for T7 and three for N7, and no fixed batch grows every height.
**Assumptions:** A342, history lines (the comparison machine-checked on both sides; the one-knot cadence recorded as
the inherited scaffold it is, with its tested alternative). No new entry.
**Scaffolds:** none added; the formalization inherits one proposed knot per reading of the gate. Tested under another
choice (the referee): at most two per reading changes T7 at height 3, no fixed cap changes "some height refuses". So
the height-3 limit is about the scaffold, the eventual refusal about the model.

Advisor: consulted once at the close (statement match and directions; `docs/ADVISOR_HIVEMIND.md`). It found no false
statement and no vacuous one; the referee upheld its readings, the two gate texts, the slot lists and its (1,5,6)
example. Acted on before the commit: the outside knots of other shapes (`GrownT` and the `_any`
theorems), the scope sentence (checked by `scope_check.py`), the two "Equal" cells narrowed, the gate's two copies
stated, and the file added to `check.py`. Not acted on: deriving the labeling from "not joined", and stating T7 from a
larger start.

## Referee

`referee-R1/report.md`: **confirmed with fixes, no Block**. It compiled all 34 theorems (standard axioms; a planted
unchecked proof was detected), checked each definition against the records, recounted all 256 subsets of the eight-law
set (kept: 1, 8, 28, 56, 68, 48, 16, 0, 1 by size), measured batching on the whole towers, and surveyed which recorded
rules read the gate after each birth (all of the growth witnesses do; some self-cover monitoring runs sample, but no
conclusion uses an unread interval). Its fixes are folded in here, in `README.md`, in A342, the G18 rows, lesson 12.3,
the guide's summary table and the knotlab Lean index. Its own directions: reconcile the public wording (done), and
formalize targets of arbitrary triples (deferred).
