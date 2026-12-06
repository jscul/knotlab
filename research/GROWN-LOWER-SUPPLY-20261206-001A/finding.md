# A connecting pair pays a further fresh birth on the existing J history

The first sponsor, original `a=0`, passes. After the ten accepted C writes, append `(0,11)+34`, `(11,34)+35`, then `(34,35)+36`, with a fresh third each time. Write 12 is the sole actual donor of `(34,35)`. All three writes pass the complete native check in the intact history, each of the four original omissions, and both earlier-source omissions. The intact C reading keeps its 126 words and both missing signs at each of the three new births. [Registration](preregistration.md) · [Exact receipt](../../artifacts/GROWN-LOWER-SUPPLY-20261206-001A/GROWN-LOWER-SUPPLY-20261206-001A-E001_connecting_pair/connecting.json.gz)

| Accepted birth | Held payer | Fresh third | Intact donor positions | Complete ternary projections |
| --- | --- | --- | --- | ---: |
| 11 | `(0,11)` | `34` | 5 and 10 | 6,545 |
| 12 | `(11,34)` | `35` | 41 | 7,140 |
| 13 | `(34,35)` | `36` | 42 | 7,770 |

Donor positions are zero-based. The literal cuts on original knots 5 and 10 each retain the other one as a donor for `(0,11)`. The other two original omissions leave both donors. The complete census of original sponsors before outcome grading has seven partners in order, `0, 1, 2, 18, 19, 21, 22`. Of these, `18`, `19` and `22` lose their sole original donor under cuts 9, 10 and 3 respectively. The stop at rank 1 left the other six connecting histories unopened. The closed pilot took about 0.014 seconds and the full ordered run took 1.08 seconds on one CPU. No random offers were drawn.

## Signed fixed-original comparisons

The C reading is `(0,2,11,3,5,7,33)` and the lost words are `0001111` and `1110000`. Its intact surviving words remain `0001110` and `1110001` at the archived complete original inputs shown below. Before the last write these are the possible values of `(34,35)`. After the last write the table adds `36`.

| Complete original | Values on `(11,0)` | Before birth 13 on `(34,35)` | After birth 13 on `(34,35,36)` |
| --- | --- | --- | --- |
| `0x7fe06f8` | `00` | `10`, `11` | `100`, `101`, `110` |
| `0x793fc05` | `11` | `00`, `01` | `001`, `010`, `011` |

The mixed payer admits both values of `36` at the same complete original. The equal payer has the sign opposite `11` and forces `36` to the value of `11`. In these contexts the two measured originals `0` and `11` agree, so `34` cannot vary while that context is held. The stronger two-variable comparison fails on every complete original in the selected signed contexts. A pair with both `34` and `35` equal to `11` would violate the retained second connecting knot.

All four original cuts still restore the same two C words. For the first sign the earlier left and right outputs are `29` and `32`. Each omission changes its own output and keeps the crossed output at 1. Both earlier source omissions also restore these words at the intact original inputs. [Both signs and complete witness states](../../artifacts/GROWN-LOWER-SUPPLY-20261206-001A/GROWN-LOWER-SUPPLY-20261206-001A-E001_connecting_pair/connecting.json.gz)

| Omitted original knot | First-sign complete original | Values on `(29,32)` |
| --- | --- | --- |
| `(0,11,21)` | `0x7de02fa` | `01` |
| `(0,11,19)` | `0x7f407f8` | `01` |
| `(2,11,22)` | `0x7be06f8` | `10` |
| `(2,11,18)` | `0x7f807f8` | `10` |

All seven matched C final comparisons, six earlier true/fresh comparisons and twelve nested C final comparisons pass with the connecting writes and their next use retained. Their true and fresh tables match their real reference histories on all seven measured names. The run compares 71 complete decoded tables, including the intact and omission readings after each additional birth.

## The paying contribution of the second birth

The matched fresh version of write 12 introduces a private `35` on `(11,34)` and introduces the real `c`, now numbered `36`, on `(11,35)`. Those two writes pass the native check. Actual birth 13 would need `(34,36)` to introduce the shifted `d=37`. It refuses with no donor. The matched true version keeps the pair and pays it. The second connecting knot therefore supplies a newly usable actual payer.

For every old state, including the four original restorations, choose `34` opposite `11`, choose `35` equal to `11`, and choose either value for `36`. This extends every old state through all three new laws. Forgetting the three fresh names recovers the exact earlier real relation. The legal payer and its new funding dependency have been earned. A second independent binding and an additional lower cause for the C losses remain separate obligations. [Source class and scope](../GROWN-LOWER-SUPPLY-20261206-001/instrument.md)

```bash
family=experiments/GROWN-LOWER-SUPPLY-20261206-001A/GROWN-LOWER-SUPPLY-20261206-001A-E001_connecting_pair
taskset -c 0 prlimit --as=3221225472 -- .venv/bin/python -B "$family/connecting.py" --pilot
taskset -c 0 prlimit --as=3221225472 -- .venv/bin/python -B "$family/connecting.py" --design ba9d9a1495e588665039dbe977892cd9e9155a34
```
