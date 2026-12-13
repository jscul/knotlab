# Two nonordinary children on one named history

The 39-birth replay verifies both children of `G` and both children of
each of those children. Every tested link uses a single literal
omission with the other named inputs retained. The actual physical
knots and omissions pass K1–K3 through their respective test cuts.
[Construction](../returns/another.md) · [Named evidence](another.json)

| Parent omitted | Child in the separate six | Child in the continuing part |
| --- | --- | --- |
| `G` | Birth 21, watch `(118,123)` | Birth 24, watch `(136,141)` |
| `G.S` | Birth 28, watch `(160,165)` | Birth 31, watch `(178,183)` |
| `G.P` | Birth 35, watch `(202,207)` | Birth 38, watch `(220,225)` |

In the actual history every displayed watch is offered immediately
before its child and refused afterwards. In the respective parent
omission it remains offered through that child's payment. The side
trial uses a fixed exterior supporting the full odd section. The
first subsequent principal payment removes this odd support and
the restored side meeting is refused by the time the principal child
has been paid. Reversing the first pair of branches gives exactly the
same final named relation after both payments. The parent omission
in that order restores the principal watch and leaves the side refusal.

## Spending old receipts and jointly withholding siblings

The tape spends `h`'s receipt on `(87,88)` after `G`, then the receipts
of `G`, `G.S` and `G.P` after each has both children. Each spend is
legal, is the first use of that receipt, and removes zero survivor
meetings. The corresponding omitted tape stops on the absent receipt
inputs if the spend is retained. Older spends that belong to a
different omission remain on the continued tape.

In a matched order, defer the two sibling spends until after all four
grandchildren. The complete actual relation after both spends agrees
on the same 164 names. Omitting the two siblings `G.S` and `G.P`
together leaves every other row legal through all four grandchildren.
Each watched meeting is restored at its own loss in that joint
omission. The first deferred spend then stops the comparison on absent
`129,130`. The different cuts and parity sections matter here. The
side and principal restorations of one parent do not persist together
through the later principal payment.

## Pair-only beginning and the ordinary-loss test

The 28-birth alternate tape has losses at 17, 21 and 25 before the
probe at 28. The first two separate `(49,50)` and `(97,98)` as
opposite pairs. They stay idle. The first fresh independent six in the
descent from `Q` is `147–152` at birth 25. Single omissions give the
links on watches `(49,94)`, `(97,101)`, `(142,147)` and `(160,165)`.
The real spends of `h` and `G` remain through the relevant later
comparisons. The last link uses a fixed odd section of `147–152`.

In both tapes every tested loss after the fixed opening `h` has a
missing word with zeros on each triple containing either paid input,
checked separately for every such triple in the acting part. This
rules out an ordinary mixed triple containing either input even if
the physical relation has several valid descriptions. These are
finite checks of the two branch levels and the pair-only beginning.

The pilot took 0.51 seconds at 49,876 KiB peak resident memory. The
full run took about 8 seconds under a 512 MiB address-space cap. The
triple test uses a read-only traversal of the exact missing relation
for each requested cofactor. [Checker](another.py)

```sh
set -o pipefail
part=research/PAY-RETURNS-20261213-001/replay
timeout 30s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/another.py" --pilot >/dev/null
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B "$part/another.py" | cmp - "$part/another.json"
```
