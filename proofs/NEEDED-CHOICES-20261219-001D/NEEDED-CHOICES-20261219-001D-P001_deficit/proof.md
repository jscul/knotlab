# A nonzero loss on a whole product cannot be arbitrarily small

**Standard statement.** After at least one birth, take any product of independent mixed binary groups and unrestricted single bits, conditioned on the reached total parity. If even one tuple in this nonempty reference is absent from the missing relation, at least 1/4096 of it is absent. When the reference contains that relation, its nonzero deficit in bits is at least −log₂(4095/4096). This statement concerns actual tuples before any projection. It concerns the complement of the allowed relation.

**Nearest comparison.** The [joint D reading](../../NEEDED-CHOICES-20261219-001B/NEEDED-CHOICES-20261219-001B-P001_choices/proof.md) misses a fraction (32/62)^k of its product for arbitrarily large even k. The result here rules that out for a whole table with the specified reference. It uses only the [rank description](../../NEEDED-CHOICES-20261219-001A/NEEDED-CHOICES-20261219-001A-P001_word_loss/proof.md) and the elementary argument below. No assertion of optimality or outside priority.

## An atom bound

Use the uniform word measure in each independent factor. Before conditioning, let L be a linear map of rank r on the letters. Every attained value has probability at least 4^(−r). Fix a realizing word w.

On a mixed group of size at least three, each pair of positions unequal in w specifies an affine set of words in which those positions differ. This set is contained in the group and has probability at least one half. There are two such pairs with different linear forms. The two associated direction spaces together span every change in that group. For a mixed pair take the entire two-word affine set. For a single free letter take both values. In those cases use the span of the actual differences.

Begin with no factors selected and V zero. If some unselected factor has any possible change with image outside V, choose one of its displayed affine sets through w whose directions enlarge V under L. Add their images to V, keeping the selected set fixed. There are at most r selections. The chance that every selected factor is in its selected set is at least 2^(−r), by independence. Conditional on this, the selected images sum uniformly on one translate of V, since each value has equally many preimages. Whatever the unselected factors do, they change the sum only inside V. Thus the conditional chance of the target is exactly 1/|V| ≥ 2^(−r). Multiplication proves the bound. Fixed offsets and repeated readings change nothing.

## Apply it to growth

At a reference word absent from H, one of the individual conditions from the backward restoration proof fails. Keep its at most five readings and also the total. The total already agrees with the specified one. Every word in this joint event fails too. Its rank is at most six, hence its unconditioned mass is at least 4^(−6). Conditioning on the specified total cannot decrease this mass. A parity equation of a separate part, if violated, also counts as additional restriction. The bound remains a statement about the fraction lost *inside* a reference if H extends outside it. Using |H| as numerator of a deficit requires containment.

The argument uses a common complete word. At a projection every separate condition might be satisfied by a different extension, with no common extension. Nor is a partition intrinsic merely because its pieces are interchangeable. Repartitioning changes the reference and the hypotheses must be checked anew.

## Why this leaves a bounded positive cost open

On disjoint mixed sixes, excluding the all-odd triple independently m times costs at least −m log₂(1−(16/31)^3) + log₂(15/31) bits, even after conditioning on a feasible total made of these and other independent mixed sixes. The unconditional survival fraction is a product. Either total has probability at least 15/31, by leaving one six for last. This is the reason for the growing cost of the matched examples.

Overlap defeats that argument on prepared tables. Take free bits g and x₁ through x_m, with a last bit to set the total. Require g=0 or x_i=0 for every i. The allowed fraction of this **prepared missing set** within the parity class is (2^m+1)/2^(m+1), costing less than one bit. Every individual condition matters. The even total gives full single erasures of the complement. This does not construct it by growth. The example separates a bound based on rank alone from a bound using reachability.

[Small audit](../../../research/NEEDED-CHOICES-20261219-001/deficit.py) · [Counts](../../../research/NEEDED-CHOICES-20261219-001/deficit.json). The five-letter pilot through two readings took 0.02 s. Up to 41,664 triples on six letters per product, with at most 62 words, suggested under 30 s. The four larger products and the shared-bit control took 0.59 s together under 1 GiB. They include mixed pairs, singles, repeated readings and linearly dependent triples. These tests check the bound at small sizes. They do not supply the proof for rank six.

## Stronger independent bound

After registration the [independent referee](../../../research/NEEDED-CHOICES-20261219-001/review2/d/report.md) improved the uniform fraction to **7/2916**. Here is the extra argument. Subtract the target witness in each group's image. Grow a space V on which every sum of the selected factors' readings has mass at least 3^(−dim V), meaning the distribution has this lower bound at every point of V. Start at zero. If a remaining factor contributes outside V, consider its image modulo V before removing constants, of dimension e and with F fillings per value.

If every image value survives, its mass is at least 3^(−e). For e≥2 any surviving class retains at least half of its power-of-two size, and 2^(−e−1) ≥ 3^(−e). For e=1 check F=1,2 directly, then use (F−2)/(2F−2) ≥ 1/3. If some value disappears, F=1 or 2 and the remaining distribution is uniform with at most two holes. There is a nonzero change available, so e≥2. One parity takes value 1 on both holes, or on the single hole, since zero survives. Its kernel has dimension e−1, with point masses at least 1/(2^e−1) ≥ 3^(1−e). Lift the indicated space back together with V. For each desired sum, the new factor must fit its class modulo V, then the old factors supply the rest within V. Independence multiplies the bounds. When no more enlargement is possible, adding remaining contributions in V preserves the bound at zero.

Six readings thus cost at most a factor 729 before conditioning. Either the total is fixed, saving a reading, or its greatest probability is at most 4/7 by considering one unfixed factor (a mixed four attains 4/7). Dividing gives 7/2916. The unconditioned 3^(−r) is attained by reading the first two letters' parity on each of r mixed triples and requiring every reading even. Optimality of the conditioned constant for reached tables remains open.
