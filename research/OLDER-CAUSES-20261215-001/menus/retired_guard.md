# A ready guard after the later issue is fully spent

Keep the same seeded guard and source as the earlier local comparison. On the first tape spend all six distinctions of W in three disjoint doubles. On the second tape start W with a single into an ordinary outside group, then spend its remaining slots in two doubles and one single. Retain the same X redemption and the same earlier work in each comparison. Test the old U distinction against a surviving name from the first new issue of W at the guard release.

Exhaust all legal source rivals with the later physical inputs, order and issue slots fixed on each tape. Count each rival once, and test every actual lost meeting through the target. Check the fixed source and target watches separately, and distinguish missing names, refused payments and a complete legal replay. Use the physical law for both histories. Weight all named orders by a uniform eligible first distinction followed by a uniform legal partner. Time a small pilot before the all-rival checks, cap at 2 GiB, and leave the earlier panels intact.

## The watch after full spending

At birth 17, \(e=(12,51)\) loses the meeting (13,52). Use \((99,100)\) from the already issued U six as the rival. It restores that source meeting while issuing the same W (105 through 110). Both histories redeem X at (13,14) and pay (70,76). Pay all of W in three disjoint doubles, issuing \(D_1,D_2,D_3\). The same later \(f=(61,69)\) at birth 23 loses (101,123) on actual and saves it on the rival. Its watched distinctions are a surviving U member and a member of \(D_1\). The whole U is independently mixed even on the actual after \(f\). [Named tapes and exact census](retired_guard.json)

On the control tape the first W payment instead uses a W name and an ordinary outsider. Two doubles and one more outside single finish spending W before the same final pair. The fixed rival still saves the source watch and keeps the target watch offered immediately before \(f\). The replay refuses \(f\) at birth 24 with both inputs available. The old watch is lost on actual. No other source rival saves any target watch on this control. [Named tapes and exact census](retired_guard.json)

## Every legal source rival

The source part contains 72 distinctions. Each row counts all \(\binom{72}{2}-1=2555\) legal alternatives under the same source and its respective fixed suffix.

| W's retirement | Actual target losses | Complete legal rivals | Missing input | Refused draw | Rivals saving any target watch | Rivals saving the fixed target watch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Three doubles | 492 | 1,784 | 411 | 360 | 15 | 10 |
| Outside single first | 516 | 1,631 | 534 | 390 | 0 | 0 |

On both tapes exactly 2,348 rivals save some source watch and 2,279 save (13,52). The 15 successful rivals on the three-double tape are precisely the doubles inside U. Each keeps the fixed source watch and saves the 72 target meetings between its four surviving U names and the 18 names of the W children. The five that spend 101 save other meetings, leaving ten that save (101,123). The other 1,769 complete legal replays on this tape save none of the target losses. [Exact outcome counts](retired_guard.json)

The literal count groups remaining source names with a common issue, pinning every payer in the later actual tape and every name of the fixed watches. Permuting unpinned survivors of a common issue preserves the whole earlier relation and all later fixed inputs. The 339 and 392 representative rivals cover every labelled pair on their respective tapes. The tests of lost watches also use only permutations among still-available slots of one issue. A second implementation verifies the counts by trying every named rival through the physical part update, with no quotient by naming. [Literal checker](retired_guard.py) · [Independent named checker](retired_guard_check.py)

## Why the first single changes the fixed rival

The prior guard requires \(M(R)\) or \(p(U)=0\). At \(f\) the two reverse orientations of its R payer force the original U even, since one orientation makes the two R letters equal. On the rival the source doubled two U members, so \(p(U^-)+p(W)=1\). The three W doubles replace \(p(W)\) by \(1+p(D_1)+p(D_2)+p(D_3)\). The new condition is
\[
  p(U^-)+p(D_1)+p(D_2)+p(D_3)=0 .
\]
Keep another W child even to ensure mixing of the original W in every reverse filling. Keep mixed tails in \(U^-\) and in the watched child. A U member and a child member can then flip together while preserving the displayed sum. Any of the three children can supply the watched member. Full spending of W therefore leaves these later meetings offered on the rival.

With an outside single first, undo it at the same remaining exterior after choosing the \(f\) orientation in which R is constant. Either value of the first W payer is available in the two reverse orientations of that single. The outside partner changes with it, while \(U^-\) and R remain fixed. Thus original W can have either parity. One of those parities makes original U odd at constant R, which contradicts the prior guard. This proves the named rival's refusal. The all-rival result tests the stated control tape and does not assume that every other way of spending W with outsiders has the same answer.

## Prices and checks

On the three-double tape the six named services through \(f\) act at sizes 2, 74, 78, 82, 86 and 90 in family sizes 76, 80, 84, 88, 92 and 96. Their conditional price after \(e\) is \(1/21362504165717299200\). The seven named services on the control tape cost \(1/99335644370585441280000\). These products use \(2/[N(s-1)]\) for each named pair in a part of size \(s\) and family of size \(N\). All competing draws, including work in the redeemed X family, stay in \(N\).

On the positive tape use any of the 90 chronological choices of W doubles. Interleave the fixed outside wait in any of four positions among them, then insert fixed X redemption in any of five positions. The four main-part operations keep the same successive acting sizes. X redemption takes place in a separate size-two part. Thus these 1,800 distinct tapes all have the named price, and their probability conditional on \(e\) is \(1/11868057869842944\). The watch may use a surviving name from the first W child in each tape. The independent checker also replays all 120 permutations with the actual W pair assignments fixed and physical issues matched, confirming a common exact price and a restored target watch. These charges cover the counted preparations and leave the frequency of the mechanism under arbitrary future draws open.

The six-rival literal pilot took 0.78 seconds and 115,600 KiB. The full literal run took 41.39 seconds and 533,952 KiB under 2 GiB and a 210-second limit. The independent labelled pilot took 0.07 seconds and 17,628 KiB. Its full verification took 1.19 seconds and 17,960 KiB. [Reproducible counts](retired_guard.json)

~~~sh
.venv/bin/python -B research/OLDER-CAUSES-20261215-001/menus/retired_guard.py
.venv/bin/python -B research/OLDER-CAUSES-20261215-001/menus/retired_guard_check.py
~~~
