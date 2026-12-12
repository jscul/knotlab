# Literal checks of minimal bonds and named support recovery

The checker conjoins the actual local allowed-state tables and eliminates unobserved physical names. It checks every written prefix for K1–K3 and verifies that the previous reading survives the next birth. For records with at most 14 names it also evaluates every complete physical assignment directly. A separate SAT encoding checks a missing word on each candidate bond. On three representative bonds, it checks every projected word and compares the full relation with `knotlab`. [Replay](check.py)

## Completeness of the bond comparison

For each minimal disconnecting set, the physical reading is nonempty and restricted, and every one-name erasure is full. Its table equals the projection of just the knots on the ordinary side. Removing any one of those knots frees the support even when all other physical knots stay written. Each parallel name is eliminated independently.

For the converse the checker projects all maximal cut-free sets. Their complements are the spanning trees of the auxiliary graph, since a deletion is cut-free precisely when the remaining incidences are connected. All those projections are full. By monotonicity every other set avoiding the tested bonds is full as well. This completes the comparison for all supports without enumerating every subset of the larger records. On the smaller records a second search reads subsets in increasing size without consulting the graph and yields the same entire family. The graph-blind E8 control tests 16,256 projections on a doubled pair of knots. [Incidence bookkeeping](bookkeeping.py)

| History | Knots | Physical names | All minimal bonds | Maximal cut-free sets | A sharp pair’s steps and bond distance |
| --- | --- | --- | --- | --- | --- |
| E6 doubled chain | 3 | 14 | 6 | 168 | 3 steps, distance 9, lower bound |
| E6 one helper | 3 | 14 | 7 | 176 | 2 steps, distance 9, upper bound |
| E8 doubled chain | 3 | 20 | 6 | 448 | 3 steps, distance 15, lower bound |
| E8 one helper | 3 | 20 | 7 | 460 | 2 steps, distance 13, upper bound |
| Parity at five, doubled chain | 3 | 11 | 6 | 85 | 3 steps, distance 6, lower bound |
| Parity at five, two helpers | 4 | 14 | 13 | 375 | 2 steps, distance 7, upper bound |

Every named pair satisfies both distance bounds in these histories. Recovering the arity from the least pair distance and taking the indicated cliques returned exactly the written supports. A seeded renaming and shuffle of the E8 helper roster preserved the complete renamed distance table and recovered all three renamed supports without supplying the order or the arity. The representative E6, E8 and five-place `knotlab` projections contained 574, 130 and 128 allowed words, respectively, and each passed K1–K3. [Results](results.json)

## Dropping hypotheses

- At arity four, two doubled three-knot parity chains on the same named distinctions give distance 3 for every pair and have different named supports. The clique rule yields all 70 four-name sets on either table.
- In a separate arity-four history a shortest three-knot sequence between names `4` and `9` leaves a completely hidden holder separated from the outside after deleting the sequence’s boundary. The deletion has three components, so that boundary fails minimality.
- Two six-name not-all-equal knots sharing a pair pass the local test. The proposed second birth fails the required exterior binding. SAT confirms that all 256 words on the eight exterior names extend even though those names form a minimal disconnecting set. The literal search finds only the two written supports as bonds.

## Commands

Run from the repository root with the existing `.venv` containing PySAT.

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/BOND-WIDTH-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/BOND-WIDTH-20261211-001/controls/check.py
```

The [pilot](pilot.json) took 0.24 seconds and peaked at 22,924 KiB. The full run took 6.47 seconds and peaked at 61,208 KiB under the 512 MiB cap. The replay checks finite projections, distances and incidence recovery on the listed histories.
