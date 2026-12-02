# The stage as the template

`STAGE-TEMPLATE-20261202-001`, on the coordinator's go-ahead of 2 December 2026 after the stock-take with the owner
(the advisor's direction 2 after COPY-REPAIR; A244, A333; the owner's generator idea). An exploratory study, not frozen,
bounded to one question. Results in `decision.md`.

## The question

The copying studies wrote copying into the rule, which A244 keeps apart from a copier (a pattern the growth makes).
Here there is no copying rule at all. A built strict stage has the cover under one knot removed; every law on that
knot's three blocks is offered in a random order, and the registered gate alone decides what is kept. Does the rest of
the stage act as a template, so that the gate refills the hole with the stage's own pattern far more often than it
picks that pattern for the founder alone? If so, is that a copier made by growth, or repetition again, and what is
still told?

## The test and its pieces (scaffolds)

`template.py`: start from R^h (the words of h laws of R), remove the laws (w, l) for one word w and every l in R except
the kept law, and offer the slot triples on w's three blocks that the stage lacks, once each meets a held distinction
(one-distinction births, A342), each kept if the registered gate admits the stage with it.

| Piece | Used | Changed to |
| --- | --- | --- |
| The template | P6², S6², F5², C7² (strict) | P6³, F5³; controls P6-3², P6+², T7², N7²; no template (`--empty`: only the kept law on the blocks) |
| Which cover is removed | Cover index = seed mod the number of words | Every cover in turn, by seed |
| The kept law | `own`: (w, last letter of w), the knot as the copying rule names it | `zero`: (w, (0,3,6)); `none` |
| The schedule and stop | Arm G: passes until nothing more is kept, a refused triple offered again on later passes; the gate alone decides | Arm B: W_offer's schedule, each triple offered at most once, until the knot's block majorities are bound (reads the majorities) |
| The offer order | Uniform random (seed) | — |
| The offer pool | Triples with one member in each of the knot's blocks | — |

## Commands

```sh
cd research/STAGE-TEMPLATE-20261202-001
bash out/run_all.sh     # every run below, in order; each writes out/template_<pattern>_h<h>_<arm>_<keep>[_empty]_s<seeds>.json
../../.venv/bin/python -B template.py P6 2 G own 500 10
```
