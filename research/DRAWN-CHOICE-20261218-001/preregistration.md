# Preregistration: does a choice the law itself draws survive complete replacement?

Ticket `DRAWN-CHOICE-20261218-001` (G19, Memory sub-goal B508). Written before any evidence run. The only runs made before
the freeze are the check of the advisor's hand claims (step 1, `bench/check_claims.py`, `bench/out/claims.json`) and a
timing pilot on a pair that no registered case uses ((494, 500), inside U; its output was discarded).

## The question and the stop

The four-receivers study (`research/FOUR-RECEIVERS-20261216-001/`, `turnover.md`, `draw.md`, `decision.md`) kept a
restriction through the spending of every receiving name, but every schedule was supplied and the two registered histories
were one set of independent payments in two orders. Here the earlier choice is one the law draws: at one state, under the
frozen weighting, the next payment can land on pairs that leave different tables.

**Stop (the ticket's).** Either a paid verdict differs between the two branches after every renaming the state allows
(memory of a drawn choice, a finite case of B508), or the two branches coincide up to renaming (pause G19 on supplied
schedules).

## Words and definitions

* An **issue** is, as in the records, the six fresh names one payment issues. U, P, Q, R are the four intact issues of the
  collected cut (465–470, 471–476, 477–482, 483–488). An issue's **descendants** are the names issued, directly or through
  later payments, from its names.
* **The law** is the exact missing-word update of `research/COMBINE-AGAIN-20261215-001/words.py`, copied byte for byte to
  `bench/words.py` (sha256 `d17e5805…3bde`). A payment of two living names issues six fresh names and forgets the payers;
  it is legal when some word is still missing after it.
* **The frozen weighting**: a uniformly drawn eligible first name, then a uniformly drawn legal partner. A legal pair i, j
  has chance (1/e)(1/d_i + 1/d_j), every living name competing.
* **The state at the choice, S**: the seed, the first test's 80 payments to the collected cut (history 1), then the frozen
  transfer (the across copy of U, P, Q, R in that order, 16 payments). Rebuilt in `bench/state.py` from copied code; its
  prices agree with `collect.json` and `turnover.json` exactly, and its sixteen groups are those of `turnover.md`. S has 392
  names, all eligible; the 88 descendants of U, P, Q, R are one part. Each issue's descendants are four groups: the untouched
  five of A (here "A5"), the untouched five of B ("B5"), the third new issue C, and the output D.
* **The lists**: the sign lists (σ_U, σ_P, σ_Q, σ_R) of the totals over each issue's descendants. At S they are the six
  collected lists 0000, 0011, 0101, 0110, 1001, 1010.
* A **branch** is one continuation of S: the drawn pair, then the spending, then the readings.
* **Names alive at the choice**: the names of the part in which the choice is drawn, just after it: the 86 descendants it
  leaves and the six it issues (Z), 92 in all.
* **The reader** is the four-payment odd test: double the six on its first two names and on its next two, pay its fifth
  with the first name of the first new issue, then try its sixth with the first name of the second. On an intact six it
  completes exactly when the six admits an odd word at some setting of the other names (refereed,
  `research/ANCESTRAL-USE-20261215-001/decision.md`, "After the referee").

## Step 1: the advisor's hand claims, checked on the exact state

All from `bench/out/claims.json` (138 s, 3.0 GB peak; every one of the 3,828 pairs paid once, legality checked three ways).

| Claim (`advisor_close_answer.md`, A.1) | Result | Verdict |
|---|---|---|
| The 88 descendants form one complete part | one part of 88 among 392, every name with 87 partners, a separate factor | holds |
| Every pair costs the same, 1/17,052 | all 3,828 legal, each 1/17,052 | holds |
| Inside one issue's descendants a pair keeps the six lists (924 pairs) | 540 keep the six; the 384 pairs of a companion with a name of its own issue's output keep only the lists with that issue odd (for U: 1001, 1010) | **fails for 384 of 924** |
| Across Q and R: 484 keep the six | holds | holds |
| Across U and P: 484 keep 0101, 0110, 1001, 1010 | holds | holds |
| Across U or P with Q or R: 1,936 force σ_P = 0 or σ_U = 0 | holds: U–Q and U–R keep 0000, 0011, 1001, 1010; P–Q and P–R keep 0000, 0011, 0101, 0110 | holds |
| Across issues i, j a pair keeps the lists s with s + e_i + e_j also a list, for every kind of payer | holds for all 2,904 pairs across issues, all sixteen kinds of payer pair (A5, B5, C, D on each side) | holds |
| The only symmetries exchange U with P and Q with R | the induced action on the four issues is that group, but the renamings of S are larger (below) | **narrowed** |
| The first free draw changes the lists with chance 2,420/17,052 | 2,804/17,052 = 701/4,263 (the 384 inside pairs also change them) | **fails** |

**Why 384 inside pairs change the lists (proof from the law).** Pay a companion c and an output name d of one issue X.
Both fillings of (c, d) of one parity flip both, so the companions' total κ_X and the output's sign d_X flip together and
σ_X = κ_X + d_X is kept. The copy's one-issue table (`turnover.md`, Lemma 4) allows (κ, d) = (0, 0) at σ_X = 0 and (1, 0),
(0, 1) at σ_X = 1. Flipping both maps (1, 0) to (0, 1) but (0, 0) to (1, 1), which is never allowed. So only σ_X = 1
survives. Lemma 3 of `turnover.md` keeps the form of the table, but one of its two classes becomes empty.

**The renamings S allows.** A transposition of two descendants carries the table onto itself exactly when both lie in one
of the sixteen groups (all 200 such pairs do, none of the 3,628 others). So every renaming of S carries groups onto groups.
Exhaustive search over the permutations of the sixteen groups that keep sizes and the 5,376 parity vectors finds **128**.
They are generated by the exchange of A5 with B5 inside each issue (16), the exchange of U's descendants with P's and of Q's
with R's (4), and **the exchange of U's output with P's output alone** (2). The last holds because on U and P the table says
only that at most one of κ_U, d_U, κ_P, d_P is odd. So the issue a name came from is a fact of the record, not of the table:
a pair of a U companion with a name of P's output is a renaming of a companion paired with a name of its own issue's output,
and "the lists a pair keeps" is bookkeeping, not a renaming invariant. The intrinsic classes are the 33 renaming classes of
group pairs (`bench/out/claims.json`; the literature's word is orbits). The exterior (304 names in parts of 2, 6 and 26) is a
separate factor, and a renaming keeps parts, so it carries exterior names only among themselves.

## The two branches, and why they are a choice the law draws

* **Branch 1**: pay (490, 514), the first name of U's A5 with the first of P's A5.
* **Branch 2**: pay (490, 538), the first name of U's A5 with the first of Q's A5.

Both are legal at the one state S. Each has chance 1/17,052 under the frozen weighting, and 1/7,172 under a weighting
uniform over legal pairs (S has 7,172 legal pairs). Their renaming classes are different: branch 1's class is the 100 pairs
of U's A5 or B5 with P's A5 or B5 (chance 100/17,052); branch 2's is the 400 pairs of an A5 or B5 of U or P with an A5 or B5
of Q or R (400/17,052). So no renaming of S carries one branch onto the other: the law draws one of two different outcomes.
Just after the pair, the descendant parts are 44, 36, 6, 6 in branch 1 and 58, 16, 6, 6, 6 in branch 2 (step 1).

## The spending schedule (supplied)

Written in full with `Plan` before any table of it is computed (`bench/run.py`, `spending_plan`).

1. **The across copy of every intact output**, in the order U, P, Q, R: (x1, x2) → A, (x3, x4) → B, (a1, b1) → C,
   (x5, x6) → D, names in increasing order. Its D is the issue's **newest output**.
2. **Doubles in every other group alive at the choice**, issue by issue in the order U, P, Q, R, groups in the order A5,
   B5, C, then Z last: pay the group's living names in increasing order two by two; an odd last name pays with the first
   name issued by the group's first double.

Every payment of the spending has both payers among the descendants of one group alive at the choice (checked in the
code). After it the code checks that none of the 92 names alive at the choice is living. In branch 1 and branch 2 the
schedule has 53 payments. **Supplied:** the preparation, the transfer, the rule, its order, the reader, the
weighting. **Left unspent:** the 304 exterior names. They lie in separate parts, the same diagram node in every branch
(checked), and no payment joins parts (`FOUR-RECEIVERS-20261216-001/review/internal.md`, "Parts never join"), so they
cannot carry a difference between branches. This is a declared deviation from a literal "every name alive".

## The readings

On the spent state of each branch, each on a fresh copy, the reader on each of the four newest outputs: verdict, the
payment refused if any, and the named price under the frozen weighting with every competitor counted. On one copy of
branch 1: the reader on Q's newest output then R's, and R's then Q's. Also read from the table: the totals over each issue's
descendants (Z counted with the second payer's issue; bookkeeping only); the lists the four newest outputs allow; the
descendant parts; the number of missing words on the descendants at one exterior; the exterior node.

## What "differs after every renaming the state allows" means here, and the three outcomes

A renaming g of S carries a branch's pair, its written spending and its readers onto the renamed ones. By commutation
(`FOUR-RECEIVERS-20261216-001/review/internal.md`, "Commutation") a different order of the written payments only renames
issued names, so the verdicts of the renamed branch are the verdicts composed with the action of g on the four outputs. That
action is computed from the 128 group-level renamings (expected: the exchanges of U's output with P's and of Q's with R's,
four in all). One reader's verdict is not invariant: the exchange of Q with R carries branch 2 onto a pair across U and R,
after which Q's newest output can read odd. So the comparison is of the whole vector of verdicts, and the result is led by
the number of paying readers, which every bijection of the outputs keeps. Each registered comparison has one of three
outcomes (coded in `bench/run.py`, `compare`):

* **differs**: no renaming of the outputs that S allows carries branch 2's verdict vector onto branch 1's.
* **coincides**: some renaming matches the verdicts and the readers' prices, and the tables agree: the descendant parts and
  the number of missing words at one exterior, just after the drawn payments and after the spending, and, where the table
  just after them is every mixed word of its parity vectors over the groups (checked by an exact count), an explicit
  bijection of groups that keeps sizes and carries one set of parity vectors onto the other (then a renaming of the table).
* **neither**: the verdicts match after some renaming, but prices or tables differ. No paid verdict tells the branches
  apart, though the law still does.

For the main comparison (branch 1 against branch 2) the ticket's stop reads: **differs** = memory of a drawn choice;
**coincides** = pause G19 on supplied schedules; **neither** = no memory in a paid verdict (reported as a third outcome,
which the ticket's stop does not name).

For the transfer made with the within copy (case wT below) the table is not every mixed word of its parity vectors (a
companion group can be constant there), so the search over parity vectors gives no renamings. There only the exchanges of
U with P and of Q with R are used, which are renamings by Lemma 3 (one factor per issue, the same one-issue table for all
four) and the invariance of the six lists.

## Controls and scaffold tests

| Case | Pairs drawn | What it tests | Prediction (mine) |
|---|---|---|---|
| UR | (490, 562), A5 of U with A5 of R | renaming check: the image of branch 2 under the exchange of Q with R | verdicts U, P, Q, R = refused, refused, pays, refused; **coincides** with branch 2 |
| UP-image | (496, 514), B5 of U with A5 of P | renaming check: the image of branch 1 under A5 ↔ B5 in U | **coincides** with branch 1 |
| UP2, UQ2 | (501, 525), (501, 549): C of U with C of P, of Q | a second pair of each branch's list class, in other renaming classes | the same vectors as branches 1 and 2; **differs** |
| UP-within, UQ-within | branches 1 and 2, the spending's copies made with the within choice | the copy in the spending | all four newest outputs read odd in both; **neither** |
| UU, QQ | (490, 501) inside U (A5 with C); (538, 549) inside Q | a drawn pair inside one issue's descendants | the six lists kept; all four newest outputs read odd in both; **neither** (the advisor: the missing-word counts differ) |
| none | no payment at the choice | reference | all four newest outputs read odd |
| UP-reverse, UQ-reverse | branches 1 and 2, doubles first in reverse order, then the copies R, Q, P, U | the spending order | as branches 1 and 2; **differs** |
| five-payment test | on the newest outputs of branches 1 and 2 | the reader | the same verdicts |
| wT-UP, wT-UQ | the transfer made with the within copy, then the first companion of U with the first of P, of Q ((491, 515), (491, 539)) | the transfer before the choice | no output fixed by the choice; the newest outputs allow all sixteen lists in both; **neither** or **coincides** |
| UP-R, UQ-R | branches 1 and 2, then a second drawn payment (562, 579): R's first A5 name with R's first output name; R's output then doubled as a group of five | the spending never drawing such a pair (one of 96 legal pairs that keep only σ_R = 1) | U's, P's and Q's newest outputs refused in both; an explicit group bijection just after the two payments; **coincides** |
| uniform weighting | — | the weighting | both branches keep positive chance (1/7,172); verdicts depend on legality only |

Dropped before the freeze, on the advisor's check: the choice drawn at the collected cut (cut-UP, cut-UQ). It leaves
different issues intact (Q and R against P and R), so the two branches read different outputs, no renaming at the cut
carries one set onto the other, and the comparison says "differs" whatever the verdicts. The transfer is tested by wT.

Not run: another preparation (the 80 payments to the cut are not cheap to replace; the second history is the first with P
and Q exchanged, a renaming only); any branch whose first pair contains an output name; free draws after the choice beyond
UP-R and UQ-R (the advisor's direction 2).

Checks coded for every case: every spending payment has both payers among one group's descendants; every name alive just
after the drawn payments is spent; the exterior is the same diagram node as at S; and, since the exchange of U's output with
P's alone fixes every companion pair, U's and P's newest outputs get the same verdict in every case from the across transfer.

## Predictions

| # | Prediction | Advisor | Mine |
|---|---|---|---|
| 1 | Every payment of the spending is legal in both branches (53 each), and the 92 names are spent | 0.95 | 0.95 |
| 2 | The totals, literally (with the shift of one per payment inside an issue's descendants and one for the second payer's issue at the choice): 0101, 0110, 1001, 1010 in branch 1 (shift 0011 of the four kept lists); 0101, 0110, 1100, 1111 in branch 2 (shift 0101 of 0000, 0011, 1001, 1010) | 0.95 | 0.95 |
| 3 | Q's newest output reads odd in branch 1 and is refused in branch 2 | 0.95 | 0.95 |
| 4 | The newest outputs allow 0000, 0001, 0010 in branch 1 and 0000, 0001 in branch 2 | 0.95 | 0.9 |
| 5 | Verdicts (U, P, Q, R): refused, refused, pays, pays in branch 1; refused, refused, refused, pays in branch 2; 2 paying readers against 1; **differs** | 0.93 | 0.9 |
| 6 | In branch 1, Q then R on one copy is refused at R's last trial, and R then Q at Q's | 0.93 | 0.9 |
| 7 | The final descendant parts differ between the branches | 0.95 | 0.85 |
| 8 | The five-payment test gives the same verdicts | 0.85 | 0.85 |
| 9 | UU and QQ give equal verdicts | 0.93 | 0.9 |
| 10 | wT: no paid difference | 0.75 | 0.75 |
| 11 | UP-R, UQ-R: coincide | 0.75 | 0.75 |
| Stop | memory of a drawn choice (**differs** for branch 1 against branch 2) | 0.93 (0.8 at the close of FOUR-RECEIVERS) | 0.9 |

The proofs behind 2–5, if they hold, are short: Lemma 3 of `turnover.md` with the groups as blocks keeps the parity
vectors of the groups through every spending payment, as long as no class becomes empty; Lemma 4 and Theorem 5 give the
newest outputs. What can fail is a class becoming empty during the spending (as the 384 inside pairs show it can), or a
reader failing its hypotheses.

## Evidence class and limits

Computation on one exact state, with proofs where they are short. Every result is about this supplied preparation,
transfer, spending rule and reader, with one drawn payment (two in UP-R and UQ-R). It is not a sample of free growth.

## Compute

Timed first: the renaming search 35 s; one case (choice, 53 payments, four readers) 18 s and 1.7 GB. Each case runs in its
own process under `systemd-run --user --scope -q -p MemoryMax=8G` (17 cases), then the merge: about eight minutes in all.

## Advisor consultation

Consulted once before the freeze (`/tmp/advisor/20261218T144126Z-drawn-choice.final.md`; Opus 5.5 at max effort standing in
for Fable 5.2; the advisor added one entry to `docs/ADVISOR_HIVEMIND.md`). Asked for counterexamples and checks on the
comparison, the unspent exterior, the referee's first objection, the schedule's failure modes and the odds. **Adopted:**

* The cut cases always compare as "differs" (different issues intact): dropped. Checked in the code before dropping.
* One reader's verdict is not renaming-invariant (Q ↔ R carries branch 2 to a U–R pair where Q's reader pays): the
  comparison is of the whole vector and leads with the number of paying readers.
* A third outcome (**neither**), and a coded "coincides" clause comparing prices, parts and counts, plus an explicit group
  bijection where the table is of that form.
* Two renaming checks: the image pairs (490, 562) and (496, 514); and U's and P's outputs getting equal verdicts in every
  companion case.
* Two scaffold tests with the same four observations: the transfer made with the within copy (wT), and one further drawn
  payment after the choice inside R's descendants (UP-R, UQ-R), which the advisor predicts erases the difference.
* Prediction 2 stated literally with its shift. I recomputed the shifts from the schedule (U 12, P 15, Q 13, R 13 payments
  in branch 1; U 12, P 13, Q 15, R 13 in branch 2, the new six's doubles counted with the second payer's issue) and they
  agree with the advisor's.
* The exterior: no change of design. The proof that it cannot carry a difference is cited, and the code asserts it is the
  same node.

**Not adopted:** nothing. One advisor claim was checked and narrowed: its group search applies only where the table is every
mixed word of its parity vectors, which fails after the within transfer (the code test found a group-level map sending an
output to a companion group there), so the wT comparison uses only the lineage exchanges, by proof.

## Freeze

The sha256 of this file and of `bench/run.py`, `bench/state.py`, `bench/check_claims.py` and `bench/words.py`, with the
time, are in `bench/out/FROZEN.txt`. Any change after it is a recorded deviation.
