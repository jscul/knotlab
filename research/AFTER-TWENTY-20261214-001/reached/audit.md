# Independent two-service price and alternate-mark checks

## Two-service calculation

Twelve cases on reduced descriptions of widths 12 and 14 agreed with
literal missing-word tables. For each case the audit constructs the first
physical write and each second paid representative by the two-completion
rule. It computes the pair permissions from the resulting words. For a
single omission it applies just the second payment to the original table
with its original inputs, then checks the same surviving names for a
restored meeting before and after it.

The 117 second paid representatives include 104 named payments with a
restoration on the first omission and 840 named payments whose second input
pair is unavailable on it. Actual postpayment parts, the receipt labels
retained in each part, and all 52 rounded integer bills agreed. The bills
were evaluated independently with rational arithmetic and the actual
entries in [prices.txt](../estimate/prices.txt). They also agreed with a
synthetic price vector designed to exercise the rounding rules. In three
cases with the transparent-route flag, the full old projection on the
surviving names of the receipt's part agreed across the first write.
[Audit](two_audit.py) · [Native adapter](two_audit.cpp) · [Current vector receipts](two-audit-prices.json) · [Synthetic vector receipts](two-audit.json)

The second support transfer is consistent with the exact physical rule.
When a first-receipt name flips, its parity changes. In the old table
this can be carried by flipping one designated restored input. The other
orientation differs by flipping both restored inputs, which the transfer
already includes. Across the second paid pair and the watched pair at
most four slots of that receipt vary, leaving two slots that can be kept
opposite. This supplies the mixed section at the required parity for all
orientations. On a single omission an after-payment witness with two
unchanged old names pulls back to a before-payment witness with the same
old pair. The literal check tested both visits explicitly.

The additional-six price applies only while the marked group is intact.
On a physical description such a six has one parity attachment, or forms
a separate six. Its relation to other names is through its parity and
every mixed filling of each supported parity is allowed. A payment
avoiding those six names keeps this form because both backward tests
see only their parity. In a larger resulting part the physical site can
still supply the one-attachment six. A payment using one or two of the
six clears the flag. The audit checked these complete mixed slices
before and after service for the sampled intact groups, including cases
with two intact sixes before the first service.

For each of the earlier 112 kinds that can have a larger actor at the
second service, the independent full-table check recovers its exact
number of unsplit outcomes. Both 22-name kinds have 171. The seventeen
24-name kinds use only 96, 110, 136, 153 and 210. These are the cases
admitted by the original 112-kind condition. A first actor of
size at most 20 cannot produce an actor above 24 for its second
service. The newly reached 22- and 24-name kinds 124 and 125 instead
have 75 and 60 unsplit outcomes. The final class includes both counts in
[the extended test](../estimate/two.cpp), which was run again at every size. [Exact size-gate checks](price_gates.py) · [Counts](price-gates.json)

The provisional raw check can abort at a new-issue cap violation before
it calls the refined second-step bill. Such an abort certifies a failure
of that provisional comparison. The sharper bill may still meet the cap.

## Six further marked kinds

The independent physical check keeps the entire preparation, pays the
alternate last pair, and issues the six on the same names. It verifies
the pre- and postpayment missing relations from the physical history.
Each listed watch is available before the last payment and refused
afterwards. With just the listed earlier birth omitted, all retained
births are legal and the same watch remains available.

| Type | Alternate paid pair | Absolute birth | Withheld birth | Surviving watch |
| ---: | --- | ---: | ---: | --- |
| 127 | $(225,239)$ | 41 | 35 | $(226,231)$ |
| 128 | $(225,243)$ | 41 | 35 | $(226,231)$ |
| 129 | $(229,245)$ | 43 | 39 | $(230,249)$ |
| 130 | $(229,255)$ | 43 | 39 | $(230,249)$ |
| 131 | $(245,249)$ | 43 | 39 | $(229,246)$ |
| 132 | $(249,255)$ | 43 | 39 | $(229,245)$ |

Types 127 and 128 use the preparation of type 124. Types 129–132
use the preparation of G24, type 126. Full marked-table comparison
also distinguished the six alternatives from the previously reached
types and from one another. A second pair on the type-125 preparation
matches its original type under a full map and retains its named
omission witness. Omitting the initial pair redemption is a control
that fails through an unavailable input. [Audit implementation](alternate_marks.py) · [Named receipts](alternate-marks.json) · [G24 construction](../repeat/tape.py)

The first literal audit took 1.98 s. The two full literal runs took
4.08 s with synthetic prices and 4.00 s with the stored vector, at
about 198 MiB. The size-gate audit took 0.84 s. The named-mark pilot
took 1.60 s and the complete check took about eight seconds. All
runs used a 1 GiB address-space cap.

~~~sh
set -eo pipefail
part=research/AFTER-TWENTY-20261214-001/reached
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 65s \
  .venv/bin/python -B "$part/price_gates.py" | cmp - "$part/price-gates.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 150s \
  .venv/bin/python -B "$part/two_audit.py" --synthetic-prices | cmp - "$part/two-audit.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 150s \
  .venv/bin/python -B "$part/two_audit.py" \
  --prices research/AFTER-TWENTY-20261214-001/estimate/prices.txt \
  | cmp - "$part/two-audit-prices.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 100s \
  .venv/bin/python -B "$part/alternate_marks.py" | cmp - "$part/alternate-marks.json"
~~~
