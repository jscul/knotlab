# A set's words split exactly into fixing patterns, but no simple statistic of the patterns tracks the set's bits across histories: the line stops at its pilot

**The question.** The fixed-names rate study's direction #1, picked by the coordinator, asked whether one statistic of a set's fixing patterns predicts the set's bits on every prefix of every order within 0.3 bit ([fixed-names rate](../FIX-RATE-20261210-001/decision.md)). The stand-in advisor put a yes at about 0.3. The coordinator asked for a pilot first, and said to stop and take stock rather than extend if the odds looked worse afterwards. They did, so the line stops here. Nothing was frozen. The [pilot note](instrument.md), the [reader](patterns.py), [maximal.py](maximal.py) and the [pilot outputs](pilot/) are the record. Refereed: confirmed with fixes, every number exact. [Referee](referee-R1/report.md)

**The patterns.** S is names 100 to 115. Hold the word b of every name outside S. Then:
- a knot with one name s of S forces s when b sets its other two names equal;
- a knot with two names of S refuses those two both equal to the third name's value;
- a knot within S refuses its all-equal words.

So S's words under b are given by single-name and two-name conditions. S's words R are the union of these sets over the b the stage allows. That holds by construction; the reader was checked against it, and the referee checked 600 held words by brute force with no mismatch. A pattern records, for each name of S, forced to 0, forced to 1 or free, plus the third name's value for each knot holding two names of S.

**The pilot.** One history, A_7000008 (law A), in the law's order:

| Names | 300 | 600 | 1,200 |
|---|---:|---:|---:|
| Names sharing a knot with S | 101 | 153 | 243 |
| S's words | 15,234 | 4,980 | 3,520 |
| S's bits | 2.10 | 3.72 | 4.22 |
| Distinct patterns | 78,754 | 45,058 | 27,048 |
| Mean fixed names (each distinct pattern counted once) | 12.4 | 14.2 | 14.5 |
| Union bound over the distinct patterns: its miss (bits) | 6.37 | 5.26 | 4.88 |
| Maximal sets (in no other) | 786 | 1,190 | 1,078 |
| Union bound over the maximal sets: its miss (bits) | 1.12 | 0.50 | 0.32 |
| Median words of a maximal set | 16 | 4 | 2 |

- **Why the union bound misses** (an identity, checked by the referee at 1,200 names). Summing the sets' sizes over the distinct patterns counts the distinct pairs of a pattern and a word of S. So the union bound misses by exactly the bits of the pattern that S's word leaves open: 4.9 to 6.4 bits here.
  - The same holds for anything held from outside S. A union bound tracks S's bits only when S's word nearly fixes what is held, which is the given-busy-names study's i.
- **The maximal sets miss by 0.32 to 1.44 bits** over 13 prefixes from 150 to 1,200 names (the referee). Their count is below S's words at every size, but at 1,200 names they hold a median of 2 words each.
- **A third statistic tracked on the pilot and failed elsewhere** (the stand-in advisor's candidate, checked by the referee after the stop). S's bits plus the mean free names per distinct pattern stays within ±0.14 bit of 5.69 over 13 prefixes of A_7000008. On five more histories:
  - Its level differs from history to history: 4.6 to 6.9.
  - Within A_7000009, W_8000013 and W_8000011 it drifts by 0.72, 1.05 and 1.00 bits, mostly between 300 and 800 names.
  - So it fails the line's test. The pilot alone could not have shown that.
- **Holding fewer outside names does better, but does not compress** (the referee).
  - Holding only the names sharing the most knots with S, the miss is 0.01 to 0.25 bit for one to four names, because S nearly fixes them.
  - Those held words are not fixing patterns, and reading them costs the same enumeration as R.

**So, the direction's question.**
- No: no statistic of the fixing patterns tracked S's bits within 0.3 bit across histories.
- The patterns describe S's words exactly, but only through words of the names sharing a knot with S, which fix 12 to 15 of S's 16 names.
- The given-busy-names finding already showed that the held names worth reading are the ones S's word nearly fixes.

**Not run** (not a negative): the re-readings, stages counted once, patterns weighted by the outside words that give them (no model counter is installed), and the other 12 of the fixed-names study's histories.

**Scaffolds.**
- **The pattern's form:** the forced, free and third-name entries over all names sharing a knot with S.
- **Each distinct pattern counted once.**
- **One history and one order.**
- **The 0.3-bit test.**
