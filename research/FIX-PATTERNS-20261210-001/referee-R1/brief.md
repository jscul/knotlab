# Referee brief: FIX-PATTERNS-20261210-001 (a pilot stop: a set's words as a union of fixing patterns)

Independent referee in /home/jscul/p-vs-np-contact-first. Your reply is the report (the harness may refuse writes); write only inside research/FIX-PATTERNS-20261210-001/referee-R1/. Do not edit other files, commit, or stop other processes. Use .venv/bin/python from the repository root under prlimit --as=8589934592; at most 15 minutes and one or two cores per run; never use a wait loop whose command line contains the pattern it searches for. Do not import patterns.py or maximal.py: write your own reader. Input: research/LATE-KINDS-20261209-001/histories/A_7000008.json.gz (a stage of N names is the longest prefix of start + accepted knots with at most N names; each knot allows the states where its three names are not all equal).

Read instrument.md (the pilot note), patterns.py, maximal.py and pilot/*.json. The study stopped at its pilot; nothing was frozen.

1. On A_7000008 at 1,200 names (and at 600 if time allows), with S = names 100 to 115: recompute S's words R; the distinct patterns (each name of S forced to 0, forced to 1 or free, and the outside name's value for each knot holding two names of S, over all allowed words of the names outside S); the distinct sets; that their union is R; the maximal sets and their overlap bits.
2. Is the decomposition stated right (one-S knots force, two-S knots refuse an all-equal pair, a knot within S refuses its all-equal words)? Is "no simple statistic tracks S's bits within 0.3 bit" a fair reading of the pilot, or did the thread miss an obvious statistic (try at least one: patterns over a smaller set of outside names, or the patterns weighted by how many outside words give them)?
3. Wording and overclaims in instrument.md (no words from a two- or three-dimensional space for the program's objects; "knot" only).

Verdict first: confirmed / confirmed with fixes / refuted. Report what you could not check.
