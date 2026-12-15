# Checks on the original allowed tables

[Before the extra checks](prediction.md) · [Rules and measurements](../design.md)

1. [Primitive checks](canonical.py) reuse the [canonical command wrapper](../../WHY-EIGHT-20261215-001/checks/start.py). It supplies one clause excluding each missing assignment and uses the first \(r-1\) open distinctions as loops and the last as contact, with no external witnesses. The command is PYTHONPATH=tools python3 -B -m knotlab check with forgetting. All 43 nonempty nonconsecutive symmetric weight choices at even arities four through ten, and the held-out O12, pass K1–K3. The six-place negative control with weights 1,2,4 missing fails erasure. [Output](canonical.json). These are finite source labels. The general criterion follows from the two completions after forgetting a letter. The odd-arity seven control is also covered by the [earlier primitive checks](../../WHY-EIGHT-20261215-001/checks/start.py).
2. [Literal projection](literal.py) tests the four possible shared fillings in the actual joins. It records missing words once, queries S and I on a common word and tests d only for unequal letters. The four-name menu is checked by direct elimination. When both fresh sections exist, it uses [the offer lemma](../forecast.md) to weigh all partners. The eight-seed record calculation fixes one representative of each symmetric choice only after charging its full event probability. The O6 draw comparison explicitly projects all 34 possible first payments. [Output](literal.json). In the term keys 0 is the name-first draw, 1 is the pair draw, followed by a first-payment probability and a conditional second-payment probability. The multiplicity outside the key counts first pairs.
3. [Independent checks](../audit/limits.md) project entire systems at once and compare the results. The [fixed-law search](../cases/proof.md) and [positive replay](../replay/README.md) specify their own coverage. Computed results do not prove a claim for arbitrary size.

The six-place primitive pilot took 0.064 s and a ten-place parity check took 5.54 s including the checker's separate width calculation. Allowing tens of such calls and about a factor 36 on that largest pilot for two further places put the four-process check at minutes. It took 187 seconds of elapsed time. The literal pilot covered the sign cases and one of 34 weighted continuations in 0.033 s. A few seconds sufficed for the planned run, which took 0.25 s. Limits were 512 MiB per process.

~~~sh
R=research/BEYOND-EIGHT-20261215-001/checks
prlimit --as=536870912 -- python3 -B "$R/canonical.py" | cmp - "$R/canonical.json"
prlimit --as=536870912 -- python3 -B "$R/literal.py" | cmp - "$R/literal.json"
~~~
