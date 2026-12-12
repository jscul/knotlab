# Exact menu and division controls

Keep both physical seven-knot preparations and append the same
named pair in each. The implementation keeps the unpruned tree
of holders and their blocks. A double creates a block of two holders.
A write between two different holders joins the blocks on their
unique tree path. The reduced tree results from propagating fixed
values in the parity tables, with at most two excluded rows at each
holder. Its components give the complete physical menus. At every
write, intersect those menus with the live names descended from Q
and verify that each component in the cross history belongs to one
in the double history. [Complete-menu proof](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

The literal control conjoins the actual eight-place rows, forgets
the spent names and tests every diagonal pair of missing words.
It agrees with the reduced-tree menus on the ordinary and inherited
controls and at every step of both far controls for lengths zero
and one. Birth IDs count from Q's six, with Q itself at zero. The
data give actual input names, parent IDs and ancestors of each
reported output. [Raw controls](results.json)

## New divisions and inheritance

In the ordinary four-write comparison, W and V have 0 versus 36
offered pairs. The separation happens when W is written, the first
of the two reported births. Their four inputs could cross in
every pairing before W. Checking only immediately before V would
misclassify this as inherited. A subsequent double in W and a
double in V give two adjacent inherited differences, including
the one between their two consecutive outputs. No inherited
report enters the counted set of disjoint new reports.

For a separate descent control, repeat the ordinary four writes on
V, the second group of that first report. The two distinct new
reports use outputs `(3,4)` and `(7,8)`. Actual output `4` is an
ancestor of both `7` and `8`. Following W instead gives 36 versus
36 at the second comparison. Literal projection checks both results.

Make three doubles on Q and then make L further doubles on the
newest six of each of the three resulting parts. The restricted
menu stays complete until the final cross. Cross the tips on the
first two parts and then double on the third tip. For
L = 0, 1, 2, 5, 10 and 32 the designated final two outputs have
0 versus 36 offers and the split is at the first of those two
births. The far cross itself gives a new difference with the
preceding output, so the two new reports share the cross's six.
They count as one disjoint report. Replacing the last double with
one on the first tip's remaining names gives 36 versus 36 at the
designated final pair. The earlier report at the cross survives.

## Four names and the two denominators

On the initial Q and on the stage just before the usual W,V
comparison's two writes, choose four names with all six internal
offers. For every ordered pairing of the four, physically write
the two knots, then test every one of the 36 crosses between their
fresh sixes. Separately test each parity by intersecting all eight
old missing-word cofactors at one common outside setting. In the
first control a full parity slice exists in both histories and all
pairings give 36 versus 36. In the second control the full slice
exists only after doubles and all pairings give 0 versus 36.

At birth three, fix the first double by symmetry. Group the second
pairs by their three holding patterns. All 91 third choices are
enumerated for each representative using the exact physical menus.
The second-pair multiplicities are 6, 24 and 15, and their numbers
of favorable third pairs are 12, 3 and zero. Both weightings are
uniform on pairs as long as the internal menu is one complete part.
The probability of a new report at birth three is therefore
$(6\cdot12+24\cdot3)/(45\cdot91)=16/455$. After the usual
third write, the cross history has menus of sizes two and sixteen.
The next chance of spending the separate pair is $2/18=1/9$
under uniform names and $1/121$ under uniform pairs.

At one common even outside setting the ordinary W,V comparison
gives zero offers in both histories. At a fixed outside setting
admitting the odd slice, it gives 0 versus 36. Each setting is
held throughout its comparison.

## Replay and limits

Run from the repository root using the existing Python environment.

```bash
set -o pipefail
/usr/bin/time -f 'pilot %e s %M KiB' timeout 40s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/RANDOM-DIFFERENCES-20261212-001/draw/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 75s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/RANDOM-DIFFERENCES-20261212-001/draw/check.py \
  | cmp - research/RANDOM-DIFFERENCES-20261212-001/draw/results.json
```

Run the same script with `--feasibility uniform_names` or
`--feasibility uniform_pairs` for the disposable 16-write checks on
seed 4309999. Both took 0.10 seconds under the same cap, at
41,816 KiB and 41,412 KiB peak resident memory respectively. These
two runs check executability. They are outside the registered seed
ranges and enter no estimate. [Disposable traces](feasibility.json)

The deterministic pilot took 2.61 seconds at 86,136 KiB peak
resident memory. The full controls took 9.54 seconds at 113,340 KiB
under the 512 MiB cap.
