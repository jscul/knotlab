# Replacing the old receiver's three remaining names

Pay `(1,2)`, `(3,9)`, `(4,10)` from the eight-name seed. This gives the mixed six $A'=(15,\ldots,20)$ and the outside six $B=(21,\ldots,26)$. Make $D=(27,\ldots,32)$ by paying `(19,20)`. The two histories differ only by the payment `(15,5)`. On both, write $U=(16,17)$ and then $V=(18,39)$, where `39` is $U_1$. Test the outside proposal `(27,21)`. [Frozen comparison](../lasting/question.md) · [Checker](check.py) · [Exact results](control.json)

### Which orientation survives?

Let $t=p(U_{2:6})\oplus p(V)$, with $p$ the sum of the letters modulo two. On the report-omitted history the old slot $\alpha=15$ remains. When $D$ is odd, the orientation with $U$ odd requires $A'_4$ and $\alpha$ opposite. In that orientation $U_1=1\oplus p(U_{2:6})$, and paying $V$ requires $A'_4\oplus U_1=1\oplus p(V)$. Thus $A'_4=t$. The exact omission guard is $p(D)=0$ or $\alpha\oplus t=1$. In the paid history $A'_4$ is the only old receiver name left before $V$, so that orientation fails when $D$ is odd. Both histories require the remaining five of $U$ and the full six of $V$ mixed. The checker compares these formulas on the whole missing relation and verifies all sectors of the displayed parities. [Parity sectors and trials](control.json)

| Stage | Report paid | Report omitted | Available names, paid / omitted |
| --- | --- | --- | --- |
| After $U,V$, on `(27,21)` | Refused | Permitted | 36 / 32 |
| After the three doubles on $D$, on `(51,21)` | Refused | Permitted | 48 / 44 |
| After spending the five remaining names of $U$ | Refused | Permitted | 60 / 56 |
| After the three doubles spending $V$ | Refused | Permitted | 72 / 68 |

Just before writing $V$, the outside proposal works in both histories.

Spending the five names of $U$ uses the double on its last two names, a double on its first two, and a cross of its middle name with the first output of that second double. This forces the first output six even and represents the old $U$ remainder's parity by one plus the parities of the other two resulting groups. Three doubles on $V$ contribute a second constant one to $t$. All eleven original names of the $U$ remainder and $V$ are spent by the final check. Every actual write up to this cut is identical between histories except for the omitted report. [Named writes and parity sectors](control.json)

### Spending the last old name

On the original preparation with two exterior crosses on $A'_2,A'_3$, the old $A'_4$ remains in both histories. The delayed offer works only under omission. Spending $A'_4$ against the first exterior receipt makes the offer fail under omission too. On the three-slot preparation the restored old slot is instead $\alpha=A'_1$. After all the replacements in the table, spending `(15,7)` makes the offer fail. Spending `(7,12)` instead leaves it permitted, at the same 72-name reading. The two controls preserve the nominated outside receiver. These are reduced examples of the older receiver mechanism. The full running comparison with grown senders is checked separately. [Three-slot and two-cross controls](control.json) · [Full comparison](../replay/check.md)

### Reproduction

From the repository root, using the predecessor's dependencies in `.venv`.

```sh
set -eo pipefail
part=research/MOVE-CHOICES-20261212-001/receiver_replay
/usr/bin/time -f '%e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/control.json"
```

The pilot took 0.18 seconds at 43,796 KiB peak RSS. The full replay took 0.37 seconds at 47,920 KiB peak RSS under the same 512 MiB address-space cap. Each trial conjoins the physical eight-place rule and forgets the used pair, with independent two-orientation equality and K1–K3 checks.
