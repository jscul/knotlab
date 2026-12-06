"""Replay one authenticated full original projection with the sealed C paid tests."""

from argparse import ArgumentParser
from functools import lru_cache
import gzip
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile


ROOT = Path(__file__).resolve().parents[3]
C = ROOT / "experiments/GROWN-LOWER-SUPPLY-20261206-001C/GROWN-LOWER-SUPPLY-20261206-001C-E001_paid_top"
D = Path(__file__).resolve().parent
C_DESIGN = "76739a828779d18c47a094636f1166d2508b0e92"
D_DESIGN = "2605ba3d8f35916555644cd4bfb785bce0195f60"

sys.path.insert(0, str(C))
import search
import readout
from paid_order import replay_ordered
from paid_prefix import PrefixChecks


def input_certificate(path, expected_sha256, seal=None):
    data = path.read_bytes()
    digest = search.sha(data)
    search.require(digest == expected_sha256, "The authorized certificate bytes changed.")
    if seal:
        search.seal_file(path, seal)
    signed = json.loads(gzip.decompress(data))
    projection = signed["original_projection"]
    search.require(projection["status"] == "full"
                   and projection["original_words_verified_independently"] == 1 << len(projection["axes"]),
                   "This qualification did not finish the full original table.")
    search.require(len(signed["passing_candidates"]) == 1, "Expected exactly one separately authorized match.")
    case = signed["passing_candidates"][0]
    axes = tuple(sorted(v for v, _ in case["signed_original_pins"]))
    search.require(axes == tuple(projection["axes"]), "Original table belongs to another measurement.")
    source_path = Path(signed["base_source"]["path"])
    source_path = ROOT / source_path if not source_path.is_absolute() else source_path
    search.require(search.sha(source_path.read_bytes()) == signed["base_source"]["sha256"],
                   "Original lower growth record does not match.")
    for name, field in (("contract.json", "contract_sha256"),
                        ("sample_distance_runs.json", "sample_distance_runs_sha256")):
        field_value = signed["sample_seal"][field]
        search.require(search.sha((D / name).read_bytes()) == field_value, f"The D sample plan changed: {name}")
    document = signed | {"source_receipt": signed["base_source"], "counts": signed["source_counts"]}
    source = {"path": str(path.resolve().relative_to(ROOT)), "sha256": digest, "seal": seal}
    return document, source


def assess(document, source, *, prefix_cache=False, ordered_stop=False):
    _, prereg = search.seal_file(search.PREREG, C_DESIGN)
    _, budget = search.seal_file(C / "budget.json", C_DESIGN)
    _, design = search.seal_file(ROOT / "research/GROWN-LOWER-SUPPLY-20261206-001D/preregistration.md", D_DESIGN)
    bindings = {"live_original_screen": source, "top_protocol": prereg, "budgets": budget,
                "older_words_registration": design, "older_words_sample_hashes": document["sample_seal"]}
    replay = replay_ordered if ordered_stop else search.replay_document
    if not prefix_cache:
        return replay(document, bindings=bindings)
    original = search.cheap_roles
    original_table = readout.exact_table
    cache = PrefixChecks(tuple(map(tuple, document["base"])))
    tables = lru_cache(maxsize=1280)(original_table)
    search.cheap_roles = cache
    readout.exact_table = tables
    try:
        receipt = replay(document, bindings=bindings)
    finally:
        search.cheap_roles = original
        readout.exact_table = original_table
    receipt["exact_chronological_prefixes"] = cache.prefix.cache_info()._asdict()
    receipt["exact_identical_readout_tables"] = tables.cache_info()._asdict()
    cache.prefix.cache_clear()
    tables.cache_clear()
    return receipt


def write_output(output, result):
    data = gzip.compress((json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n").encode(), mtime=0)
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, prefix=f".{output.name}.") as target:
        target.write(data)
        target.flush()
        output.hardlink_to(target.name)
    return search.sha(data)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--input", required=True, type=Path)
    cli.add_argument("--sha256", required=True)
    cli.add_argument("--screen-seal")
    cli.add_argument("--prefix-cache", action="store_true")
    cli.add_argument("--ordered-stop", action="store_true")
    cli.add_argument("--output", required=True, type=Path)
    args = cli.parse_args()
    document, source = input_certificate(args.input, args.sha256, args.screen_seal)
    result = assess(document, source, prefix_cache=args.prefix_cache, ordered_stop=args.ordered_stop)
    digest = write_output(args.output, result)
    print(json.dumps({"case": result["results"][0]["case_id"], "n": result["n"],
                      "outcome": result["results"][0]["outcome"], "paid_top": result["paid_top"],
                      "elapsed_seconds": result["elapsed_seconds"], "peak_rss_kib": result["peak_rss_kib"],
                      "output": str(args.output), "sha256": digest}, separators=(",", ":")))


if __name__ == "__main__":
    main()
