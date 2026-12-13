# Exact checks on the two-request comparison

Starting from the physical eight-name relation, the checker performs all six common opening births, all doubles and the two named requests. It constructs each allowed relation by conjoining the new primitive and forgetting the two old inputs. For both orders of both proposed pairs it checks the actual permission of each successive birth. The comparison of the full named tables reads the physical missing function with exact counting, independently of the \(E,O,F\) recurrence used to predict the two possible changed measurements. [Checker](check.py) · [Comparison and derivation](precision.md)

| Extra generations | Live names | Matched unordered pairs | Changed \(d\) | Changed \(u\) | Changed individual permission | Both orders on \(A_1B_1,A_2B_2\) | Both orders after \(B_2,C_1\) exchanged |
| ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 0 | 80 | 3,160 | 288 | 0 | 0 | permitted | second refused |
| 1 | 188 | 17,578 | 2,592 | 0 | 0 | permitted | second refused |

Every changed pair exchanged exactly the two \(d\)-values given by \((1-h_s)/2,(1-h_f)/2\). At age zero the measured survivals were \(h_s=965/1324,\ h_f=11045/23832\). At age one they were \(1643948845/3068632152,\ 2246564045/6904422342\). Both compared requests separately passed in both cases. The computations concern these two finite stages. The argument in the [precision proof](precision.md) covers unbounded ages.

From the repository root, run the command once for each age:

~~~sh
env PYTHONPATH=tools timeout 40s prlimit --as=536870912 -- \
  .venv/bin/python -B research/COMBINE-CHOICES-20261212-001/cost/check.py 0 --whole
env PYTHONPATH=tools timeout 40s prlimit --as=536870912 -- \
  .venv/bin/python -B research/COMBINE-CHOICES-20261212-001/cost/check.py 1 --whole
~~~

The age-zero pilot on the marked pairs took 0.27 seconds and 46,080 KiB. Full comparisons took 0.32 seconds and 48,980 KiB at age zero and 2.62 seconds and 212,508 KiB at age one, under the 512 MiB cap.
