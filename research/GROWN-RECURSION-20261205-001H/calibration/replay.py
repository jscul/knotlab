"""Verify the sealed source, amended finite tables and raw-menu accounting without drawing offers."""

from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT, TICKET = HERE.parents[2], HERE.parent.name
CODE = ROOT / "experiments" / TICKET / (TICKET + "-E001_free_after_all_grown")
sys.path.insert(0, str(CODE))
import physical
import reading


class Table:
    """Direct, finite assignment enumeration, independent of the SAT backing of the reader."""

    def __init__(self, states):
        self.states = tuple(states)

    def read_units(self, literals):
        return next((x for x in self.states if all(bool(x & (1 << (abs(unit) - 1))) == (unit > 0) for unit in literals)), None)


def mate_tables():
    h, old = 48, 47
    axes = reading.target(h)
    original, other_original = 0x123, 0x122
    original_mask, flip_mask = (1 << 27) - 1, (1 << 49) - 1
    cut = original | (1 << h) | (1 << old)
    pre_same_h = original | (1 << h)
    positive = original
    wrong_old = original | (1 << old)
    fixtures = {}
    for index, sign in enumerate(reading.WORDS):
        invert = flip_mask if index else 0
        before = Table(x ^ invert for x in (pre_same_h, positive, wrong_old, other_original))
        after_positive = Table((positive ^ invert,))
        after_negative = Table((wrong_old ^ invert, other_original ^ invert))
        states = {((original ^ invert) & original_mask): cut ^ invert}
        one = reading.newest_mates(states, before, after_positive, axes, sign, sign)
        zero = reading.newest_mates(states, before, after_negative, axes, sign, sign)
        assert one["post_dual_reversal_count"] == 1 and zero["post_dual_reversal_count"] == 0
        assert one["pre_same_h_count"] == zero["pre_same_h_count"] == 1
        old_inconsistent_pin = reading.read.literals(axes, sign) + reading.read.literals((old,), reading.sat.flip(sign[reading.SLOT]))
        assert after_positive.read_units(old_inconsistent_pin) is None and after_negative.read_units(old_inconsistent_pin) is None
        fixtures[sign] = {"dual_reversal_positive": one, "different_original_or_same_old_negative": zero,
                          "old_both_post_conditions_inconsistent": True}
    return fixtures


def ledger_fixture(menu, digest):
    accounts = object.__new__(physical.Menus)
    accounts.digest = digest
    mutated = {**menu, "exact_raw_mass": (1, 8)}
    raw = [[1, 1, [2, 3], 4, [2, 3, 4], "refused", "synthetic"],
           [2, 1, [2, 3], 3, [2, 3, 3], "repeat", "synthetic"],
           [3, 1, [2, 3], 5, [2, 3, 5], "accepted", "synthetic"]]
    accounts.entries = {65: {"serial": 1, "before_birth": 65, "accepted": {}, "menu": mutated}}
    accounts.choices = {65: {((7, 8, 9), (7, 8), 9)}}
    result = accounts.bind_raw({"raw": raw, "raw_sha256": digest(raw), "terminal_local_birth": 1})
    assert Fraction(*result["sum_conditional_raw_masses"]) == Fraction(3, 8)
    assert Fraction(*result["one_minus_mass_product"]) == Fraction(343, 512)
    assert result["counts"]["raw_offers_with_nonempty_menu"] == 3
    return result


def source_read(reader):
    expect = {"omit_64": 26, "omit_second": 21, "omit_mark": 85, "bare_K": 8, "omit_D": 1, "omit_J": 1}
    literal = reading.literal_routes(reader.stage, reader.cuts)
    n, result = reading.engine.source.width(reader.stage), {}
    for word in reading.WORDS:
        identities = {}
        for name, stage in literal.items():
            states = reading.engine.original_models(stage, reading.W, word, n)
            assert len(states) == expect[name]
            identities[name] = {hex(u): hex(x) for u, x in states.items()}
        neutral = reader.arms["fresh_null_64"]
        states = reading.engine.original_models(neutral.stage, neutral.names(reading.W), word, n + 2)
        assert set(map(hex, states)) == identities["omit_64"].keys()
        result[word] = identities
    return result


def main():
    started = perf_counter()
    reader = reading.fixed()
    ready = perf_counter()
    menu = reader.menu()
    menu_time = perf_counter() - ready
    fresh = reader.fresh_payers()
    assert (fresh["held"], fresh["physical"], len(fresh["common"])) == (188, 185, 174)
    assert not menu["eligible_holders"] and menu["exact_raw_mass"] == [0, 1]
    assert set(reader.initial) == set(reading.PAID) and len(reader.initial) == 20
    cohorts = source_read(reader)
    proofs = mate_tables()
    physical_runtime = physical.inherited_physical().registered()
    accounting = ledger_fixture(menu, physical_runtime.digest)
    data = {"origin": reader.origin, "source_status": reader.source, "control_gates_and_projections": reader.initial,
            "source_originals": cohorts, "fork_menu": menu, "fresh_legal_payers": fresh, "amended_mates": proofs,
            "synthetic_exposure_ledger": accounting, "fresh_draws": 0}
    packed = gzip.compress(json.dumps(data, separators=(",", ":")).encode(), mtime=0)
    (HERE / "fork.json.gz").write_bytes(packed)
    summary = {"source_stage_sha256": reader.origin["stage_sha256"], "new_draws": 0, "records": reader.origin["references"],
               "paid_histories": len(reader.initial), "source_counts_each_sign": {word: {k: len(v) for k, v in roles.items()}
                                                                                 for word, roles in cohorts.items()},
               "fresh_held": 188, "fresh_physical": 185, "fresh_all_twenty": 174, "first_menu_raw_mass": menu["exact_raw_mass"],
               "matched_64_template": reader.origin["source_preparation"]["selection"],
               "amended_mate_tests": {w: [r["dual_reversal_positive"]["post_dual_reversal_count"],
                                           r["different_original_or_same_old_negative"]["post_dual_reversal_count"]] for w, r in proofs.items()},
               "exposure_fixture_sum": accounting["sum_conditional_raw_masses"], "full_gzip_sha256": sha256(packed).hexdigest(),
               "code_sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in (CODE / "reading.py", CODE / "physical.py")},
               "seconds": {"source": round(ready - started, 4), "first_menu": round(menu_time, 6),
                           "end_total": round(perf_counter() - started, 4)}}
    (HERE / "calibration.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
