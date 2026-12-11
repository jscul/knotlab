# Can the next pair be read from the knots alone?

**No for the exact rule tested.** All five seed signals can advance. Their first fresh write is identical, whatever signal c was chosen, namely (a,b,e). The next write of that advance uses (c,e). The five choices of c give five different permissions with the same physical history. A different pending advance could instead begin with another use of (a,b), and that option is common to all five. At this prefix no binary meeting has both inputs complete.

In the [complete six-knot comparison](first_step.json) names 1 and 2 are the shared pair, names 3 through 7 are the seed signals, and 8 was just introduced. The series of six knots is identical, down to the names and their order. If the first advance was H, (3,8) may continue it. If the first advance was A, (5,8) may continue it and (3,8) may not. Marking which seeds play H and A would still not tell us which advance was chosen. Both finite prefixes extend to fair histories by eventually attending to each pending offer.

The [bounded check](first_step.py) uses the growth replay's own individual-write operation. Its five cases cover the initial menu. This is a V0 check of the offer list, with a direct proof above. It establishes a record of unfinished work in this implementation. A rule that commits to an input later or allows different orders could behave differently. Whether one can get the same productive relationships without those records is a separate question.

[Design](first_step_design.md) · [Full rule](instrument.md)
