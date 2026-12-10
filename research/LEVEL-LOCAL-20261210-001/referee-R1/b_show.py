import json, sys, statistics as st
for f in sys.argv[1:]:
    for r in json.load(open(f)):
        b = r['bits_full']; m = lambda xs: round(st.mean(xs) / b, 3)
        r1 = r['radius_1']; fn = r['first_names']
        print(f"{r['tag']} N={r['N']} from {r['set_from']}: knots {r['knots']}, steps-apart profile of names {r['names_by_distance']}, of knots {r['knots_by_least_distance']}; bits {b:.3f}")
        print(f"  within 1 step kept {r1['bits_radius_1']/b:.3f} ({r1['n_deleted']} deleted; of them on a name below 10: {r1['far_hold_hub']}; by tenth of birth order {list(r1['far_by_tenth'].values())})")
        print(f"  random controls kept: all {m(r1['all'])} | not on the set {m(r1['not_own'])} | not on the set or names<10 {m(r1['not_own_hub'])} | birth-matched {m(r1['age'])} | birth-matched, not on set or names<10 {m(r1['age_not_own_hub'])}")
        print(f"  without names<10 ({fn['n_deleted']} knots, {fn['first_hold_own']} on the set): {fn['bits_without_first']/b:.3f}; sparing the set's own {fn['bits_without_first_sparing_own']/b:.3f}; random {m(fn['all'])}; random not on set {m(fn['not_own'])}")
        print(f"  names 10-19 ({fn['names_10_19']['n_deleted']} knots): {fn['names_10_19']['bits']/b:.3f}; top-10 other names {fn['top10_other']['names']} ({fn['top10_other']['n_deleted']} knots): {fn['top10_other']['bits']/b:.3f}; knots per name 0-9 {fn['knots_per_first_name']}, top other {fn['top10_other']['knots_per_name']}")
