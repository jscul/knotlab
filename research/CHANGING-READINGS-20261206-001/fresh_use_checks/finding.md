# The first fresh-use panel passes all paid and signed checks

Starting from the five-birth J source, grow 31 with **(0,11,31)** paid on **(0,11)**. Next offer 30 to **(11,31)**, writing **(11,30,31)**. This closes the reading on **(31,21,28,30)** from all 16 words to 14. The missing words are `0100` and `1011`. Every three-distinction projection stays open. The older reading on **(11,21,28,30)** misses `1100` and `0011`, respectively. Replacing 11 by 31 and reversing that slot's sign maps one allowed-word table onto the other. The use therefore preserves the signed reading kind. [Fixed menu](../fresh_use.md) · [Complete receipt](result.json.gz)

For `0100`, the new knot with 30=31=0 requires 11=1, so any return of that word reads `1100` on the old names. The old signed restriction forbids it. Omitting the source closing or either designated lower knot restores that same word. Reimposing just the old four-name reading in each cut removes every return. Global sign reversal gives the argument for `1011`. [Independent signed SAT checks](result.json.gz)

## Fixed original inputs

These are distinct **complete original inputs per sign**. The displayed sectors are for `0100`. Reverse both sector values for `1011`.

| Role | Values of (11,21) | Complete originals | Same-original sibling or mate |
| --- | --- | ---: | --- |
| Intact before the new close | `01` | 23,788 | Every input admits `1100` on the new reading after reversing only 31 and keeping 21,28,30 fixed. Reversing only 30 also works on every input. |
| Omit the source closing, keep the new close | `11` | 13,160 | Every input has an intact post-close mate reversing only 28, holding 11,21,30,31 fixed. Reversing only 30 works on 11,245 of those inputs. |
| Omit (0,11,21), keep both closes | `11` | 6,111 | Within this cut, every input admits either single reversal of 28 or 30 while holding the other new reading values fixed. |
| Omit (1,11,21), keep both closes | `11` | 11,149 | Within this cut, every input admits each single reversal of 28, 30 or 31 while holding the other new reading values fixed. |

The source-cut word `0100` has old word `1100`. Its intact mate at the same complete original input changes 28 from 0 to 1, giving new word `0110` and old word `1110`. The complete original input and the other four values from the two readings are held fixed in this comparison. The two lower restorations each violate their own omitted original knot and satisfy the other. Those restoring cohorts have their own complete original inputs. [Explicit complete assignments and signed counts](result.json.gz)

## Payments and stop

Both supplied offers pay in all 14 inherited chronological histories. These comprise the four literal histories, the earlier source's true and fresh controls on each of the three original rosters, and both lower true/fresh comparisons. The first common local anchor **(2,9)** passes the final true/fresh check on all 14. Each check uses the mapped actual payer and third, verifies the full native gate, and preserves the appropriate real allowed-word table. Explicit complete original and real states for both signs lift into all paid comparisons. [All paid histories and lifted witnesses](result.json.gz)

The menu has 25 signed panels, 23 with a spelling that pays in all three literal cuts. The first panel's first spelling passed every required check, so 24 panels remain unopened at the registered stop. Both new offers were enumerated on the fixed stage. [Order and stop receipt](result.json.gz)

```bash
.venv/bin/python -B research/CHANGING-READINGS-20261206-001/fresh_use_checks/check.py
```
