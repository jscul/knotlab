"""One 256-birth matched history per case in the optional bounded run."""

from losses import WEIGHTINGS, walk


def cases():
    for weighting, start in zip(WEIGHTINGS, (4320000, 4321000)):
        for seed in range(start, start + 64):
            yield f"{weighting}:{seed}", {"weighting": weighting, "seed": seed}


def run(case_id, payload):
    weighting, seed = payload["weighting"], payload["seed"]
    assert case_id == f"{weighting}:{seed}"
    return walk(weighting, seed, 256)
