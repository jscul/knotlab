# What growth reads of its history: the G1 obstruction as one refereed draft

**Result** (author an Opus sub-agent to this thread's brief; advisor on the finished draft and at the close; independent
referee). A 17-page working-paper draft, [What Growth Reads of Its History](what_growth_reads.pdf) (LaTeX source, README,
replay script, citation file), combining the day's G1 results: with two holders per name no rule passing the knot test
reads inside a hank (ODD-EXCEPTIONS-20261211-001's theorem, with the note's local tables, free-fermion form and menu by
propagation); with a third holder the table reads joins but the menu fills, and count weights are bounded (a new Lemma 5.7
makes them near uniform late); the flip menu reads joins but grows only doubled links, and every other count rule empties
it; three-name flips add about one holder step per doubling, excluding four or fewer directions at these sizes. The referee
found no Block: every statement correct, the full replay matched line for line; its six fixes and the three-name section
were applied (quick replay passes). The draft is not under `publication/`: publishing it is John's decision. Writing it
found two corrections, logged.

[Draft](what_growth_reads.pdf) · [Source](what_growth_reads.tex) · [README](README.md) · [Replay](replay.py) ·
[Draft notes](draft_notes.md) · [Referee](referee-R1/report.md) · [Author's brief](brief.md) ·
[Advisor at the close](advisor_close_answer.md)

## Position

The position, directions and report are shared with THREE-FLIP-20261218-001
([decision](../THREE-FLIP-20261218-001/decision.md)), which closed with it; the advisor ranked both together. The
paper's next step is its direction 3: once direction 1 (the height bound) adds its section, a referee of the changed text
only, then John's decision.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the G1 obstruction as one paper | **Status:** Successful | A refereed 17-page draft with a replay script |
| Local direction — menus read from the table, for G1 | Practically exhausted | Every menu tried grows a tree, a blind draw, or logarithmically |
| Broader exploration — laws that read their own meetings | Known alternatives | A height bound closing the family at every size; G19 |
| Long-term goal — G1 Space from a law | Obstruction learned | Written up as one refereed draft |

**Corrections:** two logged (count weights bounded, not shown blind; the advisor's a ≈ 2^(−c) runs the wrong way).
**Goals:** checkpoint for G1. **Assumptions:** four scaffold entries the referee found unregistered (A692 to A695).
**Scaffolds:** as in the draft's section 8.

## Final report as sent

Posted to John in the project thread, 2026-12-18 13:12 UTC, as for THREE-FLIP-20261218-001:

> **Three-name flips don't grow a space at the sizes we can run, and both referees found no Block. The G1 paper is drafted and refereed, ready for your decision.** Under three-name flips, the distance between knots (counted in knots along the shortest chain, "holder steps") adds about one step each time the structure doubles, out to 25,600 births. That rules out four or fewer independent directions at these sizes, so the fourth-power growth G1 first looks for is excluded. The referee showed it can't yet tell six or more directions from this, because high-dimensional grids look the same at these sizes. Whether the growth splits into several branches ("ends") came out undecided.
>
> The paper, "What Growth Reads of Its History" (17 pages), combines the day's results. With two holders per name no knot rule sees inside a hank; with three the table sees the joins but the menu fills up; the flip menu grows only doubled links; and three-name flips grow logarithmically. Its referee checked every theorem and reran the whole replay. It stays in the research folder until you decide whether to publish.
>
> | Scope | Verdict | Why |
> | --- | --- | --- |
> | This attempt: three-name flips | **Status:** Failed | No four or fewer directions at these sizes; ends undecided |
> | Local direction: menus read from the table, for G1 | Practically exhausted | Every menu tried grows a tree, a blind draw, or logarithmically |
> | Broader exploration: laws that read their own meetings | Known alternatives | A bound that closes the family at every size; G19 |
> | Long-term goal: G1 Space from a law | Obstruction learned | Written up as one refereed draft |
>
> **Next step:** Research directions, selected: #1 and #2
>
> | # | Direction | Payoff | Concreteness | First step → stop when | Status |
> | --- | --- | --- | --- | --- | --- |
> | 1 | Close the family at every size: a proved result (BOND-WIDTH) says that if the next birth can land on any of linearly many names, every knot stays within a logarithm of the start, so no fixed number of directions | 2/3 Substantial | 3/3 Ready | Prove it for these menus, check that the spread holds on every arm (the pair draws need their own count) → it holds on every arm (family closed), or one arm escapes | Selected · awaiting go-ahead |
> | 2 | G19: close the four-receivers study (line B544), whose decision record was never written | 2/3 Substantial | 3/3 Ready | Write the record, then the independent check it still needs → upheld, or a Block | Selected · awaiting go-ahead |
> | 3 | The paper: a referee of the changed text only, then your decision | 1/3 Incremental | 3/3 Ready | After #1 adds its section → a Block, or ready for you | Alternative · after #1 |
> | 4 | The ends of three-name flips, an hour of larger runs | 0/3 None | 3/3 Ready | Not recommended: #1 settles the directions question whatever the ends are | Dropped |
>
> The advisor ranked these (Opus 5.5 at max effort), and #1 and #2 tie at the top, so they can run side by side. It gives #1 a 0.97 chance that the spread holds on the main arms, about 0.1 that the pair draw escapes it, and at most 0.02 of a G1 positive. I checked its key fact against the stored runs. On every arm, about 5 to 6 names per birth can start the next one, steady from 400 to 6,400 births.
>
> **Corrections:** three logged. The first two are Narrowings. (1) I'd said logarithmic distances mark three-name flips as tree-like, not a space; at these sizes they only rule out four or five directions. (2) Weighting the draw by counts is bounded, not shown blind. (3) Not a block: an advisor estimate ran the wrong way.
> **Goals:** G1 checkpoints for both studies.
> **Assumptions:** six new scaffold entries: three-name flips, the shape reading, and four the paper's referee found unregistered (the draw, the short-cycle measure, the law's menu at three holders, the hank-data reading).
> **Scaffolds:** "no four or fewer directions" holds under every scaffold varied (draw, cap, minimality, rule), so it is about the model. "Ends undecided" depends on the draw and the cap.

## Correction: BOND-WIDTH's rule

BOND-WIDTH-20261211-001's height and ball results are for six- or eight-place knots that allow odd totals and both
constant words (the law's kind of rule), at two holders, under uniform first names with uniform partners and under
uniform legal pairs (its `balls/proof.md` line 3, `decision.md` line 9), not for the odd rule. Records here that cite it
as "the odd rules" are read with this rule; no result rests on it. Logged as Not a block in `docs/CORRECTIONS.md`.
