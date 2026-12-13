# Two actual choices combine on shared groups

The replay starts at the eight-name seed and uses the same two-input birth rule throughout. Both initial forks offer each of their two alternatives separately. Each paid alternative leaves its rival’s inputs available and its birth refused. All four combinations of one choice per fork work in both orders, giving identical named relations under the fixed correspondence. Each listed physical trial conjoins the eight-name knot and forgets the used inputs. The independent two-orientation calculation agrees with the whole projected relation. [Frozen question](../instrument.md) · [Checker](check.py) · [Named results](results.json)

## Separate pairs of groups

Seven births give four mixed triples and four mixed sixes. The two forks use different triples and pairs of sixes, leaving two spare triples. On each pair of sixes we apply the four common writes from the earlier reversing example. We test all 1,128 named pairs among the eight fresh sixes at each of nine cuts, covering both actual choices and withholding on each side. The checker reads the whole missing relation and directly attempts one proposal of each of the 36 supplying-group types per cut. Every fresh group appears in exactly one physical knot, so these checks cover all slot permutations within it. [Alignment and full pair table](results.json)

| Offer signature on `XX, XY, YX, YY` | Named pairs per signature | Number of signatures |
| --- | ---: | ---: |
| Always offered | 336 | 1 |
| Always refused | 72 | 1 |
| Depends on one earlier choice | 144 | 4 |
| Offered on exactly one history and depends on both choices | 36 | 4 |

No pair with both earlier choices essential has a complementary offer signature on another pair. Its complement would be offered on three histories, a signature absent from the table. There are 39,744 disjoint opposed sets depending on just one choice. A representative two-input comparison crosses the two $W$ outputs or crosses the two $V$ outputs. Each proposal is legal on one diagonal history, and the two mixed histories refuse both. Withholding both initial payments permits both crosses jointly in either order. At the nine cuts the number of named pairs offered is 1,128 with both choices withheld, 876 with either single payment, and 660 with both paid. [Signatures, disjointness and omission trials](results.json)

## Shared groups give complementary offers

Four seed births supply two mixed triples and three sixes $H,J,S$. The first fork targets $H_1$ or $J_1$, and the second targets $H_2$ or $J_2$. We write $X$ for a choice targeting $H$. The common births use $(H_3,J_3)$, $(S_1,J_4)$, $(H_5,H_6)$ and $(J_5,J_6)$ in order, giving $F,T,W,V$. The tested pairs are $(W_1,F_1)=(3012,3000)$ and $(V_1,T_1)=(3018,3006)$. All inputs to these proposals come from the common writes. [Shared stages](results.json)

| Initial decisions | $W_1,F_1$ offered | $V_1,T_1$ offered | Jointly offered |
| --- | --- | --- | --- |
| `XX` | No | Yes | No |
| `XY`, `YX`, `YY` | Yes | No | No |
| `X-`, `-X`, `--` | Yes | Yes | Yes |
| `Y-`, `-Y` | Yes | No | No |

Both earlier choices are essential. At `XX`, changing either one to $Y$ reverses the available proposal, and withholding either restores both in either order. At `XY` or `YX` only the $Y$ choice is pivotal to a flip, and at `YY` neither single flip changes the answer. Making the common writes before the earlier payments gives the identical whole named relation in every configuration. [Both orders and omissions](results.json)

The same extra double on $(W_2,W_3)$ leaves the opposed verdicts intact. The resulting complete part sizes on `XX` are `38,10,2,2`, and on each other history they are `42,6,2,2`. Thus a renaming cannot identify the two outcome types in this control. [Part-size control](results.json)

## A paid result and a third choice

We repeat the shared recipe on the seven-birth start, reserving one mixed triple and one six. After paying the actual winning proposal, we take an independent third choice using the reserved triple and either $T_2$ (true) or $F_2$ (false). Both third alternatives are offered beforehand on each of the four initial histories and exclude one another. With $H'=T$ and $J'=F$, we make the same four relative writes with the reserved spare six. The next $V'$ proposal is legal exactly at `XXX`. The $W'$ proposal is legal at the other seven inputs. [Eight actual continuations](results.json)

When the intermediate winning payment is withheld, the next $W'$ proposal is always offered. Both next proposals can then be taken in either order exactly when the third choice targeted $T_2$. We also withhold either or both upstream payments, keeping the actual intermediate pair and third pair fixed. In all 24 comparisons, the held history is legal and gives the same two final replies as its fully paid comparison. These checks retain one finite transmission through an actual intermediate birth. [Intervention controls](results.json)

## Reproduction

Run from the repository root with the predecessor checker’s dependencies installed in `.venv`.

```sh
set -eo pipefail
part=research/COMBINE-CHOICES-20261212-001/replay
/usr/bin/time -f '%e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
```

The single-history pilot took 0.73 s and peaked at 48,996 KiB RSS. The full check took 11.03 s at 57,176 KiB RSS under the 512 MiB address-space cap.
