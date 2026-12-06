"""Reconstruct the historical seven-path opportunity calculation from its raw ledger."""

from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from math import prod
from pathlib import Path
import gzip
import json
import subprocess


ROOT = Path(__file__).resolve().parents[3]
SEAL = "1b50a4bae295536cea01290699c7a4bde2aaefbd"
SCOPE = "GROWN-RECURSION-20261205-001N"
ARTIFACT = Path("artifacts", SCOPE, SCOPE + "-E001_strict")


def sealed_json(path):
    raw = subprocess.check_output(["git", "show", f"{SEAL}:{path}"], cwd=ROOT)
    content = gzip.decompress(raw) if path.suffix == ".gz" else raw
    return json.loads(content), sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def decimal(value):
    with localcontext() as context:
        context.prec = 30
        return str(Decimal(value.numerator) / Decimal(value.denominator))


def raw_masses(rep):
    directory = ARTIFACT / "suffixes" / f"rep-{rep}"
    ledger, menu_sha = sealed_json(directory / "menus.json.gz")
    tape, tape_sha = sealed_json(directory / "physical.json.gz")
    require(ledger["raw_sha256"] == tape["raw_sha256"], "Menu and physical tape differ")
    menus = {}
    for row in ledger["menus"]:
        table = row["menu"]
        aliases = {(tuple(option["payer"]), option["third"]) for option in table["qualified"]}
        require(len(aliases) == table["qualified_spellings"] == len(table["qualified"]),
                "Duplicate payment spelling or inconsistent menu size")
        n, d = row["present_names"], row["distinct_held_pairs"]
        require(all(0 <= c < n and c not in pair for pair, c in aliases),
                "Historical menu no longer contains only existing thirds")
        # The uniform paying-pair lottery takes its old third from all n names,
        # including a name in the drawn pair (which gives a syntax refusal).
        p = Fraction(9 * len(aliases), 10 * d * n)
        require(p == Fraction(*table["exact_raw_mass"]), "Alias mass differs from archived exact numerator")
        menus[row["serial"]] = (row["next_birth"], aliases, p)
    masses = []
    hits = 0
    for raw, link in zip(tape["raw"], ledger["raw_to_menu"], strict=True):
        birth, aliases, p = menus[link["menu_serial"]]
        require(raw[0] == link["raw_draw"] and birth == link["next_birth"], "Raw sequence link changed")
        qualified = (tuple(raw[2]), raw[3]) in aliases
        require(qualified == link["qualified_choice"], "Recorded qualifying verdict differs")
        hits += qualified
        masses.append(p)
    expected = ledger["totals"]
    require(expected["raw_offers"] == len(masses) and expected["offers_at_opportunity"] == sum(p > 0 for p in masses)
            and expected["qualified_offers"] == hits and sum(masses, Fraction()) == Fraction(*expected["sum_exact_raw_mass_across_draws"]),
            "Rebuilt ledger differs from the sealed aggregate")
    return masses, hits, {"menu_file_sha256": menu_sha, "physical_file_sha256": tape_sha,
                          "raw_calls": len(masses), "nonempty_calls": sum(p > 0 for p in masses),
                          "actual_hits": hits, "fixed_sum": decimal(sum(masses, Fraction())),
                          "fixed_zero_probability": decimal(prod((1 - p for p in masses), start=Fraction(1)))}


def replay():
    total_masses = []
    rows = {}
    for rep in range(1, 8):
        masses, _, rows[str(rep)] = raw_masses(rep)
        total_masses.extend(masses)
    total = sum(total_masses, Fraction())
    zero = prod((1 - p for p in total_masses), start=Fraction(1))
    return {
        "archive_seal": SEAL, "declared_old_third_weight": [9, 10],
        "raw_calls": len(total_masses), "nonempty_calls": sum(x > 0 for x in total_masses),
        "actual_hits": sum(row["actual_hits"] for row in rows.values()), "per_replicate": rows,
        "sum_of_predraw_probabilities": [total.numerator, total.denominator],
        "sum_decimal": decimal(total), "frozen_opportunity_zero_probability": [zero.numerator, zero.denominator],
        "fixed_zero_decimal": decimal(zero), "fixed_at_least_one_decimal": decimal(1 - zero),
        "nonzero_probability_multiplicities": [
            {"probability": [p.numerator, p.denominator], "raw_calls": count}
            for p, count in sorted(Counter(x for x in total_masses if x).items())
        ],
        "target": "Independent draws against the given list of opportunities with continuation fixed. The true adaptive law may reach other menus and stops.",
    }


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True))
