# From Possibility to Magnitude

## Recovering a growing Boolean relation from yes-or-no tests

**John Cullen · Prespatial Labs**

Working paper 1.0 · 15 December 2026 · 10 pages

[Version 1.0](https://doi.org/10.5281/zenodo.25259174) · [All versions](https://doi.org/10.5281/zenodo.25259173)

[Read the paper](from_possibility_to_magnitude.pdf) · [LaTeX source](from_possibility_to_magnitude.tex) · [Run the example](replay.py) · [Citation](CITATION.cff)

**Can we deduce how often a change works if all we know is which changes can work together?**

Take a word that the present pattern rules out. Exchange two letters
and the word is still ruled out. Try a different exchange on the original
word and it too leaves the word ruled out. Do both and the word becomes
possible. What requirement did the two changes share?

For the eight-name growth law, two families of yes-or-no answers recover
the entire relation at every finite stage. The first asks whether reversing
a pair can preserve a missing word. The second asks whether two reversals
can succeed separately on the same missing word and fail together.
Reversals include changing 00 to 11 and back. Where two pairs share a
position, the joint change leaves that position alone.

In the first worked example the answers reveal two groups of six.
Exchanging one specified letter from each group makes exactly 60 of
the 1,920 missing words possible. That fraction is 1/32. The same rule,
the same words and the same answers also support other probabilities
if some words receive more weight.

### What the result needs

The observer knows the law and can recognize the same names from one
question to another. Each question changes at most four names but asks
about a whole word. The observer receives no word, numerical measurement,
grouping or history. The proof leaves open how growth itself could
obtain such answers. A translated starting relation outside the class
gives the same unrestricted answers and different exchange effects.

[What the Present Remembers](../what-the-present-remembers/) starts with
two numerical measurements per pair. This paper shows how to derive both
from qualitative answers. The observations are different, and a full
comparison of their acquisition costs remains open.

### Evidence

- [Reconstruction proof](https://github.com/jscul/knotlab/blob/300a5c233889c72b6da5312a7f28c29ef1abbc8b/research/COMMON-SETTING-20261215-001/inverse.md) and [the structural result it uses](https://github.com/jscul/knotlab/blob/300a5c233889c72b6da5312a7f28c29ef1abbc8b/research/OLD-MEETS-NEW-20261212-001/general/proof.md)
- [Counting argument and alternative weightings](https://github.com/jscul/knotlab/blob/300a5c233889c72b6da5312a7f28c29ef1abbc8b/research/COMMON-SETTING-20261215-001/counting.md)
- [What successful combinations alone miss](https://github.com/jscul/knotlab/blob/300a5c233889c72b6da5312a7f28c29ef1abbc8b/research/COMMON-SETTING-20261215-001/small/README.md) and [what even the complete ranking misses](https://github.com/jscul/knotlab/blob/300a5c233889c72b6da5312a7f28c29ef1abbc8b/research/ORDER-EXCHANGE-20261215-001/comparison.md)
- [Independent internal review](https://github.com/jscul/knotlab/blob/300a5c233889c72b6da5312a7f28c29ef1abbc8b/research/COMMON-SETTING-20261215-001/audit/inverse.md) and [controls](https://github.com/jscul/knotlab/blob/300a5c233889c72b6da5312a7f28c29ef1abbc8b/research/COMMON-SETTING-20261215-001/audit/controls.md)

### Reproduce the example

Run `python3 replay.py` with Python 3.9 or later. It uses only the standard
library. It builds the first successor by trying every hidden filling,
then gives a separate decoder just the qualitative answers and the names.
It recovers the two groups for each choice of reference, checks all 4,096
words and all 66 pairs, compares three weightings and checks the translated
seed. This is a finite check of the example. The all-stage result rests
on the proof.

To rebuild the PDF, use TeX Live with Libertine, Source Sans Pro and
Inconsolata, ReportLab 4.4.4 and Noto Sans Regular and Bold. From a build
directory containing the LaTeX source and [figure.py](figure.py), run

```sh
python3 figure.py /usr/share/fonts/truetype/noto
pdflatex -no-shell-escape from_possibility_to_magnitude.tex
pdflatex -no-shell-escape from_possibility_to_magnitude.tex
```

John Cullen framed the question and directed the research. AI systems
performed most proof work and internal review. OpenAI’s Codex prepared
the manuscript, illustration and standalone replay. External expert
review, independent replication and formal verification remain open.
