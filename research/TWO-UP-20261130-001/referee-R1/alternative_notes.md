# A fixed reading that binds through two layers

Three consecutive not-all-equal source knots suffice. Write their seven distinctions as
`x0,…,x6` with laws on `012`, `234` and `456`. At both layers apply exactly the same rule
`F(a,b;c) = majority(a,b,¬c)`. The third argument has a designated role. The readings below
use overlapping carriers, each chosen within the same bare chain.

| Middle distinction | Reading | Top distinction | Reading |
| --- | --- | --- | --- |
| V0 | F(x0,x2;x4) | P | F(V0,V2;V3) |
| V1 | F(x0,x4;x3) | Q | F(V0,V3;V4) |
| V2 | F(x1,x5;x0) | R | F(V1,V3;V2) |
| V3 | F(x0,x5;x2) | | |
| V4 | F(x4,x6;x1) | | |

The **54** allowed raw states give exactly the **18** middle words specified by
not-all-equal on (V0,V1,V2) and on (V2,V3,V4). Every one of the six allowed words
of each middle relation occurs. Separately removing source laws shows the first relation
needs laws 0 and 1, and the second needs laws 0 and 2. Each specified pair of laws suffices.
The second pair uses two source knots sharing no raw distinction. Each middle reading
uses all three members of its carrier across allowed single changes. For every choice
of middle reading and source knot, at least two fixed values of the knot leave both
values of the reading possible. [Direct counts](alternative_replay.json)

The two middle laws imply not-all-equal on P,Q,R. Write a,b,s,d,e for V0 through V4.
For P and R both to be 1 requires s=d, since if s=0,d=1 then P=0, and if s=1,d=0 then
R=0. With s=d these readings equal a and b. If a=b=1 and s=d=1, the first middle law
fails. If a=b=1 and s=d=0 then Q=1 requires e=0, violating the second middle law.
Complementing every distinction gives the corresponding exclusion of 000. The physical
word counts from 000 through 111 are **0, 10, 3, 14, 14, 3, 10, 0**. Each pair of
top readings is free. Both middle relations, the physical top relation and its derivation
from the two middle laws passed the canonical check in all **12** choices of contact.
[CNFs, witnesses and results](alternative_replay.json)

- Erasing either middle law in the abstract 5-bit system admits one state for each
  formerly excluded top word. Erasing each of the three physical source laws admits
  respectively **5, 2, 1** states for each formerly excluded word. Thus neither middle
  law alone explains this upper constraint, and neither middle relation alone needs
  all three physical laws.
- All three operands of each final reading are essential under single changes in the
  physical middle image. Every top reading resists replacement by any one weighted
  majority of the raw distinctions, even with arbitrary signs and weights. For each
  reading two allowed raw states giving 1 and two giving 0 have the same sum at every
  raw distinction. Their total weighted scores must then agree. [Three certificates](alternative_replay.json)
- On all 54 states, every signed literal and every signed majority of three raw
  distinctions gives **138** different functions after identifying complements.
  Exhaustive direct tests used all 138 single functions, all **9,453** different pairs,
  and all **50,881** triples whose image omits any complementary pair of words. **Zero**
  determine any of P,Q,R. This includes every constrained triple of the stated
  self-dual readings, since its missing words come in complementary pairs. For
  agreement readings, globally complementing the raw state preserves every agreement
  and flips each top value, ruling out determination even by all the agreements at once.
  [Direct determination tests](alternative_replay.json)

### On the four target lengths

| Knots | All allowed states | Middle words | Top words | Either missing word after erasing source law 0, 1, 2 respectively |
| --- | ---: | ---: | ---: | --- |
| 8 | 13,122 | 18 | 6 | 1,215, 486, 243 |
| 9 | 39,366 | 18 | 6 | 3,645, 1,458, 729 |
| 10 | 118,098 | 18 | 6 | 10,935, 4,374, 2,187 |
| 11 | 354,294 | 18 | 6 | 32,805, 13,122, 6,561 |

