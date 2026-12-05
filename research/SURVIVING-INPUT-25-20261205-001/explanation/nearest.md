# Why the two deletions restore holder 27

The scored offer (5,27,30) resolves an actual choice at the same complete starting input. On input `0xdff0`, states `0x4800dff0` and `0x4000dff0` differ only at 27. Both were allowed with (3,22,28)=000 before the offer. Only the second remains afterward. Partners 5 and 30 already equal 1 on that input, so the choice that was lost would make the offered knot all equal. [Signed states and complete starting-input counts](nearest.json)

| Original inputs on each of the complementary triples 000 and 111 | Count per triple |
|---|---:|
| Both holder signs before, with one surviving afterward | 94 |
| Only the losing sign before, with every continuation on the original input erased | 141 |
| Only the surviving sign before, with some continuation remaining | 153 |
| Total distinct original inputs before the offer | 388 |

Across all 8,608 original inputs, including other values of the observed triple, the offer settles 27 on 658, erases all continuations on 1,324, and leaves 7,284 original inputs with at least one continuation. Every one of the 658 resolutions has complete before and after witnesses differing only at 27. [All input classes](nearest.json)

## The old quartet has two separate bypasses

On (3,22,28)=000 the missing new word has 27=1. The old quartet order is (3,22,28,24). Its previously forbidden word is 0001 and its allowed sibling is 0000. Both old words can restore the new reading in **each** single omission. The following counts are distinct starting inputs. The complementary sign has the same counts. [Full cut partitions and literal states](nearest.json)

| Omitted law, with (5,27,30) retained | Restorations through old 0000 | Restorations through old 0001 | Partners (5,30) at old 0000 |
|---|---:|---:|---|
| Birth 24, (5,22,28) | 258 | 182 | Only 01 |
| Starting knot (3,14,22) | 65 | 18 | Only 10 |

Removing birth 24 lets 5 become 0. On old 0000, birth 23 then requires 30=1 because its other two names 5 and 24 both equal 0. The new triple reads 011. Removing the starting knot instead retains birth 24, which requires 5=1. The new triple can then restore 27=1 only with 30=0, and reads 110. Reapplying the old quartet keeps both of these bypasses. A test that only asks for *some* restoration on old 0001 would have credited both omissions. [All complete restorations](nearest.json)

Even the entire intact five-name table leaves these bypasses invisible. The two quartets have exactly the same 14-word table after exchanging 24 for 27. Every one of the 26 words on (3,22,28,24,27) satisfying both quartets occurs. On uniform retained triples they force 24=27. Away from those triples the complete states `0x800c1ff` and `0x100c3ff` realize (24,27)=01 and 10 respectively. The omissions distinguish shared restrictions of the intact states from actual dependence of the new loss on the old forbidden words. [Whole-table comparison](nearest.py)

The forced pair 5=30=1 in the intact history can also be checked on just 16 earlier laws. Birth 24 forces 5=1. Suppose 30=0 in a state realizing the lost word. Births 21 and 8 and starting knot 13 then give 25=1, 9=0 and 14=1. If 8=0, births 11 and 10 force 15=1 and 18=0, violating birth 1. For 8=1, starting knot 27, births 6 and 16, starting knot 16 and birth 9 force 15=0, 4=0, 21=1, 13=0 and 10=1. Starting knot 4, birth 2 and starting knot 29 force distinctions 0, 6 and 19 to take values 1, 0 and 1, violating starting knot (0,10,19). Starting-knot indices are zero-based and births are one-based. These 16 laws suffice. The study did not minimize them. [Executable two-sign check](nearest.py)

## A remaining test of indirect use

The same scored offer creates a different opportunity at 302 complete original inputs outside the two measured triples. At each, the earlier stages allowed all four pairs (27,30). Afterward each name still permits both signs, but the pair equal to (5,5) has disappeared. For example, on original input `0xcff8`, 00, 01 and 10 survive, while 11 disappears. At this same input, a later lawful knot that omits 27 and fixes 30=1 would indirectly force 27=0. [All such inputs counted and example states](partner_reading.json)

There are exactly 200 unwritten triples of existing distinctions that contain 30, omit 27 and have a held pair. Each has exactly the same available paying pairs with or without (5,27,30). Of its own three pairs, only (5,30) omits 27, and birth 23 already held this pair. The count uses only written membership and held pairs. A bounded next study could test the whole-stage growth law on these offers in order, stop at the first settlement of 27 on one of the 302 surviving inputs that is released by omitting (5,27,30), or exhaust the 200 offers. No later offer was scored here. This asks whether two grown names can pass a choice onward. The preceding quartet still has two bypasses on the registered observation. [Syntax count](nearest.py)
