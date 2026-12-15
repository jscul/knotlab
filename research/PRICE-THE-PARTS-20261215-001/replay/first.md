# The first payment that can separate an old meeting

Take a whole unused six whose missing words are exactly the mixed words of one parity. No payment can remove an old meeting before its third local service. At service three the exact chance of any old meeting disappearing is \(128/455\) at even entrance and zero at odd entrance. At every losing even payment, all the same old meetings remain in the odd section with the same payers and new names. The first possible loss concerns two distinctions surviving that payment. A fresh detached six does not count if all remaining old meetings persist. [Direct word calculation](menus.py) · [All third-draw counts](menus.json)

## Independent check

The checker starts with the literal mixed words on the six at each parity. It removes the two paying positions from every missing word and records which of the four old pair fillings support each surviving assignment. The assignment survives only if both equal fillings or both opposite fillings occur. Its fresh six may then be any mixed word of parity one plus the sum of the paid pair. This reimplements the two-orientation law without the factorized engine.

To find a watched old pair, compare survivor assignments differing at those two positions. Their total parity agrees, so they have the same required fresh parity and some common mixed fresh word. To check the full resulting parts the program also tests every single surviving flip. Such a flip can meet every fresh name because a mixed six can change either parity while one specified name flips. All fresh pairs themselves meet. It verifies that the resulting menus are complete within each part.

The first payment is equivalent under every permutation of the original six. There are exactly three types of second payment according to whether it doubles two old names, doubles two new names, or crosses them. At both parities the first two resulting parts contain 10 and 14 names, respectively, and their legal menus are complete. The second and third choices are therefore uniform within their 45 and 91 pairs.

| Second payment | Choices | Third losses at even parity | Third losses at odd parity |
| --- | ---: | ---: | ---: |
| Old double | 6 | 60 | 0 |
| Fresh double | 15 | 0 | 0 |
| Old–fresh cross | 24 | 33 | 0 |

The even price is \((6\cdot60+24\cdot33)/(45\cdot91)=128/455\). At odd entrance all third draws leave a whole 18. The even case with a detached six and all surviving old meetings preserved occurs on three choices after the old–fresh second payment. [Related symbolic calculation](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws)

## Keep every other part on the clock

After the actual source, let \(V\) count the whole family and let \(m_e\) count these unused even sixes. To score in a given one within three family services all three must go into it and its descendants. The service shares are \(6/V,10/(V+4),14/(V+8)\). At most one six can score. The exact physical contribution over all these sixes is

\[
                 \frac{3072m_e}{13 V(V+4)(V+8)} .
\]

The probability for a genuine link via one fixed rival can be smaller. If the rival supplies the complete odd slice of a six at one compatible exterior and the same three rows occur there, every one of its counted losses restores its watches. If the rival spends one of the later physical inputs, the comparison can fail before the loss. The [named armed release](rivals.md) illustrates both cases. A compulsory redemption of a separate pair takes one service and then opens a fresh even six. That pair's family contributes zero first losses to this three-service window.

The clock argument also applies when a six first becomes independent at an intermediate payment. Its release takes at least one service of every older source whose family contains it. At most two clocks remain from any such source, regardless of how much earlier work that source has already seen. The six still needs three services of its own. After separation a source paying elsewhere cannot affect meetings in the untouched independent factor. Thus at gap three a first reached loss in this six requires the release payment itself to be a reached loss and all three of its next family services to go into this six. If the release removed no old meeting anywhere, no older source can first enter its untouched six. The statement assumes an actual whole six with the mixed words of one parity at release. A part with earlier preparation can lose on its first service, as the fourteen shows.

## Reproduce

The literal word pilot took 0.15 seconds and 16,544 KiB. The full calculation took 1.12 seconds and 16,692 KiB.

    ulimit -v 2097152
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 35s python3 -B research/PRICE-THE-PARTS-20261215-001/replay/menus.py --pilot --output research/PRICE-THE-PARTS-20261215-001/replay/menus-pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 55s python3 -B research/PRICE-THE-PARTS-20261215-001/replay/menus.py --output research/PRICE-THE-PARTS-20261215-001/replay/menus.json
