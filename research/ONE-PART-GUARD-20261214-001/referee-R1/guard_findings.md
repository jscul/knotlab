# Physical guard check

**Uphold the construction at 4, 8 and 16 sixes in both expansion orders.** Literal replay from the eight-name seed gives a complete part on exactly the $6n$ terminal names. Its missing words are precisely the mixed words in every six with exactly one odd six, for a total of $32 n \cdot 30^{n-1}$ words. The calculation verified the entire relation by equality of Boolean decision diagrams, its exact factorization from the exterior, and every pair meeting within the part.

| Sixes | Birth before the cross | Within-part meetings checked per order | Part sizes after the cross |
| --- | --- | --- | --- |
| 4 | 46 | 276 | Two sixes and a sixteen |
| 8 | 74 | 1,128 | Six sixes and a sixteen |
| 16 | 130 | 4,560 | Fourteen sixes and a sixteen |

Birth 35 pays `(201, 207)`. The opposite pair `(151, 152)` is then separate. Birth 36 redeems it to the mixed-even six on names 219 through 224. Its next three doubles produce exactly one odd six. Each later seven-payment expansion doubles the three pairs of its chosen six, then forces the first output $B$ odd by doubling its first two pairs, crossing the first names of those two receipts, and paying $B_5$ with the second name of that cross's receipt. The two remaining outputs carry parities `00` for an even entrance and `01` or `10` for an odd entrance. The paying cross of two terminal sixes exchanges the location of the odd parity between them across its two backward completions. This leaves each spectator even and separate. The sixteen has two mixed fives and a mixed six at even total parity, comprising 27,900 missing words. [Physical opening and return](../../OFFERED-RETURNS-20261214-001/positive/proof.md#physical-opening-and-return)

With only birth 35 withheld, every other named payment through the terminal cross still goes through in all six checks. The redeemed six then admits both parities. The terminal projection admits the one-odd words from the even entrance and, from the odd entrance, the all-even words and the words with two odd sixes of different original double receipts. In each case a named meeting is lost at the terminal cross and survives that same cross with birth 35 withheld. For example, at 16 sixes with oldest-first expansion, birth 131 pays `(459, 465)` and the watched pair is `(543, 549)`.

The study's executed `build` uses the seven-payment expansion. Its introductory comment misstates the payment count and the parity effect. The record's `prepare(split=True)` at the redeemed six uses the same named payments as the oldest-first four-six build, with three initial doubles followed by one seven-payment expansion. Applying all ten payments again to one terminal six produces seven sixes with zero or two odd, as the control replay confirms. The discarded build's tape was unavailable for comparison. [Study implementation](../code/fanout_physical.py#L29) · [Study design](../instrument.md)

The two checked expansion orders yield the same actual guard up to renaming, including the choice of two groups for the cross. The mathematical counting rule under uniform first-name then partner within the family is invariant under that renaming. The two orders exercise two named preparations of the same relation. The check ends at the terminal cross and its comparison with birth 35 withheld. The companion referee assignments cover later successors and free histories.

[Checker](guard_check.py) · [Six literal replays and ten-payment control](guard_results.json). The one-core pilot took 1.91 seconds. The six-case check took 15.28 seconds at 543,444 KiB peak RSS. It reused the earlier literal diagram and the record's opening, with a separate record query at the two four-six cases. I compared the study implementation by inspection.

```sh
env PYTHONPATH=tools PYTHONDONTWRITEBYTECODE=1 timeout 240s taskset -c 10 \
  prlimit --as=8589934592 .venv/bin/python -B \
  research/ONE-PART-GUARD-20261214-001/referee-R1/guard_check.py --record-check
```
