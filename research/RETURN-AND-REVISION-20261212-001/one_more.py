"""Integration checks beyond the two compact replays."""
from clocks.check import Packet, test
from repairs.check import analyze_chain

if __name__ == "__main__":
    for m, n in [(48, 72), (144, 144), (96, 192), (192, 96)]:
        row = test(Packet(8, m), Packet(12, n), branches=(m, n) == (48, 72))
        print("Clock sizes", m, n, "age", row["first_joint_age"], "straight", row["straight_examples"])
        if "all_earliest_unions_replayed" in row:
            print("Actual distinct unions", row["all_earliest_unions_replayed"]["distinct_deck_classes"])
    n = 7
    chain = analyze_chain(n)
    cost = chain["minimum_over_old_parity_of_largest_challenge_minimum"]
    assert cost == (n - 2) // 2 + 4 and len(chain["ready_bridge_parities_before"]) == n + 2
    print("Middle knots", n, "minimum across initial classes", cost)
