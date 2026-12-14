# Exact size rows through twenty names

The native check exhausts the same reduced descriptions as the earlier
size census. Every row through sixteen agrees with the earlier file
byte for byte. The new tables cover 215,939 descriptions at eighteen and
1,603,414 at twenty. The restricted tables use the same rows and require
an extra available six at the acting cut. [Earlier size census](../checks/small.py) · [Description generator and coverage proof](../../TWO-COUNTS-20261212-001/reduced/proof.md)

| Available names | Descriptions | Unrestricted, no protected six | Unrestricted, one protected six | Extra six, no protected six | Extra six, one protected six |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 7 | 4 | — | 0 | — |
| 8 | 29 | 9 | — | 1 | — |
| 10 | 129 | 23 | 3 | 3 | 0 |
| 12 | 730 | 67 | 9 | 9 | 1 |
| 14 | 4,501 | 204 | 30 | 30 | 2 |
| 16 | 30,360 | 680 | 105 | 104 | 9 |
| 18 | 215,939 | 2,375 | 398 | 389 | 39 |
| 20 | 1,603,414 | 8,663 | 1,546 | 1,495 | 171 |

The files use the prior JSON format. Each entry has the width, the
protection setting 0 or 1, and its distinct rows. A row counts unordered
paid pairs by loss flag, size of the protected part, size of the new
six's part if separate, and the sorted sizes of the other parts. The
protected part has size zero when there is no protected six. The two
part sizes use a single entry when the protected and new sixes remain
together. [Unrestricted through 18](through18.json) · [Unrestricted through 20](through20.json)

In the extra-six tables an intact six is a restrictive site with six
available names and exactly one internal link. The exterior rows come
from descriptions with at least one such six. Every pair is counted,
including pairs that use that six. The interior rows come from
descriptions with at least two such sixes. Each designated protected old
six gives its own row, with any pair disjoint from that designated six
counted. The other six may be used. At width 18 the restrictions admit
9,451 and 162 descriptions respectively. At width 20 they admit 73,961
and 1,309. [Restricted through 18](intact18.json) · [Restricted through 20](intact20.json)

## Equality with the earlier computation

Let a missing assignment be an element of the old relation $M$. Write
$u$ for the flip of the paid pair, and $v$ for the flip of a possible
surviving pair. For a pair involving a fresh name, put the first paid
name in the fresh name's place, as in the earlier calculation. Thus
the previous test uses $M\cap(M+u)$ and asks whether this set contains
two assignments differing by $v$. Equivalently one old exterior must
support all four assignments
$z,\ z+u,\ z+v,\ z+u+v$. The same test with $v=0$ checks the paid pair
itself. [Original size signatures](../../SMALL-RETURNS-20261213-001/sources/signatures.py)

Each internal bit is determined by parity in its own branch. A two-name
flip toggles that bit precisely when the two names lie on opposite
sides of its link. Its local change mask therefore consists of the two
ports on the route between the names, or zero at a site the route
misses. The native test obtains each change mask by comparing the
ports toward the two names. The two masks span at most four changes
at each site. Every change has even parity. A parity site retains its
original parity constraint. A restrictive site excludes the translates
of its two old holes by the span, at most eight distinct local words.
The code counts a repeated hole once.

A child message contains the base attachment bits for which all four
assignments extend through that child. At a parent, the independent
child messages fix some ports and leave the rest available. For each
base value of the parent port, the checker counts its parity
completions and subtracts the distinct forbidden words compatible
with the fixed ports. It passes the supported bits upward, reversing
them on a link between two restrictive sites. Induction gives
existence of a common base assignment exactly when the root has a
supported word. This gives the same four-word test as the literal
missing table. [Physical permission and four-orientation transfer](../../TWO-COUNTS-20261212-001/review/permission.md)

The driver streams the previous generator's site types and live counts
in pre-order. Names exposed at a site are interchangeable. It uses
one paid pair for each pair of sites, or one pair of distinct names at
a single site, with the multiplicity of that choice. After the
payment, one representative stands for the six fresh names and one
for each nonempty surviving site group. Their compatibility comparisons
form the same parts as the earlier signature calculation. The
protection choice is applied to the sizes and the old names counted
for loss after this calculation. This lets the same paid-pair tests
serve every designated intact six. [Driver](sizes.py) · [Native support and row generator](support.cpp)

## Checks and cost

Through width 12, the native checker compared 301,493 paid and
surviving-pair probes with the old literal missing tables. It also
checked within-group pairs and every cross-group outcome against
the reported part memberships at those widths. The validator checks
all row multiplicities, sizes, exact prefixes and restricted subset
inclusions. The through-sixteen reference equality held with the
literal checks enabled. [Saved-file validator](validate.py)

The unrestricted through-12 pilot took 0.04 s. The reference
comparison through 16 took 0.73 s with the literal checks. The
through-18 run took 6.27 s. The first 25,000 width-20 descriptions
took 0.88 s, and the complete unrestricted run took 66.06 s with
86 MiB peak resident memory. The complete extra-six tables took
0.79 s through 18 and 6.43 s through 20, with at most 22 MiB
peak resident memory. Both width-20 files reproduced byte for byte
with the literal probes enabled, in 65.58 s and 6.40 s respectively.
The runs used a 1 GiB address-space cap.

~~~sh
set -eo pipefail
part=research/OFFERED-RETURNS-20261214-001/sizes
checker=$(mktemp)
trap 'test ! -f "$checker" || unlink "$checker"' EXIT
g++ -O3 -std=c++20 -Wall -Wextra -Wpedantic "$part/support.cpp" -o "$checker"
chmod +x "$checker"
prlimit --as=1073741824 -- timeout 60s python3 -B "$part/sizes.py" 16 \
  --audit-through 12 --literal-through 12 --executable "$checker" \
  | cmp - research/OFFERED-RETURNS-20261214-001/checks/small.json
prlimit --as=1073741824 -- timeout 150s python3 -B "$part/sizes.py" 20 \
  --audit-through 12 --literal-through 12 --executable "$checker" \
  | cmp - "$part/through20.json"
prlimit --as=1073741824 -- timeout 45s python3 -B "$part/sizes.py" 20 \
  --audit-through 12 --literal-through 12 --executable "$checker" --require-intact-six \
  | cmp - "$part/intact20.json"
prlimit --as=1073741824 -- timeout 30s python3 -B "$part/validate.py"
~~~