The direct enumeration also tested every other single law removal. All retain the six
top words. Each allowed prefix has three extensions per intact additional knot. To see
why stronger lower readings elsewhere cannot determine a top reading, restrict to the
valid extension taking every subsequent shared distinction equal to x6 and every new
odd-indexed distinction equal to ¬x6. Every signed majority elsewhere reduces to a
signed majority on the seven old distinctions or to a signed literal (repeated inputs
and opposite inputs simplify). A determining constrained triple would therefore occur
in the finite locality test, including cases that reduce to one or two functions.
The same extensions preserve each equal-sum certificate against weighted majorities
of the whole chain. These arguments apply on every longer bare chain. [All four direct replays](alternative_replay.json)

### Which choices matter

This is a further layer for one fixed ordered reading and one kind of relation, both
repeated. The raw chain supplies the laws. The investigator selects the carriers and
which argument of F is negated. The readings therefore establish existence with those
choices. Their selection by growth, feedback, frequency and further iteration remain open.
The four-clause test addresses a different reading. Even allowing an independent flip
of each reading's output, a single polarity choice for each raw distinction cannot
explain the new example. V0 requires x0 and x2 to have the same sign, while V3 requires
opposite signs.

With unsigned majority on three raw distinctions, **both 000 and 111 occur on every
triple of readings on a bare chain**, including overlapping carriers. To make three
outputs 1 choose two members per carrier to pin to 1. Such pins extend exactly when they
contain no source knot. Set unpinned distinctions to 0, then set the private odd member
of each all-zero knot to 1. No other law contains that member. Thus the only laws that
matter for this target are those wholly among the at most nine carrier members.
Consecutive runs of `k` wholly held knots use `2k+1` distinctions per run of length `k`.
The eight possible lists of run lengths are empty, 1, 2, 1+1, 3, 2+1, 1+1+1 and 4.
For each, pad to nine distinctions and enumerate all **95,284** triples of distinct
three-member carriers. In all **762,272** cases 111 occurs, and complementing gives
000. Repeated readings need fewer outputs to be 1 and are covered by adding an
arbitrary distinct third carrier in the padded test. This rules out even the first
not-all-equal layer with the unsigned rule. [Reduction and counts](alternative_majority_unsigned.json)

### Replay

Run from the repository root. The location and argument choices in the witness are
post-hoc. The search stopped at its first passing witness, on the sixth proposed pair
with the stated seed. The counts for those proposals do not estimate a frequency.
The direct replay contains the formulas themselves and independently checks their words,
deletions, single changes, locality and non-flattening. It calls the canonical checker
with all undisplayed variables quantified. With the settings below, the three-knot
replay took 0.74 seconds and the replay across all four lengths took 1.82 seconds,
using under 18 MiB. The unsigned timing pilot on three knots took under 0.01 seconds;
the eight shapes together took 0.42 seconds. [Search record](alternative_fixed.json) ·
[Replay pilot](alternative_replay_pilot.json)

```sh
ulimit -v 2000000
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tools
d=research/TWO-UP-20261130-001/referee-R1
.venv/bin/python -B "$d/alternative_majority.py" --knots 3 --out "$d/alternative_majority_pilot.json"
.venv/bin/python -B "$d/alternative_majority.py" --classify-unsigned --out "$d/alternative_majority_unsigned.json"
.venv/bin/python -B "$d/alternative_iterate.py" --knots 3 --pairs 12 --fixed-sign --exact-middle --distinct-supports --out "$d/alternative_fixed_pilot.json"
.venv/bin/python -B "$d/alternative_iterate.py" --knots 3 --pairs 1000 --fixed-sign --exact-middle --distinct-supports --out "$d/alternative_fixed.json"
.venv/bin/python -B "$d/alternative_replay.py" --knots 3 --out "$d/alternative_replay_pilot.json"
.venv/bin/python -B "$d/alternative_replay.py" --knots 8 9 10 11 --out "$d/alternative_replay.json"
```
