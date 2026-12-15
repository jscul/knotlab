# Referee brief: UNAIDED-CONTROL-20261214-001 (does free growth set up joint control by itself?)

Independent referee in /home/jscul/p-vs-np-contact-first. Write ONLY inside research/UNAIDED-CONTROL-20261214-001/referee-R1/
(if the write of report.md is refused, return it in full in your reply). Do not edit other files, commit, or stop other
processes. Use .venv/bin/python under `prlimit --as=8589934592`; at most 20 minutes and one or two cores per run. Do not
import the authors' modules (research/UNAIDED-CONTROL-20261214-001/code/*.py); reuse your own referee code (the literal
solver and incidence engines of research/{ENABLING-CHAIN,DEEPER-RULES,THREE-INPUTS,SELF-ORGANIZE}-20261214-001/referee-R1/).

**The study.** Read context.md, instrument.md, results.md and decision.md (if present), and results/keeper_summary.json,
results/keeper_events_check.json, results/census_types.json, results/price_ref.json. Claims:
1. The two- and three-contribution all-B tapes of THREE-INPUTS have exact chances near 10^-43 and 10^-60 under both
   uniform first name then partner and uniform legal pairs; their refusals need 5 and 7 individually necessary earlier
   births (births whose six no later birth uses).
2. In free histories (200 per draw, 1,600 births), narrowings of closures with an inside birth, excluding the "spent
   parent" type, stay near 3 per 1,000 births under first names and fade under uniform pairs.
3. Keepers: in 100 free histories per draw, 1,600 births, losses (pairs of surviving names of a divided part that stop
   meeting) whose meeting returns when the inside growth of either of two separate closures (neither containing the
   other) is withheld, with the births that use names it issued: 3 losses in 2 histories under first names, 16 in 7 under
   uniform pairs; none after birth 400 and 800 respectively; never more than two keepers. The control (the all-B tapes)
   gives 4 and 5 keepers. Every two-keeper event replays on the study's two engines (results/keeper_events_check.json).

Check and press:
1. **Literal replay** of the two first-name events (seed 36 birth 81, seed 60 birth 273; draw code in code/keeper.py's
   run_random with LOSSES=3 WINDOW=40, which consumes the random stream at every dividing birth) and of two of the pairs
   events: the loss at that birth, and its return when each keeper's inside growth and its users are withheld.
2. **The instrument.** Is "closure", "narrow" and "keeper" read correctly; are nested closures excluded as intended; does
   withholding with users (often 15 to 500 births dropped) measure the keeper's growth or just the size of what is removed?
   A control: withhold a random earlier birth with a similar number of users; how often does the meeting return?
3. **Reading.** Do these events count as joint control arising without supplied choices? Is "falls with the history and
   never exceeds two keepers" fairly stated as a sampled rate (100 histories per draw, first 1,600 births), not a proof?
   Does FREE-CAUSE's bound (at most three necessary earlier payments per lost meeting under uniform pairs, from some
   stage on) bear on it?
4. **Words.** The glossary's words; no words from a space of two or three dimensions for the program's objects.

Verdict first; report what you could not check; never call anything typical, rare or likely without naming the weighting;
the publication hold applies.
