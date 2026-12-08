# Referee brief: PLANT-WEAVE-JOIN-20261208-001

You are the independent referee for this study in /home/jscul/p-vs-np-contact-first. Write only inside
research/PLANT-WEAVE-JOIN-20261208-001/referee-R1/ (code, results, logs); give the report in your final message, verdict
first (confirmed / confirmed with fixes / refuted), one section per claim. Do not edit other files, commit, or stop other
processes. Use /home/jscul/p-vs-np-contact-first/.venv/bin/python; cap runs with `prlimit --as=8589934592`, under 30
minutes each, two at most at once. Do not import the author's modules (read data; run the author's scripts only to compare,
saying so). Read decision.md, finding.md, plant.py's docstring first. The A454 rule: research/ROUGH-WEAVE-20261206-001A/
accretion.py and the register entry A454; implement your own. A sister referee already checked the same construction from
the A454-alone study (research/WEAVE-ALONE-DEPTH-20261208-001/referee-R1/report.md, claim 4); do not repeat that work:
build on it.

Claims, in priority order:
1. **Legality and counts**: 62 oriented stretches (31 distinct) meet the counts on the 32 cuts (16 samples at 100 and 200
   names); 50 orders on 26 distinct stretches are legal through all eight births. Recount with your own rule.
2. **The centre is fixed**: on the four orders with both intended parts credited (plant_s0_n200.json, plant_s13_n100.json),
   the joined reading allows the centre only at the parts' value before the last close; the sibling of the intended word
   fails. Recheck with your own solver and, if you can, give a by-hand reason that holds at every stretch.
3. **The reader's two depth-two credits** fail four-to-three and pass the rest (panel, causes, sibling, part cuts at
   births 2 and 7). Recheck four-to-three with your own implementation of the archived test
   (research/GROWN-LOWER-SUPPLY-20261206-001C/GROWN-LOWER-SUPPLY-20261206-001C-E001_paid_top/readout.py `four_to_three`;
   read it, write your own).
4. **The intuition** (decision.md): the centre of an A454 close relays a value and cannot hold one. Test by brute force for
   two, four and six names between the partners, as the advisor suggested.
5. **Overclaims** in decision.md and finding.md.
Report what you could not check.
