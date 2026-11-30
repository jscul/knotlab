Nothing was run; everything below is by hand and `unverified` unless marked. The hivemind entry is added and nothing else was touched.

## 1. The six classes (S2)

On six three-place knots a strict triple uses all nine distinctions, one of each block at every knot. 000 is allowed exactly when three distinctions, one of each block, between them touch every knot once (set those to 1). The six non-constant words always occur (set one block to 1).

| Class, by pairs of knots sharing two distinctions | Strict partitions | Bound | Every law needed |
| --- | --- | --- | --- |
| 0: three knots each meeting each of three others | 2 | 0 | – |
| 0: two rings of three joined knot to knot | 1 | 0 | – |
| 1: `(0,1,2) (0,1,3) (2,4,5) (3,6,7) (4,6,8) (5,7,8)` | 2 | 2 | 2 |
| 2: ring of six, one distinction across | 4 | 0 | – |
| 2: two halves joined by one distinction | 0 | 0 | – |
| 3: the stock-take's | 4 | 4 | 4 |

- **Counterexample to "only the stock-take's":** the one-pair class with blocks {2,3,8}, {0,4,7}, {1,5,6}. No one-of-each-block choice touches all six knots (nine cases checked). Dropping law `(0,1,2)` admits ones at 3, 4, 5, and each of the other five laws has a like witness.
- **Why a pair sharing two matters:** it forces the two knots' third distinctions into one block, which is what removes the three-distinction choice. Both classes without such a pair have one (in the second, the three joining distinctions). The pair is needed at six knots but is not enough, as the two-pair classes show.
- **Support in the record:** the referee's 432 minimal six-law covers in `local_strict.json` should split 108 (stock-take's class) and 324 (one-pair class). I counted both by hand and they sum to 432; classify the file to confirm.

## 2. The 171 (S3)

Prediction: none under either law, so none with a birth needed.

- **Four and five knots (32 stages):** nine read distinctions are 18 holdings, at most three a knot, so at least six knots. This is a plain count.
- **Six knots (117):** every knot holds exactly three read places. Any unread distinction admits 000: give it 1, the other unread 0, and cover the other four knots with read distinctions of different blocks. No six-knot row in `out/one_fewer_*.jsonl` is all three-place (`checked` by search).
- **Eight and nine knots (22):** this rests on the referee's enumeration (no minimal cover holds a read distinction once). On a closed connected stage the cover is then the whole stage. So unread sharing has no cycle, the trees number knots + 9 − distinctions, and every law is needed.
  - Fewer than four trees fail at nine knots or fewer, and four fail at eight; that removes 21 stages (13 to 15 distinctions).
  - Census 61 (eight three-place knots, 12 distinctions) falls by cases. This is the longest hand argument and the first place I would expect a hit if I am wrong.
- **Ingredient:** a closing birth of three parents on a start that already holds two knots sharing two distinctions, i.e. the one-pair class less a knot off the pair, for example `(0,1,2) (0,1,3) (3,6,7) (4,6,8) (5,7,8)` closed by `(2,4,5)`. The stock-take's class cannot be grown, since each of its knots shares two distinctions with one neighbour and a birth shares one with each parent. Such starts are in the census (multiplicities 1 or 2, `forbid.py` 64–84, `checked` by reading), and the cuts do not close them this way.
- **Conjecture:** the two six-knot classes are the only connected closed stages with a strict bound triple.

## 3. Merging

Yes, and more strongly than on census starts. By the referee's elimination, a tree of v knots needs v + 2 fixed places to constrain anything. Two fixed distinctions supply at most four, and the one case left (two knots sharing three) is always satisfied. So any two distinctions take all four value pairs at every stage with three or more distinct places a knot and at most two holders, open or closed. Merging by ties never fires, so it cannot close a stage or make the doubled pair. This does not cover a merging law defined on readings, which can be tied.

## Checks

1. S2 must print 6 classes with pair counts 0, 0, 1, 2, 2, 3; anything else means the isomorphism test mishandles parallel links.
2. On every closed row of S2 and S3, "strict bound triples" must equal "with every law needed", and in S3 also "with a birth needed". A mismatch faults the referee's enumeration or `laws needed`.
3. Positive control for S3: `hits` on the built one-pair system with `n_start=5` should give 2 triples, both needing the birth.
4. To settle the conjecture, rerun the referee's cover enumeration with every read distinction used twice; it is finite, at most 16 knots.