# Independent affine-completion replay

The initial pilot evaluated the seven-payment clearing control,
all its matched replacements, the two previous four-payment
controls, and the terminal search through five. It took 0.03
seconds and 14,104 KiB. Depth six is the first at which full
replacement leaves enough other payments to spend at least five
slots of one earlier issue. The structural branching bound at
six gives fewer than 12,000 descendants of the 428 length-five
full-replacement tapes, with more prefixes from tapes completing
replacement later. Allowing up to 100,000 structural rows and
only the thin-issue rows for affine evaluation projects under 30
seconds. The depth-six pilot is limited to 45 seconds and 512 MiB.

The depth-six pilot took 0.09 seconds at 15,136 KiB. It reached
10,459 structural origin tapes and needed 530 affine completion
checks before testing the clear alternatives. A generous 50-fold
increase in candidate volume and a twofold increase in parity
assignments project under ten seconds through depth seven. That
run is limited to 45 seconds and 1 GiB.

A separate full-draw pilot priced the registered seven-payment
control and observer at the coupled positive opening. It also
checked 195 affine results against literal local projection
through four. It took 0.51 seconds at 28,652 KiB. The ten planned
full records give a working estimate under ten seconds. That
run is limited to 60 seconds and 1 GiB.

## Seven is the first matching length

The supplied seven-payment control clears at both entrances and has
nonempty support at every prefix. The 24 grouped fixed-suffix partner
alternatives represent 96 named choices. Nine grouped alternatives
also clear, nine make the response positive at both entrances, and
six refuse at the even entrance. No alternative copies. The earlier
four-payment controls reproduce a copy and an always-positive
response.

| Length | Full-replacement origin tapes before support tests | Thin earlier issue | Clear, legal at both entrances | Distinct changed-origin options | Copy versus clear |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1–2 | 0 | 0 | 0 | 0 | 0 |
| 3 | 1 | 0 | 0 | 0 | 0 |
| 4 | 21 | 0 | 0 | 0 | 0 |
| 5 | 428 | 0 | 0 | 0 | 0 |
| 6 | 10,459 | 530 | 30 | 180 | 0 |
| 7 | 315,384 | 45,259 | 1,578 | 18,364 | 120 |

At seven, 13,231 of the 18,364 distinct changed-origin options
are legal at both entrances. The 120 successful pairs of origin
tapes represent 1,742,601,600 named configurations. These are
coverage counts only. Before merging by the ordered list of
unordered birth-origin pairs, there are 28,407 grouped physical
alternatives at seven, including 7,980 same-origin changes. At six
there are 312 such alternatives, including 120 same-origin changes,
and 115 distinct changed-origin options legal at both.

The first witness uses the four common payments (1,2), (3,4),
(5,6), (7,8). The fifth pays (9,13) to clear or (13,19) to
copy. The exact same last pairs (10,25) and (11,12) complete
both histories. The final six is 43–48 in both. Both consume
all six original names and keep every prefix legal at either
entrance. The clear branch's output weights are 2 and 4 at
both entrances. The copy branch has weights 2 and 4 at even
entrance and 1 through 5 at odd entrance. Sequential literal
projection in the pricing replay agrees for both pure entrances.
The search receipt gives a paired named representative of every
matching origin-tape pair.

## Independent affine check

Fix the surviving words at the last payment. Undo each payment
with a free bit for its first old payer and the complementary
affine expression for the second, using the just-issued six's
parity plus one for their sum. This parametrizes all required old
orientations. A final word is missing exactly when every orientation
keeps each birth mixed, and keeps the original word mixed at the
specified original parity. The original parity is the final parity
plus the number of payments modulo two. An empty terminal set
remains a refusal.

For a birth with at least three survivors, fix a mixed word
of either survivor parity. For two survivors with odd parity,
choose opposite bits. With an even surviving pair choose one of
the two equal fillings. For zero or one survivor, the constant
pattern or patterns to exclude are prescribed. Whether the paid
slots can all realize an offending constant is a system of binary
affine equations. Eliminating the free orientations gives exact
conditions on the survivor parities alone. For the equal pair
one may choose the better of its two fillings because its only
effect on other births is its fixed even parity. The code tests
all surviving parity choices and both final parities without
materializing the full last relation.

This also explains the pruning. For a fully replaced odd source,
the original word is automatically mixed by parity. If every
earlier issue has at least two surviving names, each can be held mixed.
The fresh-spend budget \(2k-6\) is too small to leave exactly two
survivors on every one of the \(k-1\) earlier issues, since that
would need \(4(k-1)\) spends. At least one earlier issue with three
or more survivors can adjust total parity. Thus a mixed odd word
on the final issue always has a missing extension in that case.
Clearing requires an earlier issue with at most one survivor.

For a potential clear tape, each different partner in a matched
comparison must survive the full clear history and already
be present at the changed step. Otherwise the common suffix
would fail physically. The changed partners must be non-original
for both histories to replace all six. The comparison fixes all
other names and the later births. All eligible replacements
in one birth are interchangeable under a permutation fixing
the clear tape. Changes within the consumed partner's birth
give the same origin tape and preserve its response. The named
control retains these alternatives explicitly.

## Full draw

The released-even matched fork pays (47,51) or (51,57), each at
named price \(1/504\), with origin prices \(1/21\) and \(1/14\).
Both readout records refuse (86,93) after the common three. The
coupled-positive fork pays (17,21) or (21,27), each at \(1/378\)
by name, with origin prices \(4/63\) and \(2/21\). At the
identical final trial (56,63), clearing refuses and copying pays
at \(1/1326\) by name or \(1/221\) for the six matching slots.
The full coupled copy record by origins from that opening
weighs \(1/2387791938520468480\). Its named seed-to-trial record
weighs \(1/1515996799862578180498391040000\).

The seven-payment control leaves a refused last observer payment
at both openings. All three common observer preparations are
legal and both last candidates are living on every comparison.
The opening-matched permanent-parts rival offers the trial on
both witness branches and both openings. It matches the whole
menu at every named cut on the coupled copy branch, and first
diverges before the reader on the coupled clear branch. The
receipt includes every eligible name, degree, slot count,
named and origin price factor, exact first departures and
preparation. All ten main and control replays have zero stops.

The price calculation uses a separate literal weight projection
and the previously verified parity-kernel accounting for all
outside competition. It checks 195 short local tapes against
the affine calculation before pricing. The search completed in
7.25 seconds at 16,064 KiB. The price run took 1.14 seconds at
33,068 KiB. No length beyond the first matching length was run.

~~~sh
cd research/JOINT-FUTURES-20261215-001/replay
timeout 30s prlimit --as=536870912 python3 -B affine.py 5
timeout 45s prlimit --as=536870912 python3 -B affine.py 6
timeout 45s prlimit --as=1073741824 python3 -B affine.py 7 > search.json
timeout 60s prlimit --as=536870912 python3 -B price.py --pilot
timeout 60s prlimit --as=1073741824 python3 -B price.py
~~~

[Affine search](affine.py) · [All matched cases](search.json) · [Pricing code](price.py) · [Exact draw receipt](prices.json)
