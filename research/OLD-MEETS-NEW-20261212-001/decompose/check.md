# Physical checks for repeated four-place restrictions

We start with the eight-name odd-or-constant knot and spend its four disjoint pairs. Then we spend the three disjoint pairs of one resulting mixed six. We repeat on one of that six’s new outputs, so the last two four-place restrictions are nested. All ten actual births pass K1–K3 after forgetting their paid inputs. At the seed every pair has $d=0$ and $u=32/63$ over 126 missing words. Its zero-exchange class has size eight, so the mixed-six procedure abstains. [Named birth receipts](check.json)

The reader receives the available names and their exact $(d,u)$ table. It finds the zero-exchange classes, recovers the single-name flip overlap from the measured pairs, and obtains the mode shares from within each six. It searches for zero slack on triples of current parts, takes the two mode lists certified by each equality, and closes the last two parts by their measured mode shares. The physical replay separately conjoins the written knot and forgets the paid inputs. At every measured cut we verify every pair count against the physical relation and compare the entire reconstructed named missing list by exact decision diagram equality. [Certificate derivation](biased.md) · [Overlap reconstruction](../../TWO-COUNTS-20261212-001/transfer/proof.md) · [Checker](check.py)

| Births | Available names | Exact pair counts compared | Missing words recovered | Old-name trials after a paid pair |
| --- | ---: | ---: | ---: | ---: |
| 4 | 24 | 276 | 6,339,600 | 44 of 44 permitted |
| 7 | 36 | 630 | 20,590,848,000 | 68 of 68 permitted |
| 10 | 48 | 1,128 | 66,676,206,240,000 | 92 of 92 permitted |

At each cut we pay one pair within a six and, on a separate copy, one pair between sixes. For every surviving old name we predict its meeting with a fresh output from the recovered missing list and perform the actual conjoin-and-forget trial. At ten births, only 2 of the 56 initial triples of parts give zero slack. After taking one certified triple, only 2 of 20 triples do so. The final four parts all give a valid triple in any of the four positions. The final two modes are opposite in all three reconstructions. The parity and one-zero pair equalities were also tested at all these reductions and gave strictly positive slack. The numerical coverage is three prefixes of one prescribed family with four-place reductions and the sampled permissions above. [Exact counts and slacks](check.json)

From the repository root, with a virtual environment at `.venv` containing the predecessor checker’s dependencies:

```sh
part=research/OLD-MEETS-NEW-20261212-001/decompose
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/check.json"
```

The pilot through four births took 0.30 s and peaked at 50,532 KiB RSS. The full run took 1.90 s and peaked at 125,604 KiB RSS under the 512 MiB address-space cap.
