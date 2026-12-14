# The 75 undivided choices and their next payments

At the specified twenty-two-name cut from birth 35, exactly 75 of the
231 paid pairs leave a whole twenty-six. Across those 75 choices, we
checked all 325 next local pairs, a total of **24,375 named routes**.
Exactly **15,780** second payments lose a surviving meeting. Each of
those losses is directly reached from 35. All retained payments on the
35 omission are legal. The 15,780 payments give **16 new marked
kinds**, numbered 134–149. [Fixed limits](../instrument.md) · [Earlier named cut](../../AFTER-TWENTY-20261214-001/ranks/remaining.json) · [Complete catalogue and route ledger](discovery.json)

| Missing words in the 26 | Undivided first choices | Reached next pairs per first choice | New types |
| ---: | ---: | ---: | --- |
| 18,828,288 | 30 | 220 | 134–138 |
| 17,748,000 | 6 | 204 | 139–141 |
| 17,409,600 | 24 | 204 | 142–145 |
| 19,031,040 | 15 | 204 | 146–149 |

Every first pair in the twenty-two was tested individually. After each
of the 75 undivided choices, the 325 legal second pairs were represented
by 15 pair orbits. The checker verifies that transpositions within a
physical supplier's still-available names preserve the actual
twenty-six-name relation and the whole retained omission. Each orbit
stands for its exact number of named pairs. For each one the checker
forms the actual child relations, finds the lost meetings on their
surviving names, and checks those same meetings on both sides of the
later payment with 35 withheld. The paid preparations themselves lost
no surviving meeting, and the undivided first payment leaves all
surviving meetings in its whole part. Thus 35 is the sole possible
earlier issuer on these prefixes. [Enumeration and whole-table matching](scan.py)

| Inputs to the second payment from the first payment's new six | Named choices | Reached losses |
| ---: | ---: | ---: |
| 0 | 14,250 | 9,660 |
| 1 | 9,000 | 6,120 |
| 2 | 1,125 | 0 |

The catalogue compares the entire prepayment relation and the paid
pair under one name map. Only earlier types of width 26 can match
these second payments. The saved catalogue includes all 134 previous
kinds, with the guard-cross twenty recorded as 133. Each new kind
has an actual named path from the seed. The raw physical checks for
all sixteen agree on the recorded watch before and after the second
payment and on both cuts of the 35 omission. [Earlier catalogue scope](../../AFTER-TWENTY-20261214-001/ranks/proof.md) · [Literal witnesses in the ledger](discovery.json)

## What the path costs

The specified five payments following 35 reach the twenty-two with
probability $1/3263799825$ under the eligible-first-name drawing.
There are 38 names in the whole family at that cut and 42 after the
next service. A particular first pair has probability $1/399$, and a
particular second pair in the resulting twenty-six has probability
$1/525$ on the next whole-family service. Thus each of the named
routes has probability $1/683684468341875$ from the stated start at
35. The mass of all reached losses in the registered search is
**$1052/45578964556125$**. The ledger multiplies the exact route mass
by the number of named routes for each type.

The local menus alone have 231 and 325 pairs. Choosing within only
those menus would give probabilities $1/231$ and $1/325$ per pair.
The whole-family bill also pays the competition from the separate
sixteen. The sufficient event specifies services six and seven of
the family of 35, after the five prescribed services. The physical
replay places them at absolute births 41 and 42. Arbitrary work in
parts already independent before 35 can interleave. Work in the
sixteen made by 35 is part of this family and can end the comparison.

One such exterior payment between the two local choices pays
$(202,208)$ from different original fives. The physical tape stays
legal with only 35 omitted. The representative watch $(228,239)$
is lost in actuality and is now refused after the second payment
on the omission as well. The old opposite pair can redeem to an odd
six only if both restored old sixes in the sixteen are even. The two
orientations of the cross toggle both parities, which rules out that
odd section. Paying $(213,214)$ instead uses the receipt of 35 and
makes its omission unavailable. Both controls keep the same inputs
and issued names for the two local payments, and each pays the
extra service in its named probability. [Physical controls](exterior.py) · [Exact paths and results](exterior.json)

## Fresh restarts

Restart each of types 134–149 as the sole source. At family counts
one, two and three every fresh-copy mean is exactly zero. The
reservation calculation then charges every possible later physical
return, including returns reached through any intermediary kind.
It starts with the exact retained share at two services and requires
the first two exact means to be zero. All sixteen satisfy this
prerequisite. A counted copy remains fresh only while all its
resulting parts are unused. [Reservation proof](../../OFFERED-RETURNS-20261214-001/horizons/proof.md) · [Calculation](ranks.py) · [Exact bounds](ranks.json)

| Types | Last counts with a certified mean below one, respectively |
| --- | --- |
| 134–138 | 321, 997, 323, 211, 435 |
| 139–141 | 346, 527, 83 |
| 142–145 | 367, 359, 226, 187 |
| 146–149 | 396, 302, 302, 198 |

For type 141 the first inconclusive upper estimate is
$3938023191470183743/3900225000000000000$ at service 84. This is
the first such count among the sixteen. The exact means at later
counts are open. Each calculation stops at its first inconclusive
upper estimate or at the prescribed cap of 1,024.

## Reproduce

The three-choice pilot took 1.70 s. The full catalogue, including its
physical controls, took 32.06 s with 262 MiB peak resident use. The
one-type reservation pilot through 64 took 1.50 s. The full reservation
run took 24.30 s with 81 MiB peak resident use. The exterior controls
took 1.88 s. Each run used a 1 GiB address-space cap.

~~~sh
set -eo pipefail
part=research/PAYING-TWENTY-TWO-20261214-001/reaches
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 210s \
  .venv/bin/python -B "$part/scan.py" --full-baseline --raw \
  | cmp - "$part/discovery.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 240s \
  .venv/bin/python -B "$part/ranks.py" --last 1024 --raw \
  | cmp - "$part/ranks.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 70s \
  .venv/bin/python -B "$part/exterior.py" | cmp - "$part/exterior.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 150s \
  .venv/bin/python -B "$part/validate.py" --replay
~~~
