# Independent checks of the changed arrival schedules

Both starts reach 4, 8 and 16 using the earlier or later arrival at each choice in these schedules. The first advance of each selected product uses the arrival actually chosen for it. The fixed-guide schedules preserve the original hidden readings. When the schedule chooses a different V at 4, measuring that V restores the complementary exclusions and the omission results. Keeping the V at 4 ordinary preserves the original reading even with different V choices at 8 and 16. [Frozen comparison](../instrument.md) · [Literal results](results.json)

## Exact writes and offers

I built 12 chronological schedules, six for each start, using the closed writer for ordinary actions and its physical write format for the revised claims. I read the unordered prefixes through the independent static decoder. The decoder gave the recorded makers. The walk through the candidate V reached H, whose previous H makers gave the earlier requirements. The literal SAT test used the names of those requirements and the candidate input, with no candidate role or count in the formula for its binding. I also solved the exact premeeting trial on a copy of the stage for each chosen pair. Both tests gave the designated complementary exclusions at all 36 choices. A separate static read checked each pending claim and finish. Renaming and shuffling the first choice of every schedule preserved its tests. [Checker](check.py) · [Static decoder](../../WRITTEN-CHOICES-20261211-001/referee/check.py) · [Chronological prefixes](prefixes.json)

In the five-knot earliest example at 4 the selected pair is `(83,85)` with V at the first positive advance. Its two writes are `(83,85,86)` and `(86,1,87)`. The original arrival A(4,20) is still absent. The first advance of the selected product uses `(87,85)`, with output 155. The H and Q uses both read 87. When the guide V at 125 is later available, the pair `(125,87)` would make the missing A(4,20) if the reverse template were restored. The restored control can write `(125,87,126)` and `(126,1,127)` on a copy. The changed rule suppresses that template and the control rows stay outside the main schedule. The other start gives the corresponding case. [Choice and helper records](prefixes.json) · [Reverse control](results.json)

For the schedules with an earlier candidate already present, I saved its separate positive eligibility query before the chosen claim, together with the pending and finished prefixes in which the target is occupied. In the off-guide control A(4,14) and V(4,14) can make B(4,14) by the preserved ordinary meeting. The arrival there fails the revised input test and its widened trial also fails. A separate probe with the initial V of the current pulse can pass the literal widened trial when paired with the selected arrival. The rule supplies the requirement that V be a positive advance, and the fixed-guide version requires its guide counts as well. The first positive V advance passes and is used in the earliest variable schedule. These checks compare particular pairs. An equivalence for all presently eligible inputs and orders requires the growth proof. [Trial, off-guide and vacancy data](results.json) · [Pending and finished prefixes](prefixes.json)

## Hidden readings and cuts

I enumerated all words with each letter of a fixed, then joined the two signed tables. When the binding survives, its two absent words are complementary and the canonical test confirms K1–K3, including freedom of every proper part. When the old guide V is observed after a different V was used at 4, the complete hidden word set is free. [Signed tables](results.json)

| Schedule, in either start | Allowed with the old V₄ measured at 4, 8, 16 | Allowed with the chosen V₄ measured at 4, 8, 16 |
| --- | --- | --- |
| Fixed guide, ordinary, early or late arrival | 510, 2,046, 8,190 | 510, 2,046, 8,190 |
| Variable V, first positive advance or past the guide at 4 | 512, 2,048, 8,192 | 510, 2,046, 8,190 |
| Variable V, guide V at 4, first at 8 and past the guide at 16 | 510, 2,046, 8,190 | 510, 2,046, 8,190 |

Whenever the pair is absent, omitting either individual knot making any selected product through the target, or using it on H, frees both words. Omitting a constituent knot of a Q use keeps both words absent. Each query retained all other writes. When the full table was already free, the cuts preserved freedom. The results retain which values of a allow each of the two tested words after each cut. These controls concern the hidden observation. Chronological production of the return still uses P and Q. The observed interiors can already supply what the hidden reading requires from that return. [Per-knot cut records](results.json)

The old V measured at 4 cannot force either the first advance of that pulse or the advance past the guide. With the latter choice another V predecessor is still needed. The measured return interiors can regenerate later V streams, which explains the unchanged table when V at 4 is ordinary and later V choices vary. The finite schedules and literal tables test these cases. They leave general progress, recovery of old claims in arbitrary prefixes, and any probability claim to the corresponding separate proofs. The prefix file keeps `before`, `pending`, `finished` and `through` as lengths of the relevant initial row lists for checking against the primary unordered offer reader.

The pilot took 0.19 seconds and the full run took 5.59 seconds, with a peak of 37,088 KiB under the 384 MiB address-space cap.

```sh
prlimit --as=402653184 .venv/bin/python -B research/CHOSEN-ARRIVALS-20261211-001/referee/check.py --pilot
prlimit --as=402653184 .venv/bin/python -B research/CHOSEN-ARRIVALS-20261211-001/referee/check.py --prefixes research/CHOSEN-ARRIVALS-20261211-001/referee/prefixes.json > research/CHOSEN-ARRIVALS-20261211-001/referee/results.json
```
