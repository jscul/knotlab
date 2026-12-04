"""Regenerate one archived PAIR-GROW layer without writing to the predecessor."""

from hashlib import sha256
import json
from pathlib import Path
import random
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAIR_GROW = ROOT / "research/PAIR-GROW-20261203-001"
ARCHIVE = PAIR_GROW / "out/h2_P6_r0_pair_s_k0_R20_1.json"
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "growth"


def main():
    # The older model has its own module named grow, distinct from this experiment's producer.
    # pairgrow inserts its CHECK-ABOVE directory ahead of this script's directory.
    sys.path.insert(0, str(PAIR_GROW))
    import pairgrow as pg

    record = json.loads(ARCHIVE.read_bytes())["rows"][0]
    layers = pg.load_layers(2, "P6", 0)
    upper = layers[1]
    words = pg.A.nae_states(9, pg.A.P6)
    units = pg.components(upper)
    pools = [pg.unit_pool(unit, 2, "pair") for unit in units]
    model = pg.Layer(2, upper, units, pools, "k0", words)
    rng = random.Random(1)
    full, log, complete, _ = pg.grow_layer(model, rng, np.random.default_rng(1), "s", 20)
    measured_full = pg.read(model, full, layers, words)
    thinned = pg.thin(model, full, rng, upper)
    measured_thin = pg.read(model, thinned, layers, words)
    raw = {"units": log, "knots list": full, "grown": measured_full,
           "thinned list": thinned, "thinned": measured_thin, "finished": complete}
    raw = json.loads(json.dumps(raw))
    if any(record[k] != v for k, v in raw.items()):
        raise AssertionError("source regeneration differs from the first archived stream-one run")
    if not measured_thin["strict"] or not measured_thin["gate"] or measured_thin["knots needed at the top"] != 32:
        raise AssertionError("the regenerated starting layer does not meet its source gate")
    info = {"archive_sha256": sha256(ARCHIVE.read_bytes()).hexdigest(), "regenerated_full_knots": full,
            "regenerated_thinned_knots": thinned, "full_read": measured_full, "thinned_read": measured_thin,
            "unit_steps": log, "source_code_sha256": sha256((PAIR_GROW / "pairgrow.py").read_bytes()).hexdigest(),
            "source_order_and_evidence_equal": True}
    text = json.dumps(info, separators=(",", ":")) + "\n"
    path = OUT / "origin.json"
    if path.exists() and path.read_text() != text:
        raise ValueError("different archived reproduction receipt exists")
    if not path.exists():
        path.write_text(text)
    print(len(full), len(thinned), measured_thin["knots needed at the top"])


if __name__ == "__main__":
    main()
