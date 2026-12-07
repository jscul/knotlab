# Referee brief: SUBSTITUTE-UPPER-THIRDS-20261206-001

You are the independent referee for this study in /home/jscul/p-vs-np-contact-first. Write ONLY inside
research/SUBSTITUTE-UPPER-THIRDS-20261206-001/referee-R1/ (your own code, results, logs and report.md with the verdict
first: confirmed / confirmed with fixes / refuted, then one section per claim). Do not edit any other file, do not
commit, do not stop other processes. Use the repository's .venv python (it has pysat, numpy). Cap every run with
`prlimit --as=8589934592` and keep any single run under 20 minutes; use one or two cores at most. Your own checks must
not import the author's modules (you may read the author's data files, and you may run the author's scripts only to
compare outputs, saying so). Treat everything the author wrote as claims to test.

Setting: A461 clock (frozen ready lower; one upper; uniform distinct held pair; 9/10 a uniform present name as third,
1/10 the next fresh name; refused offers spend the draw; whole-stage faithfulness gate: every written triple keeps its
six mixed words, every other triple all eight). Read research/RANDOM-UPPER-JOIN-20261206-001/instrument.md and
research/SUBSTITUTE-UPPER-THIRDS-20261206-001/instrument.md first.

Claims to check, in priority order:

1. Census (research/SUBSTITUTE-UPPER-THIRDS-20261206-001/substitutions.md, verdicts/verdicts.json). Recount from the
   raw ledgers with your own code: extensions/paid_panel/ledger.jsonl, donors/credits.json, replay/signed_index.json,
   closing/two-cause-*.json.gz, closing/elementary-139-{14,18}-145-earlier-reading.json.gz, closing/terminal.json,
   renewed/cases.json.gz, and the menu research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json.
   Check: 0 of 1,110 pay the requested depth at once; 782 earn it later (92 of 130 on 47 originals, 690 of 980 on 139);
   every earner is original (name < 47 or < 139); 24 of 45 upper-born substitutes were tested at the requested depth
   and 21 were skipped without a test (extensions/enclosing.py around lines 77-78); 471 pay their local depth at once
   (469 elementary + 141, 144 at 139/20); six credits need exactly one further old write. Spot-check at least two
   credited receipts per family by recomputing, with your own SAT code on the literal stages, that the lost words are
   allowed before and absent after, and that omitting the substitute's birth returns both words.

2. Repeat closing (repeat/finding.md, repeat/fresh_g54.json.gz, repeat/repeat.py). After the ten archived births on
   47 originals, fresh 54 on (49,53) then old N(49,52,54): check with your own code that on axes (3,4,7,13,19,21,54)
   the words 0010111 and 1101000 are allowed before and absent after, that each of lower knots 5, 2, 15, 14 (zero-based
   in the 54-knot lower) and each of the parent-mark births 4 and 8, omitted, returns both words, and that the whole
   twelve-birth upper is faithful at every prefix. The lower and tape come from same_payer_replay.sources() data:
   research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A/paid/rough-01-47/01.json.gz (you may load the lower knots and the
   ten moves by reading the archive or by calling the author's loader once and saving them; say which).

3. Route theorem (proofs/SUBSTITUTE-UPPER-THIRDS-20261206-001P/.../proof.md, section 2, and the estimate it cites in
   research/SUBSTITUTE-UPPER-THIRDS-20261206-001/probability/proof.md "One free old choice followed by two specified
   old thirds" and research/RANDOM-UPPER-JOIN-20261206-001/repetition/proof.md). Check each inequality, the "at most two
   enrollments per width" claim, the r = 1 case, and whether the three credited families fit the hypotheses (each
   substituted payer (x,h) has h introduced on a pair containing x by the birth just before; count the later named old
   writes r per credited route). Look for a counterexample or a missing hypothesis.

4. Simulation and pinning (dilution/finding.md, dilution/sim.py, dilution/pin.py, run_*.json). Independently: write
   your own A461 upper with your own exact faithfulness gate (SAT per uncovered triple word is fine) and run a short
   horizon (e.g. 300 to 600 accepted births on the 47-original lower, two seeds); compare acceptance rates by number of
   original names and the share of held pairs touching an original with the author's runs at the same birth counts.
   Then, with your own code, recompute on two of the author's saved runs (e.g. run_47_s1_b3000.json at 1,000 and 3,000
   births) the share of upper-born names held by original pins at sampled complete originals (sample inputs with a
   solver that honours random phases; note CaDiCaL ignores set_phases). Report whether "about half at one sampled
   input, 96-100% at some one of 24" holds.

5. Overclaims. Read decision.md (if present), substitutions.md, the proof, dilution/finding.md and repeat/finding.md for
   any statement stronger than its evidence, any "typical/rare/likely" without a named weighting, and any computed
   claim stated as proved.

Report what you could not check and why. Keep the report plain.
