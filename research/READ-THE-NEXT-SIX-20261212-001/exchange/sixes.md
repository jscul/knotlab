# What the geometry misses and one count repairs

**Theorem.** One additional two-letter comparison suffices, together with the [exchange geometry](threshold.md), to identify every independent mixed-even six at every finite stage under the eight-name law. The geometry alone cannot do this. Even the answers to all current simultaneous trials together with that geometry can fail to predict what one birth will do to subsequent joint permission.

## The extra number

The threshold recovers every component. Within a component of six, first require zero comparison between every two names. Thus all permutations preserve its missing words. In any one pair count the share $u$ of **all current missing words** where those two letters differ. This is $(G_{01,01}+G_{10,10})/|H|$ in the [same two-letter calculation](proof.md#one-calculation-with-two-readings). No other letters are set. The six is a usable $E_6$ exactly when $u=8/15$.

Indeed, independence of the component in the missing list makes the local count uniform. Permutation symmetry, fixed parity, nonemptiness and complementation leave just the following possibilities, whether or not all occur. For weight $j$ count $2\binom{4}{j-1}$ disagreements out of $\binom{6}{j}$ words, taking impossible binomial coefficients as zero.

| Weights in the missing list | Count | Share with the two letters different |
| --- | ---: | ---: |
| 0 and 6 | 2 | 0 |
| 2 and 4 | 30 | 8/15 |
| All even | 32 | 1/2 |
| 1 and 5 | 12 | 1/3 |
| 3 | 20 | 3/5 |
| All odd | 32 | 1/2 |

Only the second row qualifies. Checking that the count is 30 would also work. A six of this kind necessarily has every pair interchangeable. This proves necessity and sufficiency without inspecting any past birth or supplying which six names to use.

## A single history where the distinction matters

Use the physical route in the [receipt](roles.json), numbering from 1 solely for replay. This is a legal example chosen to disprove sufficiency. No weighting of histories is inferred.

1. One birth from the seed gives two mixed sixes with odd total parity. Take three batches of three crosses. In each batch use the two oldest untouched sixes and spend one different name from each three times. Each cross shortens both mixed groups, adds a mixed six and reverses total parity. Both orientations of each spent letter require its own survivors to be mixed. Thus after ten births there are six mixed triples and five mixed sixes with even total parity.
2. Apply the [five births possible only at odd entrance](../../FIXED-PARENTS-20261212-001/criterion/proof.md#how-outside-writes-can-erase-the-difference) separately to each of the five sixes. Each can be odd simultaneously, with odd total parity on the six triples. Each resulting local list factors out, since at the surviving fixed odd parity the former exterior affects none of its choices. There have been 35 births.
3. In each triple spend two names together. Both orientations must keep the old triple mixed. The remaining single letter cannot do that if the used pair ranges over $00,11$. The spent pair must therefore be opposite, producing an independent mixed-even six. Each residual letter contributes the old triple parity plus one. Six such changes cancel in the total. The six survivors have **every odd word** independently of the other parts. All prefixes are legal by the two-completion test and the explicit nonempty final factors.

After 41 births there are 172 available names. The odd six is $(8,14,20,26,32,38)$. One of the six independent mixed-even sixes is $(219,220,221,222,223,224)$. Both have zero comparison internally and one half to every other name. Exchanging these entire groups preserves the whole named matrix. Their two-letter disagreement shares are $1/2$ and $8/15$.

Even knowing all **currently** possible families of disjoint trials does not remove this ambiguity. Every matching inside either six can be extended to a perfect matching. On an odd six give all three pairs opposite letters. On a mixed even six give two opposite letters in each of two pairs and equal letters in the third. Every independent combination of the three pair flips stays in the relevant list. Missing factors are independent, and a trial between different factors is already individually impossible. Thus the permutation preserves all these immediate answers.

## What happens after one birth

In either case spend the first two names, leaving four names $R$ and a fresh six $B$. From the mixed even entrance both groups must be mixed and their total parity is odd. From the odd entrance only $B$ must be mixed and the total parity is even. This follows directly by undoing the two old input orientations.

Try three disjoint meetings of three members of $R$ with three members of $B$. In the first list one choice of the three flips makes $R$ constant. In the second list keep the untouched triple of $B$ mixed and fit parity with the untouched letter of $R$. All eight combinations then work. Each proper subset works on both sides because at least two members of each group are untouched and the six has room to fit parity.

In particular a relabelling preserving the exchange matrix and every current answer changes the correct **prediction after a proposed birth**. Any account of the future that uses only those data fails on one of the two presentations. The extra count resolves this obstruction and identifies every usable six. We make no claim that the two numbers alone forecast all higher permissions. The [common-word condition](../criterion/proof.md#predicting-joint-permission-before-any-birth) uses the current missing list to do that.

## Replay

The [code](roles.py) conjoins each physical knot and forgets its two spent names. It verifies the full factor identity on all 172 available names for each of the seven sixes individually. The two comparison births and all twelve orders gave the predicted answers. All six third proposals on the mixed even entrance were refused with both inputs available. All six orders succeeded at the odd entrance. The first twenty births took 0.18 seconds. The full check took 2.64 seconds at 164,232 KiB and reproduced exactly under 512 MiB.

[Control fixed before replay](threshold-question.md) · [Inputs and outcomes](roles.json)

    set -o pipefail
    here=research/READ-THE-NEXT-SIX-20261212-001/exchange
    timeout 40s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B "$here/roles.py" | cmp - "$here/roles.json"
