# WEAVE-ROOTS-20261218-001: separate age and root choice near closing weight 3.748 (pre-freeze consultation)

You are consulted once, before freezing a bounded numerical study. Please read, from the repository root:
- research/WEAVE-ROOTS-20261218-001/brief.md (the brief)
- research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A/design.md and finding.md (the registered quadratic grade and its results)
- research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A/analysis.py (functions root_slopes, interval, grades: the exact local reading)
- experiments/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A-E001_fine_weights/fine_accretion.cpp and the archived kernel it includes (experiments/ROUGH-CLOSING-WEIGHTS-20261206-001A/.../accretion.cpp)
- artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A-E001_fine_weights/grid.md (seed vs grown local table)

Ask: counterexamples to the design, checks I should add, and the predictions you would freeze. Not a verdict.

## What the earlier data already say (exploratory, on the earlier 32 tapes; not the test)

- At every fine weight 3.740-3.760 the seed-set reading is below the grown-root reading (grid.md: e.g. 3.748 at 16M grown 2.32/1.93, seed 1.58/0.99 at 32->64/64->128).
- Closed names never change again (a closed name has no singly held pair, so it can be neither a fresh-pair end nor a center nor a partner). So a protected ball (2r < distance to selvage) is frozen forever: the seed reading at fixed radii is fixed by the first few tens of thousands of births, which is why it repeats exactly at 4M and 16M.
- Pooling the earlier protected 32->64 readings at weights 3.747-3.749, sizes >= 1M, by root birth index v (names are numbered in birth order): v<64: median 1.53 (n=93, mostly the "deepest" root, which is nearly always a seed-adjacent name); v in [32K,262K): 1.72 (n=45); [262K,2M): 2.25 (n=225); [2M,16M): 2.36 (n=156).
- At 3.748 the current selvage is far smaller than the height (16M median current selvage 5,692, height 13,432; one tape had 61 selvage names at 4M). My working intuition: the patch is a long finger whose single selvage cycle performs a near-zero-drift walk (each fresh write adds one selvage name, each close removes one; drift per write = 1 - 2 p_close); a region built while the selvage was short is narrow, so its step balls look two-fold only below about half that selvage length and look like a chain beyond. The seed region was necessarily built while the selvage was short. This is an intuition, not evidence.

## Draft frozen design

Growth: the archived kernel accretion.cpp included unchanged (sha256 517dad...), exact rational weight w/1000 reduced, Random(seed), Growth(horizon,false,false), step until N, exactly as fine_accretion.cpp. A new driver adds only measurement. Equality check before production: the registered fields (write_hash, seed_set, grown_names, deepest_name, root_curves) must equal fine_accretion's output byte for byte on several weight/seed/size triples.

Weights: 3.747, 3.748, 3.749 (3.748 and its fine-grid neighbours).

Tapes: seed = big-endian first 8 bytes of SHA256("WEAVE-ROOTS-20261218-001|accretion|tape_XX"), XX = 00..47; checked disjoint from all earlier tape seeds. Discovery 00-15; held-out 16-47 (32 tapes). Each tape is used at all three weights (paired). Checkpoints 250K, 1M, 4M, 16M names on every tape.

Root groups at each checkpoint:
1. SEED_SET: {0,1,2} as one set (registered).
2. SEED_SINGLE: names 0, 1, 2 each as a single root; per-tape median over the protected ones.
3. GROWN_HASH: the registered two lowest-hash nonseed names (birth index ~ uniform on [3,N)).
4. DEEPEST: registered deepest name (reported, not graded).
5. Age epochs E1..E7 by birth index: [3,64), [64,512), [512,4096), [4096,32768), [32768,262144), [262144,2097152), [2097152,16777216) intersected with [3,N); 8 roots per epoch by lowest fixed SplitMix hash (new constant), per-tape median over protected roots.
Covariates per root: selvage length at its birth, and min/max birth index inside its 2r ball.

Reading (unchanged): alpha(r) = log2[(B(2r)-s)/(B(r)-s)], protected iff 2r <= eccentricity, B(2r) <= N/4, 2r < distance to selvage; per-tape median over the group's protected roots, then median across tapes, >= 8 eligible tapes. Registered quadratic grade: all of the registered eight readings in [5/3, 2.4]: (1M,16->32),(1M,32->64),(4M,16->32),(4M,32->64) and (4M,32->64),(4M,64->128),(16M,32->64),(16M,64->128). On one cohort (4M,32->64) repeats, so seven distinct readings. Uncertainty: distribution-free order-statistic intervals as in analysis.py interval(); paired per-tape differences between groups on the same tape. Secondary windows 128->256 and 256->512 (sensitivity, not graded).

Stop rule on held-out tapes at 3.748:
- ONE BAND (candidate for G1): SEED_SET and GROWN_HASH both pass the registered grade.
- SEPARATION: the paired difference GROWN_HASH - SEED_SET has its >=95% distribution-free interval excluding zero at >=5 of the 7 distinct readings.
- Otherwise inconclusive.
Attribution (age vs root choice), on held-out at 3.748:
- Root-choice contrast at matched age: SEED_SET vs E1 and SEED_SINGLE vs E1 (paired).
- Age contrast at matched root choice: E1 vs E6 (and E7 where present).
- AGE if E1 is not separated from SEED_SET (paired interval includes zero at >=5/7) and E1 vs E6 is separated (>=5/7 exclude zero); ROOT if the reverse; BOTH / NEITHER otherwise.
Discovery tapes are used only for a pipeline check and to nominate the youngest epoch that passes the grade, which is then tested on held-out.

Draft predictions: P1 SEED_SET fails the grade on held-out (p~0.9). P2 GROWN_HASH passes (p~0.6; 64->128 was 1.81 at 4M before). P3 SEPARATION (p~0.7). P4 AGE attribution (p~0.6). P5 epoch medians rise with epoch at >=5/7 readings. P6 per-root 32->64 reading rises with log selvage-length-at-birth (pooled Spearman > 0.2). P7 same pattern at 3.747 and 3.749. P8 GROWN_HASH 128->256 at 16M median below 5/3.

## Questions

1. Counterexamples: how could the AGE/ROOT attribution mislead? (E1 roots are within a few steps of the seed, so their balls overlap the seed's; E1 vs SEED_SET is then not an independent contrast. Is there a better matched-age contrast, e.g. roots chosen at matched distance from the seed, or matched selvage length at birth?)
2. Is "age" better defined by absolute birth index (epoch), by the fraction v/N, or by the selvage length when the region was built? Which should be primary?
3. Is the 5-of-7 separation rule sensible given that readings at fixed radii are frozen and repeat across sizes (the 1M/4M/16M readings of one old root are not independent)? Should the rule count distinct (root, radius) readings only?
4. What would you freeze as predictions, with odds?
5. Any check that would expose the intuition (selvage-length walk makes a narrow finger; two-fold only below half the selvage length) cheaply in this run, and a known mechanism it matches (e.g. peeling / boundary-length random walks of random planar maps, critical branching)?
