# Independent backward replay of the 70-payment controls

The initial pilot rebuilt the first 31 payments and evaluated
both exact local parity tables. It took 0.05 seconds at 16,184
KiB. The preparation grows to 70 payments, with at most 71
birth groups. Allowing for the larger menus and longer
backward tapes gives an estimate under a few seconds for the
two full reader controls in one order. The second pilot is
limited to 30 seconds and 384 MiB.

The second pilot independently completed all 70 movements and
the first ordered pair of readers at both sites. It took 0.96
seconds at 16,976 KiB. Pricing every ordered choice of two
issues reuses that same entrance and has an estimate under
six seconds. The full run is limited to 35 seconds and 384 MiB.

## The reached controls

The backward replay reproduces all 70 literal payments and their
individual named prices in the accepted physical record. The
receipt also gives each complete origin price, its multiplicity,
eligible population, degrees and all competing offers. At 288,
E is 393–398 and O is (62,200,212,218,242,248). Each is an
exact independent six-name part. On E every mixed even word
occurs. On O all odd words occur. O's members are one survivor
each from distinct birth groups. This is a comparison of two
already distinct parts of the same whole state.

The three doubles have the same global named prices on both
sites, \(1/720,\ 1/1314,\ 1/1924\). The physical origin prices
on E are \(1/48,\ 1/219,\ 1/1924\) because there are 15, 6
and 1 choices in its original birth. On O the same three
origin events each have only one slot choice, so their price
equals the named price. The earliest physical origin-price
difference is at the first collection payment.

After the doubles all six parents are gone. The untouched
issues 429–434, 435–440 and 441–446 form one independent
18-name part in either replay. For each proposed triple
of issue parities, the calculation holds the new words fixed
and varies every orientation of all three hidden input pairs.
An issue of parity \(s\) requires the parent pair to sum to
\(1+s\) modulo two. The complete viable sets are:

| Source | Possible signs on the three issues |
| --- | --- |
| E | 001, 010, 100 |
| O | 000, 011, 101, 110 |

At E three odd issues would allow an original constant filling.
Exactly one odd survives the even-total constraint and the
mixing condition. At O the original odd total supplies the
mixing condition itself. At each surviving signature, all mixed
words of the stated parities occur independently within those
six-name issues. Backward whole-class questions on the
actual histories independently check every subset of odd
requirements allowed by these tables.

## Actual use by the two readers

The check covers all six orders for choosing two issues.
The first reader completes in each history and requires odd
support on its chosen issue. This leaves both untouched
issues even and separate on E. On O it leaves their parities
opposite and their twelve names together. The matched menus
and named prices first diverge **before the first payment
of the second reader**. In either case the second reader's
first three payments are legal. E's first refusal is its
fourth payment, with both literal names still living.

For the order reading 429–434 then 435–440, the final pair
is (440,477) in both histories. At the trial cut the global
population is 328. O offers the pair at \(1/3772\) by name
and \(3/1886\) by origin for six interchangeable slots.
Its local service prices are \(1/529\) and \(6/529\).
The final pair is (434,477) or (446,477) when the other
issues are read second. Their same matched prices are included
in the receipt.

The following products charge the three doubles and both
readers starting at the 70-payment cut. E is priced up to
the last common paid prefix. Its complete trial has price zero.
All six reader orders give the same products within each site.

| Record | Named | By physical origins |
| --- | ---: | ---: |
| E common paid prefix, local service | 1/1217864235569090484375 | 256/494991306434625 |
| E common paid prefix, consecutive global | 1/618254474923580055246766080000000 | 1/981580670698667719680000 |
| O complete trial, local service | 1/3452520198686005462640625 | 256/21048743781045605625 |
| O complete trial, consecutive global | 1/12497427661462935625478911426560000000 | 1/297625830224597422874726400000 |

The receipt includes each intermediate part and each conditional
price, and the products after the named or origin-priced
70-payment entrance. There are zero stops. The difference
here comes from selecting which already independent supplied
site to use. It does not demonstrate transfer on the same
old parents.

## Method and interleaving

Each backward query tests a named pair by pulling its complete
two-letter class to the seed. The complete-part property
and the interchangeable surviving slots of each birth give
full-menu degrees. No outside part is discarded. The
fixed comparison matches the original two sixes slot for
slot and fixes the other living names, and matches all later
fresh issues chronologically. The matched names do not turn
the six O survivors into one physical birth.

For a local service sequence the family includes every
descendant of the selected six, even when some separate
into other parts. With \(s\) local names and \(N\) global
names, the next global draw serves that family with
probability \(s/N\). Unrelated payments leave its missing
relation fixed and raise \(N\) by four. The corresponding
harmonic sum diverges while the family waits, so its next
service occurs almost surely. Dividing a specified global
pair's price by \(s/N\) gives the local service price.
The consecutive global path instead requires each next draw
to be the registered payment and uses the full competing
roster.

The full six-order replay took 3.93 seconds at 18,764 KiB
peak resident memory.

~~~sh
timeout 30s prlimit --as=402653184 python3 -B research/WHOLE-CHOICES-20261216-001/replay/check.py --pilot
timeout 30s prlimit --as=402653184 python3 -B research/WHOLE-CHOICES-20261216-001/replay/check.py --one
timeout 35s prlimit --as=402653184 python3 -B research/WHOLE-CHOICES-20261216-001/replay/check.py
~~~

[Replay](check.py) · [First full-entrance pilot](pilot-one.json) · [Exact receipt](receipt.json)
