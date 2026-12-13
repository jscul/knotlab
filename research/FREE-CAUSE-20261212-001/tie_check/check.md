# Same available states, different dependence on an earlier birth

The test starts from one eight-place knot. Spend `(1,2)` to make `A`, then
`(3,9)`, `(4,10)`, `(5,11)` to make `B,C,D` in that order. Spend `(15,21)`
and `(16,22)` before the earlier birth `e=(6,17)`. Each birth makes six fresh
names, starting at 9. Thus `e` makes 45–50 and releases the pair `(7,8)`.
Each of these two names loses its offers to every survivor outside the
pair. The literal trial `(7,24)` passes K1–K3 before `e` and fails K1
after it. [Test specification](../identities.md)

The swap `(12 18)(13 19)(14 20)` fixes the whole projected relation after
`e`. Applying the same swap after the continuation exchanges the relation
following `f=(18,23)` with that following `f′=(12,23)`. Both continuations
create 51–56, which the swap fixes. The checker permutes the exact decision
diagram and compares its root, so equality covers all words on available
names. In the raw record, `A` shares `1,1,1,2` names with four other knots
and `B` shares `1,1,1,1,1` with five. This rules out the exchange on the
unprojected prefix. The collections of these signatures also differ
after the two continuations.

To omit `e`, delete just the knot with names `6,17,45,…,50`. Keep the
literal later inputs and the output 51–56. Both later births still pass
K1–K3. Both actual continuations refuse their watched meetings, `(19,24)`
after `f` and `(13,24)` after `f′`. Omitting `e` restores `(19,24)`, while
`(13,24)` still fails K1. These verdicts hold for all six ways to meet
across the two surviving names of the chosen triple and the three
surviving names of `C`. Repeating with either of the first two available
slots from each input group gives the same result in all four slot
combinations. The knot from `e` supplies no input to either continuation.

| Reading | Available names | Offered pairs | Offers lost on still-available names |
| --- | ---: | ---: | ---: |
| Before `e` | 32 | 496 | — |
| After `e` | 36 | 562 | 56 |
| After `f` or `f′` with `e` | 40 | 632 | 60 |
| After `f` with `e` omitted | 36 | 630 | 0 |
| After `f′` with `e` omitted | 36 | 562 | 56 |

The different menu sizes after omission preclude any relabelling that
would identify the two omission results. The checker also compares every
allowed word at each table cut against an independent projection from the
raw knots. The present-state exchange therefore ties choices for which
the same earlier physical knot has different causal relevance. At the
cut after `e`, each named continuation has conditional weight `1/594`
under uniform first name then uniform permissible partner, and `1/562`
under uniform offered pair. The sample is finite and the eight births
after the seed are prescribed. Occurrence arbitrarily late and complete
spending of old names are separate questions.

## Reproduce

From the repository root, run the pilot with the baseline slot comparison
and then remove `--pilot` for all four combinations. The 512 MiB cap
covered the 0.43 s pilot (72,956 KiB peak resident memory) and the 1.07 s
full replay (72,532 KiB peak). [Checker](check.py) · [Exact results](results.json)

```sh
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/FREE-CAUSE-20261212-001/tie_check/check.py --pilot
timeout 60s prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/FREE-CAUSE-20261212-001/tie_check/check.py
```
