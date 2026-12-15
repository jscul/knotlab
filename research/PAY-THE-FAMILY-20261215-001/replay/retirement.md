# Counting the whole family at retirement

Use the 28-payment preparation through \(J=(159,165)\) and its independent pair and sixteen. Charge all descendants of the acting part of a source even when they later separate. Their total size increases by four per family service. The named pair price is \(2/[M(s-1)]\) on the next service of that whole family, where \(M\) is its total size and \(s\) is the acting part. On the next global service replace \(M\) with the total number \(N\) of eligible distinctions. The literal replay always keeps the actual intervening payments. [Frozen limits](limits.md)

## The first two services

The first full menu has 121 pairs. After redeeming the separated pair first, the next menu has \(120+15=135\) pairs. After any of the 120 first payments in the sixteen, it has \(190+1=191\) pairs. Thus the second menu covers 23,055 ordered two-service tapes. Both menus have total family weight one. Physical issue permutations fixing the source watch give representative replays of every tape. No first or second service loses any meeting of two surviving names. Hence none is a causal successor from this \(J\), before any test of its rivals. This is the full short menu of this reachable loss. [Exact menus and prices](results.json)

## The nested causes after ten services

Start with \(X=(92,123)\) at payment 24 or \(J\) at payment 28. The pair's return is its redemption followed by two doubles and a cross. In the sixteen use \((160,166),(161,167),(162,163)\) to release a new even six and use the same three-payment test there. Two orders have identical actual draw prices. In the first order the pair branch completes first. The same strong \(J\) alternative \((159,164)\) saves both subsequent losses, with gaps 4 and 10. At \(J\)'s retirement both later causes have separately unused 18-name families. Each is counted once.

If the first sixteen cross occurs before the pair's redemption, the newer \(J\) comparison for the pair fails. The older \(X\) rival \((135,136)\) saves the pair's later watch at gap 9, within \(R=10\). The \(J\) alternative still saves the sixteen's later watch at its own gap 10. At payment 34, \(X\) reaches family age 10. \(J\) has used six of its turns and its entire family then has 42 names in parts of sizes 24, 16 and 2. The reached pair loss has age zero and its 18-name family consists of those same 16 and 2. Counting the two families independently would count the same physical services twice. The actual union is one maximal 42-name family, carrying both active ages and both cause records. The tested paths from \(X\) involve an acting part of size 42, and the paths from \(J\) use sizes at most 24 on these tapes.

The actual outsider \((91,112)\) in a 40-name part is outside \(J\) but inside the earlier \(X\) family. Insert it just after \(J\). It costs \(1/2340\) globally and \(1/1170\) at the next service in \(X\)'s family. Now \(X\) reaches its last permitted turn exactly at the pair branch's loss. Its literal replay still pays all rows, but the pair branch's redeemer is even and its old meeting disappears on both versions. This checks the lag and the physical loss of the older comparison separately. The named still older \(e\) comparison is recorded with its actual gaps. Its direct route to \(J\) takes 12 turns.

## Equal presents and different eligible continuations

From the cut at payment 34, either finish the sixteen branch or first use four payments to obtain a further causal loss in the nested pair family. The pair family produces that loss at gap 4 from its own source in either order. All four of those payments consume turns in \(J\)'s family too. When they go first, the unchanged sixteen watch still passes the literal \(J\) comparison, but its family gap is 14. When those payments are postponed, the sixteen watch qualifies at the last permitted gap of 10.

At \(J\)'s expiration in the first order, the earlier \(X\)-reached pair loss has age 4 and its new nested consequence has age zero. Their maximal family has 34 names. In the second order, the 18-name pair family and the 18-name sixteen return are separate fresh maximal families. Starting the accounting with \(J\) alone would miss the pair's \(X\) bypass. The complete actual relations at the end of the two full tapes agree under one map that matches each fresh issue to its paying row and fixes the older names. The same map carries each watch. These are exact checks in the literal and native relations. Both full named tapes have identical global price, with every actual acting size and denominator recorded. A retirement rule must keep the nested causes and charge the same service to each family containing it. Independence of the actual separate parts does not erase the ages and comparisons needed to score the continuations. [Named tapes, prices and matching](results.json)

## The fourth-single overestimate

In the independent even six \(39,\ldots,44\), pay \((39,40)\) to issue \(45,\ldots,50\). Use four singles \((45,41),(46,51),(47,57),(48,63)\). The fourth service loses \((49,64)\). Its legal rival \((65,66)\) saves that source watch and still pays the original redemption \((49,50)\) and the fixed later doubles and cross. At redemption the full independent mixed-even six agrees by identity in both histories. The later watch goes from offered to refused on both. The upper account allowing every setting would grant an odd entrance and score one consequence on this tape. The actual matched test allows none. [Four-single protection](../../CROSSED-RETURN-20261214-001/free/barrier.md) · [Physical replay and exact price](results.json)

## Reproduce

The short-menu and retirement pilot took 0.56 seconds and 67,200 KiB. The complete bounded run took 3.21 seconds and 112,280 KiB under 2 GiB. The complete menus stop at two family services. The longer results price named paths and provide physical examples of both a fork and interference at the deadline.

    ulimit -v 2097152
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 45s python3 -B research/PAY-THE-FAMILY-20261215-001/replay/turns.py --pilot --output research/PAY-THE-FAMILY-20261215-001/replay/pilot.json
    PYTHONHASHSEED=0 /usr/bin/time -f '%e s, %M KiB' timeout 75s python3 -B research/PAY-THE-FAMILY-20261215-001/replay/turns.py --output research/PAY-THE-FAMILY-20261215-001/replay/results.json
