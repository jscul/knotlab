# What Survives Complete Replacement?

## How later choices reveal an earlier pattern in random growth

**John Cullen · Prespatial Labs**

Working paper 1.0 · 15 December 2026 · 12 pages

[Version 1.0](https://doi.org/10.5281/zenodo.25248861) · [All versions](https://doi.org/10.5281/zenodo.25248860)

[Read the paper](what_survives_complete_replacement.pdf) · [LaTeX source](what_survives_complete_replacement.tex) · [Run the example](replay.py) · [Citation](CITATION.cff)

**If every distinction you saw has disappeared, what can you learn from
the choices made afterward?** Under one random rule the answer grows with
the size of the earlier pattern. Even if you know the sizes of all its
parts, the later choices can tell you more.

Start with eight binary distinctions. At each birth choose a first name
uniformly and then a legal partner uniformly. Spend both and issue six
new ones. Record the whole relation after $n$ births, up to renaming.
Let growth continue without watching. When you return, give everything
new names. You can still tell when a birth spends two names issued by
an earlier birth in your new record.

### A question you can check in two births

Two histories have 24 names each. All 276 possible pairs can meet in
both. Watch one birth, then ask whether the next birth spends two of
the six just issued.

| Earlier groups | Possible pairs | Chance the answer is yes |
| --- | ---: | ---: |
| 3, 3, 6, 6, 6 | 276 | 4993/111090, about 4.49% |
| 4, 4, 5, 5, 6 | 276 | 5/126, about 3.97% |

The difference comes from what the first of those two births can
separate. This check illustrates the signal. The proof addresses how
much of it remains after a gap and complete replacement.

### What the paper proves

Resume at any predetermined birth count $m\ge n$. If $M=8+4m$ names
are then available, the next $18M$ births suffice for a report that
shares at least $c n^{0.30406\ldots}$ bits with the earlier relation,
for a fixed $c>0$ and all sufficiently large $n$. This is mutual
information conditional on the earlier part sizes. The report sees
neither the opening groups nor the intervening births. It uses only
a finite list of yes/no answers.

If $m/(n+2)^3$ tends to infinity, the same order of lower bound holds
even when we restrict attention to histories in which **every name
present at $n$ has been spent by $m$**. One example is $m=(n+2)^4$.
The comparison concerns information across random histories. It gives
no guarantee that a particular bit can be recovered in every history,
and it leaves survival of a single causal line open.

### Evidence and review

- [The law](../../research/EIGHT-MAKERS-20261211-001/proof/identities.md) and [part growth](../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)
- [The 24-name example](../../research/CHOOSE-A-PART-20261215-001/controls/extra.md) and [equal-probability switches](../../research/KEEP-SEVERAL-20261215-001/information/switch.md)
- [Why the information grows](../../research/COUNT-DOUBLES-20261215-001/remote/proof.md) and [how to observe it after a gap](../../research/COUNT-DOUBLES-20261215-001/remote/window.md)
- [Complete replacement](../../research/COUNT-DOUBLES-20261215-001/payments/after.md), [review of the finite measurement](../../research/COUNT-DOUBLES-20261215-001/controls/finite.md) and [review of full replacement](../../research/COUNT-DOUBLES-20261215-001/controls/after.md)
- [What the observer receives](../../docs/ASSUMPTIONS.md#a630--what-a-later-payment-and-a-later-report-must-retain) and [how much shorter observations can reveal](../../research/NEXT-THREE-20261215-001/renewal/observation.md)

[What the Present Remembers](../what-the-present-remembers/) asks
what a specified present predicts. Here the later reader has only a
record of new choices. [When One Loss Causes Two](../when-one-loss-causes-two/)
and [One Bit, Many Causes](../one-bit-many-causes/) ask which individual
events matter. The result here concerns the pattern as a whole.

### Reproduce the checks

Run `python3 replay.py` with Python 3.9 or later. It uses only the
standard library, reconstructs both beginnings from the eight-name rule
and checks all pairs up to within-group symmetry. It also checks the
exponents, the change of weight, the observation budget and a finite
instance of the replacement bound. The asymptotic conclusions use the
linked proofs.

For the PDF use TeX Live with Libertine, Source Sans Pro and Inconsolata,
ReportLab 4.4.4 and Noto Sans Regular and Bold. In a build directory
containing the LaTeX source and [figure.py](figure.py), run the following.
Give the figure script the directory containing `NotoSans-Regular.ttf`
and `NotoSans-Bold.ttf` if it differs from the default.

```sh
python3 figure.py /usr/share/fonts/truetype/noto
pdflatex -no-shell-escape what_survives_complete_replacement.tex
pdflatex -no-shell-escape what_survives_complete_replacement.tex
```

John Cullen framed the question and directed the research. AI systems
performed most proof work and internal review. OpenAI’s Codex prepared
the manuscript, illustration and standalone replay. External expert
review, independent replication and formal verification remain open.
