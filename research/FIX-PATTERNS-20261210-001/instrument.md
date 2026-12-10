# Is a set's hidden information a statistic of its fixing patterns? (pilot note; nothing was frozen)

**Question.** The fixed-names rate study's direction #1, picked by the coordinator: write a set's words as the union of fixing patterns, and test whether one statistic of the patterns predicts the set's bits on every prefix of every order, within 0.3 bit ([fixed-names rate](../FIX-RATE-20261210-001/decision.md)). The stand-in advisor gave a yes about 0.3. The coordinator asked for the pilot first: read it on the final stage, independent of order, and on stages counted once; if the odds look worse after the pilot, stop and take stock rather than extend.

**The decomposition** ([patterns.py](patterns.py)). S is names 100 to 115. Hold the word b of every name outside S. Then each knot constrains S as follows:
- **One name of S** (s with outside names u, w): it forces s to the other value when b sets u and w equal.
- **Two names of S** (s, s' with outside name u): it refuses s = s' = u's value.
- **Within S:** it refuses its all-equal words.

So S's words under b form a set P(b) given by single-name and two-name conditions, and S's words R are the union of the distinct P(b). A pattern records each name of S as forced to 0, forced to 1 or free, plus the outside name's value for each knot holding two names of S. The distinct patterns are enumerated with the solver. The knots holding two names of S number 3 to 26 on the 18 stages of the fixed-names study, and only W_8000017 has a knot within S.

**The pilot.** One history, A_7000008 (law A), in the law's order at 300, 600 and 1,200 names. [Pilot](pilot/), [maximal.py](maximal.py).

| Names | 300 | 600 | 1,200 |
|---|---:|---:|---:|
| S's words | 15,234 | 4,980 | 3,520 |
| S's bits | 2.10 | 3.72 | 4.22 |
| Distinct patterns | 78,754 | 45,058 | 27,048 |
| Distinct sets | 35,216 | 12,708 | 10,382 |
| Their union equals R | yes | yes | yes |
| Union bound over the distinct patterns, each counted once (bits) | −4.26 | −1.54 | −0.66 |
| Union bound over the distinct patterns, each counted once: its miss (bits) | 6.37 | 5.26 | 4.88 |
| Maximal sets (in no other) | 786 | 1,190 | 1,078 |
| Union bound over the maximal sets: its miss (bits) | 1.12 | 0.50 | 0.32 |
| Median size of a maximal set (words) | 16 | 4 | 2 |
| Median fixed names of a maximal set | 12 | 14 | 15 |

**What the pilot shows.**
- **The decomposition was checked.** The union of the patterns is S's words at every read (true by construction; this checks the reader).
- **It does not compress.** At 1,200 names there are more distinct patterns (27,048) than words (3,520). The maximal sets number 786, 1,190 and 1,078, with a median of 16, 4 and 2 words.
- **Neither union bound tried tracks S's bits within 0.3 bit.**
  - Over all patterns it misses by 4.9 to 6.4 bits.
  - Over the maximal sets it misses by 1.12, 0.50 and 0.32 bits in the law's order, so the miss is not constant across sizes.
- **The names sharing a knot with S nearly fix it.** They number 101, 153 and 243, and holding their word fixes a mean of 12.4, 14.2 and 14.5 of S's 16 names (each distinct pattern counted once). The patterns therefore describe S's words through those names' words, not through a few labels.

*Wording fixed on the referee's points before publication; the numbers are unchanged.*

**Decision.** The odds look worse than 0.3, so by the coordinator's instruction the line stops at its pilot and takes stock. No re-reading or counted-once read was run (not run, not a negative). Nothing was frozen: this note, the reader and the pilot outputs are the record.
