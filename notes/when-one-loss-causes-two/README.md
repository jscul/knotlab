# When One Loss Causes Two

## Spontaneous branching at every finite depth in a growing Boolean relation

**John Cullen · Prespatial Labs**

Working paper 1.0 · 13 December 2026 · 9 pages

[Version 1.0](https://doi.org/10.5281/zenodo.25174592) · [All versions](https://doi.org/10.5281/zenodo.25174591)

[Read the paper](when_one_loss_causes_two.pdf) · [LaTeX source](when_one_loss_causes_two.tex) · [Check the example](replay.py) · [Citation](CITATION.cff)

**Can losing one possibility make two later losses possible?**
One birth can stop two names from meeting even though both names remain
available. Leave out that birth and keep every later choice in place.
Two other meetings that would have disappeared now survive.

| Earlier birth left out | Can 55 and 94 meet after birth 17? | Can 49 and 112 meet after birth 20? |
| --- | --- | --- |
| None | No | No |
| 14 | **Yes** | **Yes** |
| 17 | Birth omitted | No |

Birth 20 keeps its original inputs in all three histories. The control shows
that omitting the first child leaves the second loss in place. Each child
can go on to make two more children under the same test.

### What happens without choosing the order?

Start from one eight-name knot. Choose a first eligible name uniformly,
then a partner uniformly among its legal partners. With probability one,
the same history contains infinitely many disjoint examples at every
finite depth. This holds even when two of each parent's six outputs must
first be spent after both children and before any grandchild.

The starting loss can change with the depth. Under this weighting, the
specific seven-birth pattern in the paper dies out from every fixed start.
Whether **some other way** of continuing can sustain one loss indefinitely
remains open. Pages 7–8 compare two ways of recognizing an occurrence
without steering growth. Their depth bounds apply only to those tests.

### Reproduce the finite evidence

Download [replay.py](replay.py) and run it with Python 3.9 or later.
It uses only the standard library, reads no files and needs no network.

```sh
python3 replay.py
```

The script builds the allowed relation directly. It tries all four settings
of the names being spent and checks that forgetting any one remaining
name leaves all words possible. It verifies **63 births, 14 direct links and
seven first uses** of parent outputs. It also checks the control above and
counts partners at each step of the opening and one later group of seven.
The later probability is 9/2864202880 with the indicated slot choices.
This probability describes only the specified test. The total frequency
of branching by all means is unknown.

### Proofs and limits

The [law](../../research/EIGHT-MAKERS-20261211-001/proof/identities.md),
[complete menus](../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)
and [supply of independent starts](../../research/EIGHT-MAKERS-20261211-001/names/proof.md)
are prior results. The [two-child argument](../../research/PAY-RETURNS-20261213-001/returns/another.md)
and [probability proof](../../research/PAY-RETURNS-20261213-001/accounting/occurrence.md)
give the unbounded conclusions. See the [internal review](../../research/PAY-RETURNS-20261213-001/first/occurrence_review.md)
and the [remaining obstruction](../../research/PAY-RETURNS-20261213-001/decision.md).

[What the Present Remembers](../what-the-present-remembers/) asks how
much of an earlier cause can be recovered from the present alone. Here
we use the recorded history to test the effect of leaving out that cause.

### Credit and revisions

John Cullen framed the question and directed the research. AI systems did
most proof work, computation and internal review in the cited studies.
OpenAI’s Codex drafted the manuscript and the standalone replay.
External replication, human expert review and formal verification remain open.

Version 1.0 includes the branching argument, both depth estimates and
the fixed-start limitation. Build the PDF by running
`pdflatex -no-shell-escape when_one_loss_causes_two.tex` twice with TeX Live.
