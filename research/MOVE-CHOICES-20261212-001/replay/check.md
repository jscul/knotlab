# Both older senders replaced twice

Replay `1100` and `0110` from the eight-name seed through the first delayed input. Both pay zero at the fourth ordinary comparison. The two receivers are the original slots of (B_0,B_1). A single renaming multiplies the predecessor's names by 128 and leaves consecutive positions for the new names of each replacement. Both proposals are constructed and tested at each cut. The intact calculation then follows its sole permitted proposal. [Registered test](../instrument.md) · [Predecessor replay](../../COMBINE-CHOICES-20261212-001/direct_replay/check.md) · [Checker](check.py)

At the two terminal sixes take pairs 12, 34 and 56. Take all remaining common pairs of the old groups, giving 22 doubles in all. The last pair, on the side with two remaining original slots 1 and 2, gives the 23rd double. These writes use exactly the 46 available names of the two saved sender families and give 138 fresh names. Double all 69 pairs of this new supply. All 138 names are then spent, with 414 further fresh names in their place. At both replacements the receiver slots and every name outside the sending groups survive the writes. [Named replacements](control.json)

| Raw choices | First three reports | Sole permission before replacement, after 22, after 23, and after the further 69 | Pair paid after both replacements |
| --- | --- | --- | --- |
| `1100` | `100` | `1` | `(2678535,6400000)` |
| `0110` | `010` | `0` | `(2661383,6416384)` |

After the second replacement each proposal uses the first slot of the first successor of the selected first-generation six. At that cut the intact histories have 1,144 available names. Each has the same two proposed pairs, both with available inputs. The paid replacement supplies the ordinary calculation and its sole final result. That result supplies both prescribed deliveries into the following comparison. [Payments from fresh names](control.json)

## Controls

For each raw word, the replay with the first public report omitted keeps every other physical row of the retained path through the two uses in the following comparison. It keeps the exact same pair spent last. At each of the four tested cuts both proposed pairs work jointly and in either order after the omission. Paying either old-input proposal separately also completes the calculation and supplies both further uses of its corresponding result. The joint trial checks the two payments themselves. [One-row omissions and continuations](control.json)

Using the second slot of each new sending six preserves the verdicts. An extra double on the unused opening receipt preserves them too. In the first-report omission that extra birth restores the intact width of 1,144 names, with both old proposals still jointly possible. In a separate test on each intact path, withhold the delayed payment itself and make the same two deliveries from the interim zero. Either contradictory pair of deliveries from (B) can then be paid jointly. With the delayed payment made, just its corresponding (B) sender can make either delivery. [Slot, receipt and delivery controls](control.json)

Every trial uses the full named allowed relation. It conjoins the eight-place rule, forgets the inputs, tests K1–K3 and compares the result with an independent calculation from the two old orientations. The run covers the two specified raw words, their exact one-row omissions, and the controls above. The pairing and receiver correspondence are supplied. [Exact results](control.json)

## Reproduction

Run from the repository root, with the predecessor checker's dependencies in `.venv`.

```sh
set -eo pipefail
part=research/MOVE-CHOICES-20261212-001/replay
/usr/bin/time -f '%e s %M KiB' timeout 120s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 420s prlimit --as=1073741824 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/control.json"
```

The six-double pilot took 10.89 seconds at 88,488 KiB peak RSS. The first complete path took 41.42 seconds at 155,760 KiB peak RSS. The full run took 230.72 seconds at 233,728 KiB peak RSS. All runs used the one GiB address-space cap.
