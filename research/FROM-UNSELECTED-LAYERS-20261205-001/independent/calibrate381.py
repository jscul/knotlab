"""Use only the two previously terminal intermediate examples."""

from records381 import read_at, require, save, past_path
from source381 import first_M, first_K
from intermediate381 import first_N
from source_parent import parent as parent_99
from paid_paths import all_arms, raw_arm
from payment381 import Paid, old
from transfer381 import thereafter


def example_51():
    lower = read_at("89ea3155a063b30952846670e4765a7aa3dd2ad2", past_path("donors", 1))
    old = read_at("55734fa180593362cf7ee8ef0c31ce4f3a72f5ad", past_path("later", 1))
    return tuple(map(tuple, lower["base"])), tuple(map(tuple, old["births"][:51])), tuple(
        tuple(row["held_pair"]) for row in old["accepted_events"][:51])


def example_99():
    earlier = parent_99()
    return earlier["base"], earlier["births"], earlier["payers"]


def checked_example(fixed, m, k):
    base, births, paid = fixed
    source, rooted, transfer = first_M(base, births[:m], paid[:m])
    repeated, chronology = first_K(base, births[:k], source)
    require(source["birth"] == m and repeated["birth"] == k, "The archived first M or K differs")
    mark, _, offers = first_N(base, births, paid, source, repeated, rooted, reached_cap=len(births) - k)
    return {"M": source, "K": repeated, "formation": transfer, "repeat": chronology,
            "N": mark, "intermediate": offers}


def archived_transfer():
    """Calibrate a positive with fixed archived ancestry and only the stopped suffix."""
    root = parent_99()
    n = 99
    fixed, _ = all_arms()
    real = root["base"] + root["births"]
    ancestors, local = {}, {}
    for initial, fork in fixed.items():
        if initial in ("omit_99", "fresh_true", "fresh_null"):
            label = "omit_N" if initial == "omit_99" else initial
            destination = local
        else:
            label = "intact" if initial == "keep_M_K" else initial
            destination = ancestors
        raw = raw_arm(root["base"], root["births"], initial)
        partners = []
        for private in range(fork.boundary, fork.boundary + fork.amount):
            mark = fork.lift_bits(0) >> private & 1
            sources = [v for v in range(58) if (fork.lift_bits(1 << v) >> private) & 1 != mark]
            require(len(sources) == 1, "The calibrated private bit has a different signed literal")
            partners.append((private, sources[0], mark))
        old_arm = old.Arm(raw, fork.roster, fork.boundary, fork.amount, tuple(partners))
        destination[label] = Paid(old_arm) if destination is ancestors else old_arm
    ancestors["requested_intact"] = ancestors["intact"].clone()
    require(len(real) == len(root["base"]) + n, "The calibration omits a previously accepted physical prefix")
    seal = "893320812319eeeca43a27f781730c11c1330d80"
    family = "FREE-TWO-GENERATION-20261205-001/FREE-TWO-GENERATION-20261205-001-E001_free"
    record = read_at(seal, f"artifacts/{family}/physical/group-1.json")
    births = root["births"] + tuple(map(tuple, record["births"]))
    payers = root["payers"] + tuple(tuple(e["held_pair"]) for e in record["accepted_events"])
    incoming = {"birth": n, "panel": {"holder": 45, "axes": (0, 1, 45, 10), "losses": ("0111", "1000")}}
    checked = thereafter(root["base"], births, payers, root["source"], root["repeat"], incoming,
                        (ancestors, local), reached_cap=15)
    final = checked["first_qualifying_transfer"]
    require(final and final["physical_birth"] == 114 and final["panel"]["axes"] == (60, 1, 45, 10)
            and all(r["counts"] == {"same": 24} for r in final["intact"].values()), "The known archived transfer does not independently reproduce")
    return checked


if __name__ == "__main__":
    p51 = checked_example(example_51(), 22, 30)
    p99 = checked_example(example_99(), 18, 22)
    require(p51["N"] and p51["N"]["birth"] == 51 and p51["intermediate"]["first_requested_D_pair"]["birth"] == 41,
            "The known request-paid N51 calibration does not replay under the registered rule")
    require(p99["N"] and p99["N"]["birth"] == 99, "The archived N99 no longer passes both exact fits")
    for label, row in (("51", p51), ("99", p99)):
        print(label, row["N"]["panel"]["axes"], row["N"]["local_fresh_pair"]["first_success"]["anchors"])
    print(save("archived_calibration.json.gz", {"preissued_only": True, "B375": p51, "B379": p99,
                                                "known_transfer_114": archived_transfer()}, compressed=True))
