# What the Present Remembers

## Exact prediction and lost causes in a growing logic

**John Cullen · Prespatial Labs**

Working paper 1.1 · 13 December 2026 · 9 pages

[Read the paper](what_the_present_remembers.pdf) · [LaTeX source](what_the_present_remembers.tex) · [Run the examples](replay.py) · [Cite this version](CITATION.cff)

**Can you tell which earlier choice mattered if you know every possibility that remains?**
Under one eight-name growth law, two exact measurements per pair determine all
permitted finite continuations. Even knowing the full present can leave the earlier question unanswered.

The [question about erasure](https://prespatial.org/timeline) leads to two different operations.
During growth, we forget two names and keep every assignment to the others
that can still work. In a replay we leave out a whole birth, keep the actual
later inputs, and require every remaining birth to pass. This distinction
gives a test you can follow by hand on pages 3–4.

| Question about the matched pair | Left history | Right history |
| --- | --- | --- |
| Could it meet before birth 8? | Yes | Yes |
| Can it meet afterwards? | No | No |
| Would it be able to meet afterwards if birth 7 had never happened? | **Yes** | **No** |

Both histories permit 632 pairs after birth 8. The proof shows they agree on
**every allowed word** under one matching. Omitting birth 7 leaves 630
permitted pairs in the left history and 562 in the right. In a second
example, the agreement lasts through 21 consecutive stages.

### The same names and the same next choices

Pages 7–8 remove the renaming. In histories A and B only births 16–18 take
different inputs. After birth 18 the allowed words differ. After birth 22
the **whole allowed relation on the same 96 names** is identical.
Every corresponding finite continuation therefore gives the same permissions.
The law leaves the choice of which birth to take open.

Both histories then spend the same pairs at births 23 and 24. The last birth
separates 51 and 56 from ten other names. Each of the two could previously
meet each of those ten. Test these twenty possibilities separately.

| How many of the twenty meetings are possible? | A | B |
| --- | ---: | ---: |
| Just before birth 24, with or without birth 15 | 20 | 20 |
| After birth 24, with birth 15 | 0 | 0 |
| After birth 24, with only birth 15 omitted | **20** | **0** |

Withhold the same earlier birth on (63,60), keeping every other birth on its
actual inputs in order. All remaining steps are legal. Seeing the entire
present at birth 22 and being told those common inputs still leaves this
question unanswered. The histories retain different records of the past.

### Check the examples

Download [replay.py](replay.py) and run it with Python 3.9 or later.
It uses only the standard library, reads no files and makes no network requests.

```sh
python3 replay.py
```

The first check counts all 1,920 missing words and checks the two statistics
on every pair after one birth. The second computes the 632, 630 and 562
counts above. The third compares complete Boolean relations at births 13
through 33 under one fixed renaming. Look at the third digit when birth
13 is withheld. The left history gives `1100`, the right `1110`. The common
control, withholding 15, gives `0110` in both histories.

For just the new example and controls, run `python3 replay.py --prepared-only`.
The checker compares the full functions, verifies the input lists, and finds
every lost meeting among surviving names. Spending names 93 and 94 from
birth 15 makes the omission fail on missing inputs. A shorter control using
three or four single choices matches the ten local names alone. All 45
possible first choices on that ten preserve the meetings of surviving names.

The [96-name evidence](../../research/SMALL-RETURNS-20261213-001/replay/check.md)
and [named inputs and witnesses](../../research/SMALL-RETURNS-20261213-001/replay/results.json)
also include a change of order and a check with 80 exterior letters held fixed.
The twenty meetings here concern one omission. A
[separate proof](../../research/REMEMBER-CAUSES-20261213-001/merge/proof.md)
addresses many omissions behind one refusal.

The [law](../../research/EIGHT-MAKERS-20261211-001/proof/identities.md),
[reconstruction proof](../../research/OLD-MEETS-NEW-20261212-001/general/proof.md),
[internal review](../../research/OLD-MEETS-NEW-20261212-001/review/referee.md),
[eight-birth example](../../research/FREE-CAUSE-20261212-001/tie_check/check.md)
and [longer replay](../../research/REBUILD-SPLITS-20261213-001/short/remaining.md)
are in the public record. The script verifies the finite examples. The paper
uses the general reconstruction theorem as a cited result. Its proof of the
eight-birth separation stands independently of that theorem. No frequency or
priority claim is made.

### Credit and revisions

John Cullen framed the research question and directed the program.
AI systems did most of the proof work, computation and internal review in
the cited studies. OpenAI’s Codex drafted this paper and the standalone replay.
External replication, human expert review and formal verification of the
general theorem remain open.

**[Version 1.1](https://doi.org/10.5281/zenodo.25177118)** adds the 96-name comparison, the calculation behind its
twenty losses and a standalone replay with controls. The preceding examples
and the distinction between finite checks and the general theorem remain.
[Version 1.1 source and replay](https://github.com/jscul/knotlab/tree/2effe1f8b5508b77d086e9bd9167f97789ee9505/notes/what-the-present-remembers) · [All editions](https://doi.org/10.5281/zenodo.25166464).

**[Version 1.0](https://doi.org/10.5281/zenodo.25166465)** presents the
forward consequence, the eight-birth hand proof and the longer example.
Its [original PDF, source and replay](https://github.com/jscul/knotlab/tree/1b44b09a571e6b453c6d2e6a1f6f6424004e28a5/notes/what-the-present-remembers)
remain available.

Build the PDF by running
`pdflatex -no-shell-escape what_the_present_remembers.tex` twice with TeX Live.
