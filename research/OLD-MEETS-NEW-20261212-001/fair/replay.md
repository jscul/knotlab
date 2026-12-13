# Physical replay with three balanced branches at a one-zero restriction

The ten prescribed births from the eight-name odd-or-constant knot all pass K1–K3 after forgetting the paid inputs. The resulting relation has 48 available names in branches of 22, 2 and 24 names. Each larger branch has four odd-sized mixed classes and one mixed six. Allowing all mixed fillings before the one-zero restriction gives equal counts in the two parities of each branch. [Proposed schedule](../../../docs/ADVISOR_HIVEMIND.md#consultations) · [Named receipts](replay.json)

The exact physical missing list equals the product of the mixed-class conditions restricted to branch parities `000`, `011` and `110`, in that branch order. Each row has 10,088,193,600,000 missing words and all five other rows have zero. Reversing the first and third branch bits makes these precisely the three one-zero rows. The raw parity check therefore rejects applying the one-zero condition without the reversals. For all 231 pairs inside the first branch and 276 pairs inside the third, conditioning the full missing list on either parity of that branch gives the same exact $(d,u)$ as the unconditioned list. The conditional counts retain the original unit weight per missing word. [Exact masses and pair counts](replay.json)

The reader receives only the named $(d,u)$ tables and the paid pair. It finds the zero-exchange classes and recovers $h$, the share of missing words surviving a simultaneous flip. All 1,128 inferred $h$ values agree with physical counts. Across classes, dividing $h$ by both probes’ free flip shares gives $1$ within either larger branch and $2/3$ across branches. The adjusted comparisons recover all three branches. [Reading rule](../alternating/proof.md#the-tree-measured-by-simultaneous-flips) · [Checker](replay.py)

| Pair | $d$ | $u$ | $h$ |
| --- | ---: | ---: | ---: |
| $(19,20)$ | $0$ | $2/3$ | $1$ |
| $(6,42)$ | $19/54$ | $1/2$ | $8/27$ |
| $(6,22)$ | $17/90$ | $1/2$ | $28/45$ |
| $(6,19)$ | $5/18$ | $1/2$ | $4/9$ |

After paying $(6,42)$, exact physical trials agree with all 276 predicted old-to-fresh meetings. Each of the six fresh names can meet 40 survivors, including 22. Names 19 and 20 are refused by the one-zero restriction. Names 7, 8, 43 and 44 are refused by the four-changing-place test. Every permitted trial passes K1–K3 and every refusal leaves the projected relation free. The predicted set transports under a non-order-preserving renaming. This is a check of one prescribed physical history, including both positive and negative trials. [Trial receipts](replay.json)

Run from the checkout root with the predecessor checker’s dependencies in `.venv`:

```sh
set -o pipefail
part=research/OLD-MEETS-NEW-20261212-001/fair
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/replay.py" --pilot
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/replay.py" | cmp - "$part/replay.json"
```

The four-birth pilot checked 12 exact $h$ values in 0.17 s and peaked at 43,496 KiB RSS. The full run took 1.33 s and peaked at 138,396 KiB RSS under the 512 MiB address-space cap.
