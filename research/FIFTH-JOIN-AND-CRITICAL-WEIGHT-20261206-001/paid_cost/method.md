# Exact whole-roster ternary checks for paid replay

The paid replay verifies at every affected physical stage that each written triple admits precisely its six nonconstant words and each unwritten triple admits all eight. Both the original solver and its replacement use pairs of opposite ternary clauses for each actual written knot. This makes a full assignment and its simultaneous bit complement equally admissible.

For each complete satisfying assignment and each triple of distinct names in increasing order, record two bits. They say whether the second value differs from the first and whether the third value differs from the first. Each of the four possible codes represents two complementary physical ternary words. For an unwritten triple, require all four codes. For a written triple require the three nonzero codes. Its literal not-all-equal constraint already excludes the remaining code. This criterion is equivalent to the original ternary check.

The implementation obtains a starting collection of full assignments from a literal SAT solver. Reusable assignments must satisfy the current stage. Additional initial assignments use deterministic, varied phase suggestions and signed pins. These choices affect run time only. The compiled reader loops through every triple and uses exact bit comparisons on these complete assignments. When a required code lacks a witness, the solver tries its normalized word on that same full roster. A satisfying full assignment enters the collection and the reader repeats; the final complete pass must leave no required word uncovered. An unsatisfiable ternary pin is rechecked by a second solver and returned as a literal refusal. Scanning a bounded batch of unfinished triples changes work order only. Each successful new SAT query covers at least one previous gap. No missed triple or missing word can be credited by a sampling assumption. Successful receipts retain complete assignment witnesses in hexadecimal form. [Python driver](fast_ternary.py) · [Compiled reader](ternary_cover.cpp)

Only the exact ternary readout is replaced. Each chronological old and fresh write, actual payer, lower and upper omission, fixed-original signed return, earlier and final neutral comparison and both nested branches still use the registered implementation. Its special-case mathematical checks at other writes also remain active. The new reader works separately on the physical stage passed by the existing implementation. There is no inference of earlier faithfulness from the final stage. In the eight-versus-seven fixture, the full set of eight knots passes, while after one is omitted the absent triple admits only six words. [Independent small and physical controls](controls.json)

At the 640-name transported W top, the unmodified two-pass wide elimination took 0.066 seconds and the full raw measurement passed after 0.24 seconds. The unchanged 52-second profiler was still in the first whole-ternary Python scan inside intact replay when stopped. It had not reached any disputed nested fork. The compiled version certified the same first gate, 44,722,580 triples through 646 then-active names, in 0.35 seconds including compilation. The full top comparison, with all 146 arms, finished in 5.89 seconds. The whole-state projection, nested schedule and intervention search remain separate possible costs on other candidates. [Original call trace](W640_original_profile.txt) · [Matched top timing](W640_paid_benchmark.txt)

A caller can put this directory on the Python import path, import the original fourth-archive module and use the following scoped replacement around the original entry point. The function with its existing imports resolves this module global when the earlier parent, full lower, or later actual payment asks for that readout. The compiled library is built once per process in a temporary directory. The protected signed tape, candidate order and resource limits belong to the caller.

```python
from unittest.mock import patch

import fast_ternary
from fourth_archive import faithful_replay

with patch.object(faithful_replay, 'exact_gate', fast_ternary.exact_gate):
    result = existing_registered_entry_point()
```

The official 320-name W top and both inherited paid parents reproduced their widths, signed losses, upper tapes, selected payers, roles and comparison counts. The earlier authentic rough-01-47 earned-parent witness and rough-00-80 exhausted paid control reproduced their official grades. The supplied two-parent fifth-level positive had all 137 fork receipts, 274 true/fresh comparisons and 548 signed lifts equal to the original records after canonical JSON serialization, including the actual whole fixed inputs. Small checks compared to direct enumeration on 98 systems, of which 59 were genuinely unfaithful. [Official W replay](W320_receipt.json) · [Small and historical controls](controls.json) · [All supplied comparisons](supplied_control.json)

This is a supplementary implementation audit of the previously signed tapes. The original four capped matched trials, the original capped W runs and the initial fifth docket keep their recorded status. The timings and receipts here give no probability of a successful payment on another physical tape.

## Transported W and both ancestors on the same grown histories

The supplementary full replays at 640 and 1,280 each passed the unchanged paid-width tests for the 21-name W and its 12- and 11-name parents. All three allowed-state tables were full immediately before the final write, with precisely their two signed holes afterward. Each parent passed independent physical comparison and its own native/fresh controls. The largest single stage at 1,280 required exact coverage of 372,968,134 ternary projections. The primary timed runs remain recorded as incomplete; the supplementary tapes below supply full positive receipts for these precise ports.

| Original names | W comparisons | First parent | Second parent | Full whole-ternary calls | Seconds | Peak resident KiB |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 320 | 146 | 82 | 82 | 16 | 4.09 | 143,604 |
| 640 | 146 | 82 | 82 | 16 | 9.43 | 151,792 |
| 1,280 | 146 | 82 | 82 | 16 | 33.02 | 184,280 |

Each run used one CPU core and a 3 GiB per-process address-space ceiling. The full records retain the signed tables, all omission receipts, all native and fresh histories, all complete assignment covers and the independent signed checks. [640-name capsule](W640_receipt.json) · [640-name physical proof](W640_full_replay.json.gz) · [1,280-name capsule](W1280_receipt.json) · [1,280-name physical proof](W1280_full_replay.json.gz) · [Replay entry](verified_ports.py)

The original Python ternary reader independently rechecked the saved 192 full assignments on the largest W fallback stage at each transported size. It validated all 49,679,494 ternary projections at 640 in 4.27 seconds and all 372,968,134 at 1,280 in 17.77 seconds without requesting a single additional SAT witness. The exact proof of these positive readings can therefore be replayed independently of the compiled coverage loop. [Original reader at 640](W640_original_recheck.json) · [Original reader at 1,280](W1280_original_recheck.json) · [Independent replay entry](recheck_original.py)
