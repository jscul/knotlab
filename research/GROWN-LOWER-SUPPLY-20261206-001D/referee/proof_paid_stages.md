# Independent native ternary verification of the paid winners

The checker reconstructs each original roster and every literal and private offer from the three hashed winner receipts. The 51-original A/A, 80-original C/C and 81-original A/C winning tapes have 24, 22 and 23 offers. Each has two separately checked standalone parent histories. These are checks of the saved winning histories and controls. [Independent checker](proof_paid_stages.py)

Each original roster and each intact old-name addition gets a complete ternary check. A ternary reading of a written knot must have its six mixed words. Every unwritten triple must have all eight words. CaDiCaL decides each required word with its first bit zero. Global complementation gives the other sign, and the two NAE clauses exclude monochromes on written knots. For an intact fresh-third offer, the new distinction can always be extended at every old state. The checker therefore keeps the certified old triple tables and queries every triple containing the fresh distinction directly.

For each literal omission, the checker compares the exact roster at each retained prefix with the earlier certified intact roster at the corresponding point. Removing the designated knot leaves all existing ternary witnesses valid for triples that still appear. The only new requirements are the erased knot’s two monochromes once all three of its names are active. Two terminal return states satisfy the full cut history, and their restrictions supply the two monochromes at every applicable prefix. The checker validates both states against each reconstructed prefix.

At each private fork, the written sponsor rows are `N(a,b,p)` and `N(a,p,q)`. Every old state extends with `p=1−a`. On a fresh replacement `N(p,q,t)`, choosing `q=1−t` also satisfies that row. The true replacement is the expected real law. The checker verifies these exact rows, the actual held payers and the exact stage decoded by erasing the new private names at every point. This proves the inherited ternary tables on the other names. CaDiCaL separately verifies every triple containing either new private distinction. A nested fork treats the already verified earlier compensated history, including its earlier private names, as the old stage. The same check therefore covers ternary triples mixing old and new private distinctions.

The largest literal pilot took 3.01 CPU seconds for 553,473 sign-reduced queries at the 80-original terminal. A corresponding fresh final arm took 0.165 CPU seconds for 36,097 queries on 9,025 triples containing either new private name. Repeated stage and focus keys share an independent SAT result, while the count of replayed prefixes includes each occurrence.

| Originals and family | Literal prefix occurrences | Private prefix occurrences | Literal triples checked directly | Private triples checked directly | Erased-knot monochrome checks |
| --- | ---: | ---: | ---: | ---: | ---: |
| [51, A/A](proof_paid_stages_51.json) | 459 | 1,034 | 492,909 | 2,560,965 | 690 |
| [80, C/C](proof_paid_stages_80.json) | 401 | 936 | 1,282,387 | 4,608,100 | 616 |
| [81, A/C](proof_paid_stages_81.json) | 430 | 986 | 1,566,189 | 4,641,406 | 654 |

All three full runs passed, covering 1,290 literal and 2,956 private prefix occurrences. The private total includes the selected controls at the earlier reinstallation and both levels of final payment. The runs took 83.04, 128.05 and 225.89 CPU seconds, respectively.
