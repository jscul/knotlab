# Deviation from the frozen instrument, recorded before the walk-law arm ran (2026-12-08 22:37:19 UTC; first written as 22:40, corrected on the referee's timing)

**What changed.** The walk-law arm (96 windows) runs without `--wide`: it ties pairs only inside the window. Law A ran `--wide` as frozen (95 windows done or running at the cut, the last one queued as frozen).

**Why.** At read 600 the wide windows took 550 to 1,600 seconds each on the loaded machine, three to six times the timing check. The full run would have taken about two and a half hours, past the two-hour limit.

**What it keeps and loses.**
- **Kept: the decision.** It counts two-pair sets wholly inside windows. The narrow and wide modes give the same in-window stock (checked before the freeze: 214 and 214 on law A seed 0, read 200, window 0). Both cells and the full-class search inside windows are unchanged.
- **Lost:** the walk law's sets with names outside the window (the wide extras), and the full-class search over them. Under the walk law they are "not run", not "none".
