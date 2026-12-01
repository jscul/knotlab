# Direct check of every top word on sampled rosters

The earlier actual-state test looks for the top that permits exactly the six unequal words. A grouping allowing 000 and 111 can still have a constraint that excludes a different complementary pair. This separate check asks which of all eight words occur, for every grouping on a bounded sample of rosters.

Use every saved stage with disjoint sign-bearing blocks. Draw up to 64 distinct rosters under each of two samplings, with at most 256 tries apiece. Each roster needs nine disjoint lower blocks of three. Build one block at a time, adding one unused raw distinction never held by a common law with a distinction already in its block. Under the first sampling choose uniformly among the eligible distinctions at each addition. Under the second, choose uniformly among the eligible distinctions that share a raw law with the most **previously chosen distinctions**. This concentrates the chosen distinctions among mutually meeting raw laws. Deduplicate complete rosters within each stage and sampling. The random seeds derive from the stage law list, sampling name and the integer 20261204. Test every one of the 280 partitions of each accepted roster.

For each stage obtain up to 128 different complementary pairs of allowed raw states. Their lower and upper majority readings give witnessed top words. When a complementary pair has no witness in this bank, query the raw laws with the three top values prescribed for that grouping. A satisfying state is checked against the raw laws and advances the other groupings on the same roster. An unsatisfiable query excludes both complementary words by the complement symmetry of the law and of majority. Exhausting the four queries therefore determines the entire top relation of that grouping.

Pilot on the first stored stage at the same process and memory limit. The full order is the order of the saved-stage replay. If the pilot projects beyond an hour, cut the roster count to a stated prefix before the full run. A fixed nine-block, 39-law control must recover its known nonfree upper relations, including their exact number of words. This is a sampling of structurally strict blocks. The majority of a structurally strict block need not occur in a strict bound triple. The exhaustive within-triple class is reported separately.

A targeted check uses every distinct set of lower blocks from two signs that can be jointly placed and have different focal blocks, retaining all their blocks. Each such set comes from the exhaustive crossing search. Complete it to nine lower blocks with two draws under each sampling above, with at most eight attempts per sampling, and test every grouping and all eight upper words. A set already holding nine blocks has one complete roster. The full roster can realize both sign placements because assigning the added blocks to the vacant slots always extends their original placement. A closure can give the same roster by multiple sign pairs. Count each underlying set once per stage and deduplicate fillings of that set. This check samples the remaining blocks. The pilot uses the first available stored inventories containing a joint pair.

All 157 stages finished, giving 10,048 rosters per sampling and 2,813,440 groupings per sampling. **All 5,626,880 grouping examinations realized all eight words.** The initial states sufficed for every ordinary draw and 9,830 of the 10,048 draws concentrated among meeting laws. There were 220 additional upper queries, each returning a directly verified allowed state. On the control, exactly ten groupings realized six words and the other 270 realized eight. Counts give one to each stage, sampling, distinct roster and partition. [Stage counts and control](top_image_counts.json) · [Timed pilot](top_images_pilot.json)

All 1,594 pairs of jointly placeable signs use seven lower blocks, each pair giving a distinct set of seven within its stage. Four different full rosters were obtained for every such set. Every one of the 1,785,280 groupings of these 6,376 rosters realized all eight words. The check required 2,690 extra upper queries. These counts include every jointly placeable pair on all 157 saved stages. They cover four completions per pair. [Counts by stage](top_joint_counts.json) · [Timing and smaller run](top_joint_pilot.json)

From the repository root, after the replay has written the saved stages, run:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -v 2097152
d=research/EVERY-TAKE-20261201-001/referee-R1
.venv/bin/python -B "$d/top_images.py" "$d/replay_stages_stored.jsonl.gz" --limit 1 --output "$d/top_images_pilot.json"
.venv/bin/python -B "$d/top_images.py" "$d/replay_stages_stored.jsonl.gz" --output "$d/top_image_counts.json"
.venv/bin/python -B "$d/top_joint.py" "$d/crossing_stored_inventory.jsonl.gz" --output "$d/top_joint_counts.json"
```
