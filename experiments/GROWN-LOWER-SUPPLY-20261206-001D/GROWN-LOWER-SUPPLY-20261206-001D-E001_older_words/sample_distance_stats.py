"""Exact binomial intervals for the conditional original restriction fractions."""

from scipy.stats import beta

from sample_distance_frame import BUCKETS


def interval(hits, total, alpha):
    if total == 0:
        return None
    low = 0.0 if hits == 0 else beta.ppf(alpha/2, hits, total-hits+1)
    high = 1.0 if hits == total else beta.ppf(1-alpha/2, hits+1, total-hits)
    return float(low), float(high)


def row_interval(statuses, alpha):
    signed = statuses.get("signed_eight", 0)
    missing = statuses.get("missing", 0)
    full = statuses.get("full", 0)
    if missing + full != signed:
        raise ValueError("A signed slot has no original-panel classification")
    return dict(statuses) | {"signed": signed, "original_missing": missing, "original_full": full,
                             "missing_fraction": missing/signed if signed else None,
                             "exact_95": interval(missing, signed, .05), "simultaneous_95": interval(missing, signed, alpha),
                             "status": "estimated" if signed else "no_signed_draws"}


def summarize(rows, alpha):
    return {"all": row_interval(rows["all"], alpha),
            **{name: {d: row_interval(rows[name][d], alpha) for d in BUCKETS} for name in ("minimum", "avoiding_shared_name")}}
