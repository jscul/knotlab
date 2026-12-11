# Replay of the single-write rule and first producers

This replay starts with the five physical knots specified by the
[instrument](../instrument.md). The seven names are the two shared
distinctions `a,b` and the five distinct primary distinctions. `A(1,5)`
and `G₀(1,5)` have different names despite their matching counts.

## What was written

A completed block offers its fixed advance and the registered meetings
whose two inputs are complete at its counts. The pending list holds only
these offers or unfinished writes. The first eligible offer to claim an
absent output reserves that output until completion. A started occurrence
writes one knot on each turn. The final fresh distinction completes the
output. A competing offer is ignored once the target has been claimed.
No order tests for a doubling, a return, or a later product.

The replay checks that each pair named by a write consists of two
distinct names from the old relation and that its third name is newly
introduced. For any old assignment the new bit can be opposite the common
old bit if the old pair agrees. If the old pair disagrees either bit
extends the assignment. This establishes conservation for every write,
including when two or more occurrences have unfinished claims. The code
also enumerates the full old relation and its projected successor at the
first six physical writes of every replay order.

The tested orders are FIFO, LIFO, a shuffled pending list with seed
`20261211`, and orders giving priority to advances or meetings. The last
two use the sum of the target counts and then the counts to break ties.
These orders finish every accepted claim inside the finite test bounds.
Each tested finite schedule can be followed by a fair queue on the
unbounded domain. The finite limits only postpone work beyond them.

## Interventions on the frozen medium

To test a cut we omit just `(c,f,d)` of a recorded product meeting.
All later names and constraints remain in place. A repair adds one seed
knot `(a,b,r)` on an already written target. No cut or repair changes
which occurrence got a claim. The check solves both truth clauses of
each retained knot and queries all eight words on each selected target.
It separately computes the least closure of all rules in the bounded
domain, including offers that lost their claims in the written medium.

For each of the selected products `B(1,5)`, `A(2,14)` and `B(4,20)`,
read the product, the next pulse and the pulse after it. All five tested
orders give exactly these word counts.

| Intervention | Product | Next pulse | Pulse after that |
| --- | ---: | ---: | ---: |
| Intact | 6 | 6 | 6 |
| Cut the private knot | 8 | 8 | 8 |
| Cut and seed the next pulse | 8 | 6 | 8 |
| Cut and seed the product | 6 | 6 | 6 |

The same readings follow in the full bounded closure with all rivals
permitted. The exact six-word set contains all four words with unequal
shared letters and both words with equal shared letters and an opposite
third letter. A release allows both equal triples too. The independently
read intact physical knots all have precisely the mixed set. Running
`knotlab check` on the two observed relations confirmed K1–K3 for the
six-word set and loss of K1 for the eight-word set.

Omitting the private knot from the unselected product `B(2,8)` releases
that target. Dropping the first knot of the unrelated advance from
`V(1,12)` to `V(1,13)` releases the latter target. Each control leaves
every measured selected product and pulse made. The reverse meeting of
the first product cannot be cut in these records. Its target is the
already supplied seed `A(1,5)` and it writes nothing.

## Where the first producer matters

At `(4,26)` there are two producers of `Q₀`: the advance from `(4,25)`
and the meeting of `B(4,26)` with `P₀(4,26)`. After cutting the selected
product at `(4,20)`, both meeting inputs remain made in every version.
The meeting keeps `Q₀(4,26)` at six words when it was the first producer.
The advance leaves `Q₀(4,26)` at eight words when it was the first
producer, since its preceding supply depended on the lost `B(4,20)`.
The comparison with all rivals keeps `Q₀(4,26)` at six. FIFO and LIFO
make the two different claims without a special rule for that count.
This establishes order sensitivity of a post-cut reading even though the
intact primary sets are equal.

## Reproduction and scope

From the repository root, run the [checker](replay.py) with
`.venv/bin/python -B` and inclusive bounds `--imax 16 --jmax 58`.
The [retained results](check.json) give the physical counts, recorded
producers and direct readings. The smaller unit at `(2,14)` ran in 0.22 s
and `(8,30)` in 3.00 s. The retained run at `(16,58)` took 19.97 s and
29,648 KiB peak resident memory under the same 256 MiB virtual memory cap.
Every tested order supplied the same 711 primary blocks. The FIFO and
priority orders wrote 2,092 physical knots, including the five seeds.
The LIFO and shuffled orders wrote 2,091. The most unfinished claims
observed at one time was ten.

This is a V1 comparison between physical allowed-state queries and a
separate finite forward closure. The state-projection argument applies to
every physical write of the rule. The replay of cuts and repairs concerns
the displayed finite tests. The comparison uses the supplied tags,
shared names, ordered templates, checked availability and claim records.
