# Design

This study is a construction, not a frozen test: no predictions were frozen before the runs. What was decided before
each run is recorded here, with the order in which things happened.

**Contributions and histories.** A prelude of births from the seed issues *k* untouched sixes, the contributions. Each
is grown two ways by two births inside it: way A pays (*u*₁, *u*₂) then (*u*₃, *u*₄); way B pays (*u*₁, *u*₂) then
(*u*₃, *v*₁), *v*₁ the first name of the six issued by the first inside birth, with *u*₄ and *v*₁ swapped to match names
(the variation of SELF-ORGANIZE). That gives 2^*k* histories with the same unpaid names under the matching. Every later
birth is the same in all of them and must be legal in all of them.

**The mechanism** (read off the referee's two-contribution witness before the construction, by inspecting its parts on
`law3.py`): the later birth's two names sit in the closure of one join's six. In every history where some contribution
still allows both parities, that closure keeps both parities and the pair can meet. In the history where every
contribution has narrowed and every other block of the part allows one parity only, the closure is cut to the part's
parity and divides, separating the pair. Prediction from the mechanism (made before the first *k* = 3 run): the birth is
legal in every history but all-B.

**The construction** (`code/general.py`, `code/tree.py`). Prelude: the seed pays (1, 2), (3, 4), (5, 6) and keeps 7 and
8 unpaid; for more than three contributions, sixes are expanded oldest first by paying (*s*₀, *s*₁) and (*s*₂, *s*₃),
leaving *s*₄ and *s*₅ unpaid, until there are *k* unexpanded sixes. Joins pay the contributions' fifth and sixth names
in a cycle, (*u*₅ of *j*, *u*₆ of *j* + 1), giving *k* join sixes. Every join six but the first is narrowed by four births
inside it, paying all its names: (*s*₀, *s*₁), (*s*₂, *s*₃), (*s*₄, first of the first child), (*s*₅, first of the second).
The first join six gets (*s*₀, *s*₁), (*s*₂, *s*₃), (*s*₄, first of the first child). The probe is (*s*₅, first of the
second child). Births per *k*: 5*k* − 1 after the prelude's growth.

**Order of work.** The first construction (`code/construct.py`) used all four seed births for *k* = 4 and failed (joins
became illegal: a region separated, the referee's first-witness effect); keeping seed names unpaid fixed it. The tree
prelude was written after *k* = 3, 4 and 5 had worked. Variation C (way B replaced by (*v*₁, *v*₁ + 1)) was run after
variation B had worked for *k* up to 12.

**Random search** (`code/search.py`): the same *k* contributions; joins pairing outward names at random across
contributions; then 30 or 40 common births, each with chance 0.7 two names issued by one birth (or the seed), else a
uniform pair, always legal in every history and outside the contributions; after every birth, every pair outside the
contributions is checked for dependence on the contributions. 20-second cap per trial.

**Engines.** `code/law3.py` (size limit 22 variables a block) and the referee's independent engine of KEPT-CHANGES
(`code/ref_engine.py` wraps it), which agree on 6,000 stages (SELF-ORGANIZE). Literal checks from the eight-place
primitive are the referee's.

Scaffolds: the prelude (which sixes are contributions, seed names 7 and 8 unpaid), the variation pair A/B, the join
cycle, the narrowing pattern of the other joins, the probe's position, and for the search its weighting and caps.
