# A single physical knot can be essential to a return

## Standard statement

Take a three-part medium of place-preserving links and ordered meetings, with
one distinction of each part in every knot. Assume the signs and alternating
odd places of the [meeting exactness theorem](../../MEET-STREAMS-20261210-001/proof.md),
private meeting names, and seeds on stream or middle blocks. For any selected
meeting occurrence there is one of its two fully private knots whose deletion
gives exactly the same individual stream and middle block readings as deletion
of the whole occurrence. The physical intervention retains all other knots
and all names. In particular, a block lost from the closure admits both
all-equal words after the intervention and all six mixed words before and
after. A block outside that loss keeps its reading. The signs and odd places
below apply to both media in the [instrument](../instrument.md).

## Nearest known result

The local meeting and its exact closure for an intact signed medium come from
the [meeting study](../../MEET-STREAMS-20261210-001/proof.md), including the
[referee's readings of inner blocks](../../MEET-STREAMS-20261210-001/referee-R1/report.md).
The new claim lifts deletion of one occurrence in that closure to deletion of
one fully private not-all-equal knot, while retaining the other knots of both
that occurrence and the rest of the medium.

## Local completion after deletion

Use the two exterior inputs in the physical order `I, J` and write the
exterior output `O`. The links are `I → x, J → y, z → O`, where

```text
x = (p,q,r),  y = (p,q′,r′),  z = (p′,q′,r′)
k₁ = (p′,q,r′),  k₂ = (p′,q′,r).
```

Each link `U → W` consists of the three not-all-equal knots whose
distinctions are `U` at one place and `W` at the other two. In an intact
meeting, an all-equal output forces `z` all-equal in the opposite letter.
The two private knots force `q,r` to equal the output letter. The shared
`p` then makes `x` or `y` all-equal. Consequently at least one exterior
input must be all-equal.

Let `s` be the sign of `I` and let `v=1−s` be the sign of `J` and
`O`. A mixed status of sign `s` is two copies of `s` and one
`1−s` at its assigned odd place. Number places `0,1,2`.

- If `I` has odd place 2, erase `k₁`. For both inputs mixed, set
  `(p,q,r,q′,r′,p′) = (v,s,v,s,s,s)`. Thus `x=(v,s,v)`,
  `y=(v,s,s)`, and `z=(s,s,s)`. The only equal pair in `x` is
  at places 0 and 2, and `I` at place 1 is `s`. The only equal pair
  in `y` is at places 1 and 2, and `J` at place 0 is `v`.
  Both input links hold. `k₂=(s,s,v)` holds.
- If `I` has odd place 1, erase `k₂` and interchange places 1 and
  2 in the preceding assignment. Now `k₁` holds.

In either case `z=(s,s,s)` is compatible with every assigned status of
`O`: `O` has at most one `s`, so the equal pair in any knot of the
output link must be `v,v`. The old local completions still hold. This fills
the only missing exterior status, where both inputs are mixed and output is
all-equal. It also permits a one-colour `z` when both inputs are mixed and
the output remains mixed.

With both inputs mixed, if `O=(v,v,v)` in any completion, the output link
forces `z=(1−v,1−v,1−v)`. The input links force `x,y` mixed. If
`k₁` is weakened and `k₂` remains intact, `y` mixed forces `p=v`,
`k₂` forces `r=v`, and `x` mixed forces `q=1−v`. Thus the deleted
triple necessarily has word `(1−v,1−v,1−v)`. The case weakening `k₂`
is its place interchange. Keeping the clause that forbids that word still
forbids the corresponding output word. Omitting only the clause that rejects
the actual witness admits only one of the two all-equal output words, when
the surrounding closure keeps both inputs made.

## Whole medium

Use the least closure of the seeds under the stream and middle links, the
three links of each meeting, and the meeting rule on its private `x,y,z`.
For a single-knot deletion remove only the selected meeting rule from this
closure. For a whole omission also remove that occurrence's three links.
No other rule depends on its six private distinctions. Both modified closures
agree on stream and middle blocks.

Every block in the corresponding closure is forced mixed by the surviving
local implications. For the converse, assign every stream and middle block
outside the closure a constant word in its sign. Assign every block in the
closure a mixed word with its sign and assigned odd place. The link test
holds by closure and the alternating odd places. Each intact meeting
admits a completion by the earlier local table. For the one modified
meeting use its original completion if available or the one above. In a
whole omission there are no constraints on its private distinctions.
Private completions can be chosen independently even where the two
reciprocal meetings use the very same exterior distinctions. This constructs
one allowed state on the entire medium, including the endless medium, with
all stream and middle blocks outside the closure simultaneously all-equal.
Taking the complement gives the other all-equal letter at every such block.

For an intact occurrence, the local table also permits `x` to be
all-equal exactly if `I` is all-equal, `y` exactly if `J` is
all-equal, and `z` exactly if at least one input is all-equal, for the
allowed exterior statuses. At the one-knot deletion the same `x,y` tests
hold and `z` is always allowed all-equal by the construction above and
the original local table. In a whole omission all its private names are
free. These facts give the exact individual inner block readings, though
different inner readings need not reach all-equal in the same state.

All six mixed words occur on every crossing triple. Assign the two parts
that carry opposite letters in the requested word those uniform letters,
and give the distinction in the third part the desired letter. Every
remaining knot then holds. These states together with the all-equal
witnesses give the six-to-eight change on the selected output and precisely
the blocks lost from the closure. An unaffected block retains the same
individual reading. No assertion about arbitrary simultaneous choices of
words on multiple blocks is needed.

## Signs and odd places

- With the separate counter, use signs `j mod 2` on `H,V` and
  `(j+1) mod 2` on `D,R,A,B`. A direct step of any non-`H` kind
  advances or lowers `j` by an odd amount and flips its sign. Assign
  these blocks odd place `1+(j mod 2)`. The two links of each `H`
  advance have a middle block of opposite sign and odd place 2 between
  main blocks of odd place 1. The counter meetings
  `V,D → R` and `R,H → V` have matching second and output signs,
  opposite the first. Both physical product meetings use `V` first,
  again with the opposite sign from both carrier kinds.
- With returns supplied by the products, give `H,V,P₀,P₁,Q₀,Q₁` sign
  1 and all other main blocks sign 0. Every step has two links through
  a separate middle block. Main blocks use odd place 1 and middles odd
  place 2 and the opposite sign. In both product meetings the first
  sign is 1 and the other two are 0. For the four ordered meetings for
  each `e` their triples of signs are respectively
  `(0,1,1), (0,1,1), (1,0,0), (0,1,1)`.

At the selected occurrences in either medium the missing knot is
`k₁` if `V` has odd place 2 and `k₂` if it has odd place 1.
The product meetings at one index have shared exterior distinctions and
disjoint private ones. The least closure has no rule giving a missing
input merely from reciprocal implications.

## A common solution with finite changes

In both media every distinction occurs in finitely many written knots.
There are finitely many meeting kinds per index and at most one predecessor
and one successor link per stream or middle block. Consider the common
split solution with parts `0,1,2` uniformly `0,0,1`. A part-0
distinction flips alone because all knots still contain the opposite pair
in parts 1 and 2. A part-1 distinction also flips alone because each of
its knots has a zero in part 0. To flip a part-2 distinction, flip it
to zero and set every part-0 distinction in one of its incident knots
to one. The edited knots disagree with the flipped zero and all other
knots still contain the opposite pair in parts 1 and 2. These are finite
changes in the same common solution. The argument also holds after any
of the physical omissions.

The individual reading with six mixed words passes K1–K3. Its proper
parts are full and it has an allowed state. Its reading with all eight
words fails binding. The finite-change witness supplies the source test
at the same solution for every distinction in these readings. This is a
statement about allowed-state relations and their source in the given
medium.

## Replay on finite restrictions

[The checker](check.py) exhausts 72 local status combinations with both
signs and both first-input odd places. It asks a separate allowed-state
solver about every registered block of the two restrictions. For a made
block it proves that the all-zero word is impossible. For the other
blocks it finds joint witnesses under the prescribed signs, one witness
for the stream and middle blocks and one for each of the three inner
positions. Complement symmetry gives the all-one word, and the split
states give the six mixed words. The independent solver agrees with the
closure on all 940 registered blocks of the `5 × 10` counter restriction
and all 5,505 of the `5 × 22` return restriction, before and after each
tested complete deletion. The checker also flips every actual distinction
from the common split solution. The largest supports in these restrictions
have size 8 and 10.

| Medium | Removed occurrence | Private knot erased | Stream and middle readings released | Remaining pulse indices in restriction |
| --- | --- | --- | --- | --- |
| Separate counter | `V,A → B` at `(1,0)` | `k₂` | 9 | 1, 2, 4 |
| Separate counter | `V,B → A` at `(2,3)` | `k₁` | 4 | 1, 2, 4 |
| Returns supplied by products | `V,A → B` at `(1,5)` | `k₂` | 177 | 1 |
| Returns supplied by products | `V,B → A` at `(2,14)` | `k₂` | 77 | 1, 2 |

Deleting all eleven physical knots of each selected occurrence gives the
same set of released stream and middle readings as the single deletion.
Deleting a redundant reverse changes only inner readings of the removed
occurrence. Deleting an occurrence where both inputs are unmade changes no
individual block reading. Each one-polarity deletion gives seven words
at the affected output and its first continuation. The canonical
`knotlab check` separately quantifies all witnesses on the raw piece
with the two seeds, the first counter meeting and its first continuation.
That continuation gives six, eight and seven words in the intact,
single-knot and one-polarity cases respectively. Only the eight-word
reading fails K1. All three pass K2 and K3.

The full [replay output](checks.json) records the tested descendants and
the source and projection checks. Run from the repository root.

```sh
PYTHONPATH=tools .venv/bin/python -B research/ESSENTIAL-RETURNS-20261211-001/logic/check.py
```
