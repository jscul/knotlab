# Recovering the chosen products from each current record

The [frozen test](../instrument.md) compares two classifiers
on the same actual claims. The [replay](check.py) uses
the two [closed writing orders](../../WHOLE-CHOICE-20261211-001/repeat/replay.md)
through the finish of H(17,0). The stress check takes the
three corresponding prefixes around the H claim at 32.
It follows the same rules for delaying H until Q, the
complete R return and the X advances are ready.

Every query starts from the current unordered physical
knots. The decoder reads each completed maker and each
pending claim. One classifier asks for a making ancestor
with no direct or two-step occurrence. The other checks
the registered local conditions on the two makers and
their inputs. Each runs once using the two supplied
earlier lists and once with only the physical knots.
The second entry point recovers the first returned H,
the first chosen product and its one starting input by
the H(2,0) condition. It receives no earlier lists or
results. The ordering used for closure comes from the
decoded dependence relation.

Each recovered S goes into the same whole-binding
comparison over completed products. The unordered role
reader independently scores the actual claimed H pairs,
including pending ones, as well as the available guide
H pair. Only this score sees signal roles or counts.
The checker also permutes the actual names, reverses
the columns of the supplied lists and shuffles the
unordered knots at each query. The decoded claims,
recovered sets and offers move with the names.

| Start | Order | Prefixes checked | Exact guide offers | Exact silences |
| --- | --- | --- | --- | --- |
| Five knots | Ordinary | 440 | 22 | 418 |
| Five knots | Delayed H | 504 | 134 | 370 |
| Six knots | Ordinary | 440 | 22 | 418 |
| Six knots | Delayed H | 504 | 134 | 370 |

Both classifiers and both initialization modes agree at
all 1,888 prefixes in each representation. This includes
the 16 registered before-claim and pending checks at 8
and 16, the completed stages, every prefix of the prior
replay, and 12 extra prefixes around the claims at 32.
The 312 offers and 1,576 silences match the independent
score. There are 53,811,504 ordered-pair comparisons per
representation for one requirement set at each prefix.
Both startup paths repeat the same comparison. The [saved
results](results.json) give the actual names in S, the
selected pairs and each H–X pair at the before, pending
and finished stages.

In each before-claim comparison the latest X is absent
from S and its H pair is offered. Its first written claim
adds X to the recovered S immediately. The pending and
finished stages agree on S and both give silence. The
delayed history includes other uses before the claim,
so writing those uses leaves that X outside S.

The capped first-guide pilot took 0.422 seconds. The full
run took 18.858 seconds and peaked at 28,668 KiB resident
memory under a 384 MiB address-space cap. Run from the
repository root.

```sh
prlimit --as=402653184 -- env PYTHONPATH=tools .venv/bin/python -B research/WRITTEN-CHOICES-20261211-001/replay/check.py --pilot
prlimit --as=402653184 -- env PYTHONPATH=tools .venv/bin/python -B research/WRITTEN-CHOICES-20261211-001/replay/check.py
```
