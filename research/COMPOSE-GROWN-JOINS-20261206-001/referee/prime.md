# Full-word losses and proper readings

This desk check concerns allowed words on distinct named distinctions. Fix any external assignment first, if the comparison requires one. Then take both before and after tables on the same free names. The result applies to widths five through seven and does not require any new growth history. [Canonical knot test](../../../docs/FOUNDATIONAL_THESIS.md#canonical-knot-test)

## Two exact tests

Let `R` be the after table on the binary names `V`, and let `w` be missing from `R`. Call the excluded word *prime* when every proper restriction of `w` has an extension in `R`. In literal terms, the clause forbidding `w` stops being implied if any literal is removed.

Dropping name `i` leaves just two possible full extensions of that restriction, `w` and its flip at `i`. The former is excluded, so the restriction is allowed exactly when the flip is allowed. Every smaller proper restriction drops at least one name and therefore has one such extending flip. Consequently a single lost word is prime exactly when **all of its one-name flips are allowed**. The signed pair needs at most twice the width in membership checks. When the after table is invariant under global complementation, checking one sign settles its complement.

This also gives an exact test for reconstruction from lower readings. Form the allowed full words that agree with every proper projection of `R` by intersecting the extensions of those projections back to `V`. It suffices to use the projections that each forget one name. The full words that survive this reconstruction and are absent from `R` are exactly the prime excluded words. A prime word therefore proves that the lower readings cannot recover the entire after table. A proper reading may still contain a restriction of its own.

K2 tests every proper projection for freedom. It holds exactly when **every** excluded full word is prime. Equivalently no two excluded words differ on exactly one name. Use K1 and K3 separately to check a restriction and coexistence. If the after table excludes exactly two complementary words from a full table of width at least two, the two exclusions differ on every name and K2 follows. If there are other exclusions, the test for the two nominated words covers only those words.

## A five-name counterexample with two outputs

Use order `(x1,x2,x3,r1,r2)`, with `r1` and `r2` the outputs. Begin with all 32 words and exclude these complementary pairs.

| Word | Complement |
| --- | --- |
| `00000` | `11111` |
| `00110` | `11001` |
| `01110` | `10001` |

The first pair is prime. Each remaining excluded word has at least two zeroes and two ones, so none is a one-name flip of either word in the first pair. Dropping either output leaves its entire four-name table free, since the only pairs of excluded words differing on one name differ on `x2`. Thus every projection retaining at most one output is free even with all three inputs retained. Dropping `x2` yields a missing word `0110` on `(x1,x3,r1,r2)`, and its complement `1001`. This proper projection retains both outputs and fails K2. Appending one or two zeros to the three left-hand words and taking the whole complements gives the same counterexample at widths six and seven. These are finite tables used to distinguish logical tests.

## What was already present below the close

Let `R0` be the before table and `R1` the after table, with `R1` contained in `R0`. Every proper projection is unchanged exactly when every **newly** excluded word is prime in `R1`. If a proper projection shrinks, extend one of its lost words to a full word in `R0`. That full word was lost and its proper restriction cannot extend after the close. Conversely, a proper restriction of a newly excluded word was present before, so if it is absent after the close the corresponding projection shrank.

To see the distinction from K2, use the five-name example with the last two complementary pairs already excluded before the close. Removing just the first pair now leaves every proper projection unchanged. The four-name reading that forgets `x2` remains constrained. A before/after unchanged-projection claim only accounts for new losses. A claim about keeping one output with the common inputs tests just those projections and leaves proper projections retaining two or more outputs unchecked.

Fixing every original distinction can expose a restriction hidden when the other original values are allowed to vary. In the previous five-birth study, the globally measured four-name table loses exactly two complementary words and passes K2. On 7,250 fixed complete original inputs, the pair of grown readings instead goes from four words to two, fixing the first grown reading. The conditional and global conclusions apply to different tables. The projected table by itself gives no information about which earlier growth histories or lower deletions produced it. [Original-input census](../../CHANGING-READINGS-20261206-001K/independent/finding.md#five-births-suffice-when-both-measured-distinctions-also-grow)
