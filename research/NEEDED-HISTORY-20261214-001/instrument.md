# Design

The advisor's direction of 2026-12-14, run as specified; its stops: needed history at most 8 in all four windows (STOP:
one bit, bounded cause, growing spare ways), or a largest value rising by window (price that case exactly).

`code/needed.py`. Free histories, 200 seeds, 1,600 births, uniform eligible first name then uniform legal partner (its
own draw stream, without the keeper census's loss sampling). A closure narrows when all its unpaid names lie in parts
holding nothing else; checked after every birth for every closure that lost a member or has a name in a part the birth
produced (the referee's corrected rule). At each first narrowing of a closure with an inside birth (the spent-parent type
recorded but not measured), the needed history is the least set of its inside births up to that birth, closed under
issuers and holding the narrowing birth when it is inside, such that replaying with the other inside births withheld,
with their users, still leaves the closure narrow. Search by increasing size, at most 200 replays per event.

Control (before the census): on the keeper census's histories of seeds 80 and 81 (regrown with that census's draws), the
closure of seed 80 at birth 839 and of seed 81 at birth 1,300 should need six inside births (the advisor's and the
single-keeper study's figures). `code/verify_top.py` rechecks the largest cases on `law3.py`.

Scaffolds: the draw, the closure, closure under issuers, withholding with users, the 200-replay cap, the seeds.
