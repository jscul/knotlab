False
**The draft as it stands will measure the sign's weight and leave the fourth triple untested.** Under W1 and W2 the paired-birth pattern should not appear in the samples, so there will be almost no sign stages on which to read (c) and (d).

- **By hand, no run** (`pattern.md`'s laws, `pm.py` 705–715): from level 5 on, the birth (u_{t−1}, v_{t−2}, u_t) has five candidates: u_{t−5}, v_{t−4}, u_{t−4}, u_{t−3}, v_{t−2}, with 3, 3, 3, 3 and 2 holders. The pattern takes v_{t−2}, the newest and the least held.
- So one pattern take has chance at most 1/5 under W1 and about 1/7 under W2. The eight takes of levels 5 to 8 give at most 5^−8, about 3 in a million; levels 1 to 4, not worked, lower it further.
- Zero hits in N histories bounds the weighted share below about 3/N. It says nothing on "any history".

## 1. Weightings and conventions

**Weightings**
- **W1 is right as the first.** Takes are all read at the start of the round, so W1 is uniform over each round's vectors of takes (read: `pm.py` 894–937, first change to the structure at 957–971).
- **W2 as drafted leans one way.** Weight by holders gives the pattern's candidate 2 against 3, away from the only known source of the sign. A referee will press that. Either freeze both tilts (holders and 1/holders), or use the replacement below.
- **Proposed second weighting, by routes:** weight a candidate by the number of the parent's met knots that hold it (for a join, common met knots). It reads only what lines 711–714 read. On the pattern birth the weights are 1, 2, 1, 1, 1.
- **Each history equally weighted** comes free from the W1 sample: weight each history by the product of its candidate counts. The mean of that product estimates the number of histories. Report the effective sample size, which may be tiny.
- **Uniform over distinct stages** cannot be sampled, and the draft's hash cannot count them. It hashes named places (lines 56–58), so exchanging two sibling offshoots gives two hashes. `referee-R1/whole_stages.py` 15–40 compares up to renaming.
- **Exhaustive to a small depth: yes.** A round's continuations are a plain product of candidate lists, and `St.copy()` exists (193–209).

**Conventions** (read, `pm.py` 753–1028 and 424–489; no run)
- I found nothing that quietly chooses:
  - Birth order gives names only.
  - A member's loose distinctions are dealt by name, but each is held by that member alone and none is barred under these settings.
  - The groups are a function of the structure.
- Still supplied by the law:
  - exactly one take per birth whenever a candidate exists (not taking is no branch);
  - all takes of a round reading the same start, so two births may take one distinction;
  - cancelling with offshoots, release, and FLOOR0.

## 2. The hit

- **A fourth without a sign pair** exists as a shape: two disjoint pairs, each sharing two whole blocks. It never binds (referee, `crossing_method.md` 9–13: 162 such families, all allow 000). The record has six two-block pairs on 1,404 stages, never two disjoint. So by itself it does not matter.
- **Two-block pairs still matter as an ingredient.** The least binding with two sign-bearing blocks is the six triples (A0,Bi,Ci), (A1,Bi,Ci) (line 15).
- **"Through a sign pair" is a correct necessary condition for (d).** A sharper rung is free: two disjoint sign-bearing blocks. All 1,216 families with signs through one slot allow 000 (line 15), and on the record's 81 sign stages any two sign-bearing blocks share two distinctions.
- **Both readings are already computed and dropped.** `read_stage` returns `sign_blocks` and `pairs_sharing_two_blocks` (`wide_reader.py` 182–183); `branch_take.py` 66–67 keeps neither.
- **(d) is the crossing reading on free readings only.** The built 39-law control binds on actual states in ten of 280 groupings, none explained by crossing triples (referee report, line 36). Word the stop for that reading, or run the referee's actual-state test on any stage reaching the two-block rung.

## 3. Predictions (guesses, weakly held; read rounds 6 to 12)

| Event | W1 | W2 as drafted |
| --- | --- | --- |
| (a) histories with a triple needing a birth | 6–20% | 3–14% |
| (a) funded starts with at least one of ten | 25–55% | 15–45% |
| (b) histories with a sign pair | at most 0.3% | at most 0.2% |
| (b) starts | at most 2% | at most 1.5% |
| Two disjoint sign-bearing blocks | none | none |
| (c) and (d) | none | none |
| The 15 sign starts, 100 histories each: (a) | 10–50% | 5–40% |
| The 15 sign starts: (b) | at most 1%, no copy of the pattern | the same |

- (a) is anchored on the by-count choice (7.6%) and the newest (25%) by round 6. W2 leans toward the oldest choice (3.3%), so I expect it below W1.
- (b): the pattern is out of reach, and the record's only other source is one changed-release history.

## 4. Defects in the draft (read; none run)

1. **One alarm spans the read and the seeded search** (`branch_take.py` 62–77). A search that runs out marks the row `not read: time` after `sign pairs` was written, so the stages dropped are sign stages.
2. **The alarm cannot stop the C++ search.** `wide_search.cpp` has no budget or clock (searched) and is called through ctypes (`wide_reader.py` 45). Python runs the handler only after the call returns, then discards a finished result. Test with `--seconds 1` on a round-12 sign stage, and cap memory.
3. **The history's weight is `None`** (line 81). Record per take the number of candidates, the one taken and its chance under each weighting. That also makes a history replayable.
4. **`branch points` counts takes with one candidate** (line 48; `pm.py` 925–929 calls the chooser whenever a candidate exists). The pilot's 10 to 44 may overstate.
5. **Denominators.** Starts with no real branch repeat one history ten times, and unfunded starts are among the 1,000.
6. **(a) is not the outside-take study's (a)**, which read rounds 1 to 6. Under FLOOR0 a join that takes gets no fresh distinction and can remove an old triple.

The `with a birth needed` index is right: `removed` is never added to (searched).

## 5. Checks before the freeze

1. **Newest through the chooser.** `cands[-1]` must reproduce the 15 sign starts, the pair counts 8, 36, 96, 200, 360, at most three compatible triples and no binding set. This tests the hook and this folder's copy of the reader.
2. **The exact weight of the registered history.** On that run, log the candidates at every take. This checks my five candidates and gives the weight under each weighting, which is a result in itself.
3. **Every history one take away from the newest choice, on the 15 starts.** This is the arm that keeps the sign.
   - Size: about three takes a round and four alternatives, so roughly 150 histories a start (by hand from start 1598: 35 distinctions at round 8 from 11).
   - Why here: the referee's all-length bound covers the isolated pattern only ("Extra raw laws or another beginning can require different calculations").
   - Reading: rounds 10 and 12 first; then two takes away, sampled.
4. **Exhaustive head** on the 15 starts and about 50 others, to the last round with a few thousand histories. It gives exact shares, "some history has a first layer by round k" per start, and a test of the sampler against the product estimate.
5. **Names.** The same enumeration from `reverse_names=True` must give the same stages up to renaming.

The hivemind has the consultation entry and one standing fact, both `unverified` apart from the file readings. I could not read the pilot's `.gz` output.
