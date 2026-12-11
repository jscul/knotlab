# Which written pairs count?

**Theorem.** Consider a finite stage of either version of the [growth rule](../PRODUCT-HELPER-20261211-001/instrument.md). Once we know the two making inputs of each completed product and the pairs in the claims, the test below finds exactly the written claims of the form

    H at T with the selected X at T, for T = 2, 4, 8, …

It finds them even while a claim awaits its finish. It inspects at most **three generations of making inputs** from the members of each pair. It has no test for a count, a role or a previous choice. The names H, X and the counts are for the proof. The [other proof](proof/proof.md) gives a separate recognition test following indirect uses, whose lengths can grow.

This is a uniform result about a specified family of written records. The law supplies the forms of the actions. The earlier [whole binding reader](../WHOLE-CHOICE-20261211-001/recurrence.md) already gives the choice if someone keeps its earlier requirements. Here we recover what that reader would have kept, all at once. [Prior work](prior_work.md) · [Design](instrument.md)

## A test on the two inputs of a claim

Use the [simultaneous reading of the written knots](proof/proof.md) to identify the original thirds, the completed products, the two making inputs of each product and every claimed pair. The finish is a separate knot. Reading the two inputs of a pending claim therefore does not require its output. No ordering of claims is part of this information. At the single initial knot or at any stage before a first finish, there is no pair of completed products and the answer is empty.

Write L(z) when z is a completed product and one of its two making inputs directly helped make the other. Original thirds never satisfy L. In a separate calculation on each claimed pair try both orientations h,x. Keep it just when all of the following hold.

1. Both names are completed products. Neither satisfies L. Neither directly helped make the other.
2. Both making inputs of x satisfy L.
3. At least one making input u of h is a completed product for which L(u) fails, and **at least one** of u's making inputs is a completed product.

These conditions only compare identities in the record. For L(z), inspect the making inputs of z and their own inputs. For L on the inputs of h and x, go back one generation further. No inspection of earlier inputs than these is required once the productions are known. Decoding all productions, scanning all written pairs, and the later comparison of whole bindings can inspect the entire stage. This three-generation bound does not apply to them. In particular, it gives no fixed bound in co-knotted steps on the entire procedure.

## Why the intended pairs pass

Fix any surviving interpretation of the stage for the proof. Use the [list of operations](../ESSENTIAL-RETURNS-20261211-001/supply/proof.md#1-allowed-states-including-a-missing-knot) with the [actual making inputs](../PRODUCT-HELPER-20261211-001/instrument.md). The [two supplies](../PRODUCT-HELPER-20261211-001/supply/proof.md#the-two-supplies-at-every-pulse) classify possible products even when some advances are still missing. In particular the selected X at T is made at a meeting. Its incoming A or B, denoted Y, is an arrival by advance at every T from 2 on. The other input of X is the V at that same meeting.

**Ordinary advances.** Except for H, an advance of a noninitial signal uses that signal with one of its own actual making inputs. The output therefore satisfies L. An advance of an original third uses two original thirds and its output fails L. These assertions use the actual producer even where more than one way to obtain a target would have been possible.

**The x side.** At the selected meeting the V has already advanced at least twice. Y arrives by advancing the product from the preceding selected meeting, at least once. Thus both satisfy L. The final V advance uses two V names. The arrival uses A or B names. Neither V nor Y directly made the other. Consequently X itself fails L.

**The h side.** At T = 2 the inputs of H₂ are H₁ and X₁. The former uses two original names and the latter uses the original A and a V that has already advanced. Neither made the other. X₁ fails L because that final V has two V inputs. X₁ has a completed input, as required by condition 3. For larger T, the inputs of H at T are the preceding H and an interior R. That R is an advance with R inputs or, at its first advance, R and Q. The preceding H was made with a product or R of smaller first count. Neither of the two inputs directly made the other.

The H just before T is itself made from two completed inputs. It fails L as well. For T = 4 it is H₃, made from H₂ and X₂, neither an input of the other. For T at least 8 it is made from an earlier H and an interior R, with the same direct-use exclusion. This supplies condition 3. Finally H at T and X at T are never direct inputs to one another. The former must already exist for the V of this meeting to be made, and the latter has inputs V and Y. The reverse orientation fails since both inputs of X satisfy L. Each intended pair passes once.

## Excluding every other pair

* **Advances.** An advance of an original third lacks two completed inputs. All remaining non-H advances have one input that made the other. The first H advance with a selected product, at 1, has H₁ and X₁ as inputs. Neither has two inputs satisfying L. At an interior H advance the R partner is itself advanced from a noninitial R, so satisfies L. The supplies theorem leaves no other H advance.
* **Meetings involving V.** The V that meets A, B or G has already advanced at least twice. It satisfies L. At the terminal meeting making a new V the terminal R has advanced at least once and satisfies L. This includes the first return.
* **Meetings making Q.** P begins where G meets V. Away from that beginning, the P in any such meeting is an advance satisfying L. At the beginning, Q uses the selected X and P. At 1 both X and P have an original input, so neither can be x. From 2 on, X has two inputs satisfying L, so it cannot be the h of condition 3. P is made by the advanced V and a G. That G is either original, made from two original thirds, or advanced from a noninitial G and hence satisfies L. None of these three possibilities can supply the u of condition 3. So P cannot be h either.
* **Meetings making R.** Q meets G only at the beginning of that P and Q supply. There Q has to be made from P and the selected X. X fails L. Thus Q cannot have two inputs satisfying L. G is original, made from originals, or satisfies L itself. It too cannot play x under conditions 1 and 2.

This exhausts the written pairs under either start. The same reasoning applies if the last claim has no finish. All claims use previously completed inputs, whose makers cannot change. A pair is classified by its own two inputs, regardless of how often either has taken part in other claims.

## Why the details matter

The [tests with individual requirements removed](controls.md) exhibit all three failures on actual legal pairs. At count 4 the pair making Q would be accepted if the unmarked input of h could have been made from originals alone. The first Q advance at 8 would be accepted if direct use were allowed. At 7 the interior R would be accepted if x itself could satisfy L. Some false pairs can even repeat a correct product with the wrong partner. This is why the comparison scores actual pairs before taking their products as a set.
