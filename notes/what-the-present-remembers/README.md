# What the Present Remembers

## Exact prediction and lost causes in a growing logic

**John Cullen · Prespatial Labs**

Working paper 1.0 · 13 December 2026 · 7 pages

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

### Check the examples

Download [replay.py](replay.py) and run it with Python 3.9 or later.
It uses only the standard library, reads no files and makes no network requests.

```sh
python3 replay.py
```

The first check counts all 1,920 missing words and checks the two statistics
on every pair after one birth. The second computes the 632, 630 and 562
counts above. The last compares complete Boolean relations at births 13
through 33 under one fixed renaming. Look at the third digit when birth
13 is withheld. The left history gives `1100`, the right `1110`. The common
control, withholding 15, gives `0110` in both histories.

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

Version 1.0 presents the forward consequence, the eight-birth hand proof and
the longer computational example. Cite the version and use a Git permalink
to preserve the exact text. Build the PDF by running
`pdflatex -no-shell-escape what_the_present_remembers.tex` twice with TeX Live.
