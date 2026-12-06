# Two direct implications in the original-free transfer

In the shortened history the earlier reading on `(28,29,32,35)` excludes `0100` and `1011`. Write `v` for distinction 44, introduced on `(35,36)`. The close is `(29,35,v)` on the held pair `(35,v)`. At either sign let `t` be the value of `v`.

| Outgoing distinction | Target reading | Excluded target values | Values the close forces on `(28,29,32,35)` |
| --- | --- | --- | --- |
| 29 | `(28,32,35,v)` | `(t,t,t,t)` | `(t,1−t,t,t)` |
| 35 | `(28,29,32,v)` | `(1−t,t,1−t,t)` | `(1−t,t,1−t,1−t)` |

If `35=v=t`, the close forces `29=1−t`. If `29=v=t`, it forces `35=1−t`. Each implication reaches `0100` or `1011` at the corresponding sign. The introduction forces `36=1−t` for the first reading. For the second, `35=1−t` already satisfies the introduction for either value of 36. The complete signed comparison supplies the actual restorations and intact states. [Finite proof and validation](../../proofs/GROWN-RECURSION-20261205-001U/GROWN-RECURSION-20261205-001U-P001_grown_pair/proof.md)

At original assignment `0x3b23f`, the birth-54 omission gives state `0xff46003b23f` for `0000` on `(28,32,35,44)`. The intact state `0xad0f803b23f` keeps 44, 32 and 35 at zero and reverses 28. The same original assignment gives `0x1ff46003b23f` for `0101` on `(28,29,32,44)` in the omission and `0x1ad0f803b23f` in the intact comparison. This time 44 and 29 stay one, 32 stays zero and 28 reverses. Bit `i` in each integer specifies distinction `i`. [All signed states](../../proofs/GROWN-RECURSION-20261205-001U/GROWN-RECURSION-20261205-001U-P001_grown_pair/result.json)

The all-old write `(7,12,39)` used originals in the sampled history. After removing it and the other intervening write, state `0x310beff8430` satisfies the shortened real history and gives `000` on `(7,12,39)`. Complementing all 45 distinctions witnesses `111`. The omitted law thus changes the full allowed-state relation. The two target readings and their exact supporting and restored original sets agree across the four cases. [Whole-stage and original-set checks](../../proofs/GROWN-RECURSION-20261205-001U/GROWN-RECURSION-20261205-001U-P001_grown_pair/result.json)
