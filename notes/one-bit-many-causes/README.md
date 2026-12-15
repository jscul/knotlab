# One Bit, Many Causes

## How much of the past can one lost meeting need?

**John Cullen · Prespatial Labs**

Working paper 1.0 · 14 December 2026 · 9 pages

[Version 1.0](https://doi.org/10.5281/zenodo.25220155) · [All versions](https://doi.org/10.5281/zenodo.25220154)

[Read the paper](one_bit_many_causes.pdf) · [LaTeX source](one_bit_many_causes.tex) · [Run the example](replay.py) · [Citation](CITATION.cff)

**One bit can predict an answer that depends on arbitrarily many earlier choices.**
A birth uses two names and adds six new ones. Sometimes it also takes away
a meeting between two names it leaves untouched. At birth 21, names 117
and 123 meet. Can 115 and 119 still meet?

| Birth left out | Before 21 | After 21 | Later births still legal on the same inputs? |
| --- | --- | --- | --- |
| None | Yes | **No** | Yes |
| 9 | Yes | Yes | Yes |
| 13 | Yes | Yes | Yes |
| 17 | Yes | Yes | Yes |

Each row changes one thing at most. The last three rows each save the same
meeting. In these comparisons the answer is carried by a property of six
new names. Among the missing words of the whole, does any have an odd
number of ones on those six? Growth passes that answer on even as it
replaces all six names.

### What the theorem measures

Start at one eight-name knot. Draw a first name uniformly, then one of
its legal partners uniformly. Count an earlier birth if leaving it out
alone saves the same meeting, with every other birth through the loss
legal on its original inputs. Count only earlier births whose part had at
most $B$ names just before they acted. Take the largest count for one
lost meeting through birth $n$.

For any fixed $B\ge14$, almost surely that maximum has order
$\log n/\log\log n$. The leading constant is open. This is a maximum over
the history. The bound gives no frequency for an arbitrary loss.

There are two different sixes in each round. Birth 9 issues 57 through 62,
which stay unused in the example. Birth 10 issues 63 through 68, which are
all spent in the next round. Omitting birth 9 therefore leaves the inputs
to the next round intact. Every fixed birth eventually has an output spent
under these draws, ending that particular omission test. Whether continuing
influence can survive through other comparisons remains open.

### Check the four rounds

Download [replay.py](replay.py) and run it with Python 3.9 or later.
It uses the standard library and needs no data files or network.

```sh
python3 replay.py
```

The replay builds the allowed words by trying the four settings of the two
inputs and forgetting them. It checks every birth and the one-name
projections. It covers all 81 four-round histories using the three choices
in the paper, each of the three single omissions, and all 36 possible
crosses at birth 13 in each of two histories. The two chances of drawing a
cross are 9/91 and 9/203. Only in the first case does it remove the watched
meeting with a surviving member of the first six. The finite checks and
the proof of the asymptotic bounds have different roles.

### Proofs and related work

The [law](../../research/EIGHT-MAKERS-20261211-001/proof/identities.md),
[legal partners](../../research/MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)
and [independent starts](../../research/EIGHT-MAKERS-20261211-001/names/proof.md)
are earlier results. The paper develops the
[four-birth calculation](../../research/PASS-THE-ODDS-20261214-001/switch/proof.md)
and the [two bounds](../../research/PASS-THE-ODDS-20261214-001/free/proof.md).
See the [internal review](../../research/PASS-THE-ODDS-20261214-001/review/renewal.md)
and [the choice of comparison](../../docs/ASSUMPTIONS.md#a606--counting-earlier-causes-of-the-same-lost-meeting).

[When One Loss Causes Two](../when-one-loss-causes-two/) asks how many
later losses one earlier event can enable. This paper reverses the question.
[What the Present Remembers](../what-the-present-remembers/) asks what
the present alone tells us about those earlier events.

### Credit and reproduction

John Cullen framed the question and directed the research. AI systems
performed most proof work and internal review. OpenAI’s Codex prepared
the manuscript and standalone replay. External expert review, independent
replication and formal verification remain open.

Build the PDF with TeX Live by running
`pdflatex -no-shell-escape one_bit_many_causes.tex` twice.
