# How using 30 settles 27

The earlier birth (5,27,30) forbids 27 and 30 from both taking the value of 5. The fourth offered next birth, (0,10,30), omits 27. When 0 and 10 both take the value opposite to 5, this later law forces 30 to take the value of 5. The earlier law then forces 27 to take the other value. Removing only the earlier law reopens 27 on the very same complete starting input. Among the 302 registered original inputs, this happens on 20. On four others only 30 settles, and on 278 the pair retains all three of its earlier possibilities. Every one of the 302 inputs survives. [Signed census](endpoint.json)

On original input `0xbcabc`, distinctions (0,10,5) read 001. The earlier allowed state `0x80bcabc` has (27,30)=10. The surviving state `0x400bcabc` has 01. These states differ only at 27 and 30, both of which must change. With the later law retained and the earlier law removed, `0x480bcabc` restores 11 by changing only 27 from the intact survivor. On complementary original input `0x7f43543` the corresponding states are `0x67f43543`, `0x2ff43543` and `0x27f43543`. The registered comparison selected the independently paid pair (1,18), whose values were 00 and 11 on the two inputs. [Complete states and exact minima](endpoint.json)

## The unpinned relation on four names

Before either birth the complete real history admits all 32 words on (0,10,5,27,30). Consequently starting from the two literal new laws gives the exact relation on these five names at each of the following stages. Each of the permitted five-name words has a complete physical witness in the receipt. [Literal constraints and raw witnesses](endpoint.json)

| Required births after the original prefix | Five-name words | Four-name words after forgetting 30 | Missing words on (0,10,5,27) |
|---|---:|---:|---|
| Neither | 32 | 16 | None |
| Only (5,27,30) | 24 | 16 | None |
| Only (0,10,30) | 24 | 16 | None |
| Both | 18 | 14 | 0011, 1100 |

For 0011, (5,27) requires 30=0 and (0,10) requires 30=1. The requirements reverse on 1100. All other words extend, and forgetting any of the four remaining names permits all eight triple words. The canonical checker on the literal ternary clauses with 30 as its existential witness confirms all three knot conditions. Each single-birth deletion restores both missing words. This establishes a four-name knot without fixing an original input and a separately observed indirect change on surviving inputs. [Canonical forgetting checks and all proper projections](endpoint.json)

## Why no third old constraint is necessary for either missing word

Fix one complete word on the four outer names. Let *S* be the values of 30 allowed by the whole older history at that word, with every other old name quantified away. Let *A* and *B* be the values separately allowed by the two later laws. These three sets suffice because the later laws refer only to the four fixed outer names and 30.

If deleting either later law restores the word, *S* meets *A* and *S* meets *B*. If both laws together exclude it, the three sets have empty common intersection. The two pairwise witnesses must therefore be different. There are only two signs, so *S* contains both, while *A* and *B* are opposite singletons. The two later laws already exclude the word by themselves. Removing any older law while keeping both cannot restore it. An older law may still be necessary for paying an offer or creating an earlier reading.

An exhaustive check of the 64 ordered subset triples gives exactly these two possibilities. The argument depends on the single binary distinction shared with the older history. With three possible hidden values, *S*={0,1}, *A*={0,2} and *B*={1,2} have three nonempty pairwise intersections and an empty common intersection. This is also possible with two hidden binary distinctions viewed together. It identifies a different test if three individually necessary constraints are sought for one missing outer word. [Finite subset check](endpoint.py)
