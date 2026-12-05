"""Certify chronological NAE appends and ordered supplied copies."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


EXPERIMENTS = Path(__file__).resolve().parents[3]
PRIOR_PREFIX = EXPERIMENTS / "REUSE-JOINT-23-20261204-001"
PRIOR_PREFIX = PRIOR_PREFIX / "REUSE-JOINT-23-20261204-001-E001_later_free_use/growth/prefix_proof.py"
PRIOR_WORD = EXPERIMENTS / "IMMEDIATE-JOINT-23-20261204-001"
PRIOR_WORD = PRIOR_WORD / "IMMEDIATE-JOINT-23-20261204-001-E001_one_birth/offers/word_gate.py"
FORMAT = "nae-supplied-prefix-gate-v1"


def _load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_prefix = _load("_repair_quartet_prefix_proof", PRIOR_PREFIX)
WordGate = _load("_repair_quartet_word_gate", PRIOR_WORD).WordGate


def check_append(prior_stage, knot):
    """Check one unpinned new knot using exactly the supplied preceding laws."""
    return WordGate(prior_stage).check(knot)


def verify_append(prior_stage, knot, result):
    """Replay the complete covering or separating evidence for the append."""
    return WordGate(prior_stage).verify(knot, result)


def _inputs(raw, copy):
    raw, copy, _, _, _, _ = _prefix._prepare(raw, copy)
    header = {"format": FORMAT, "raw_sha256": _prefix._digest(raw),
              "copy_sha256": _prefix._digest(copy), "copy_length": len(copy)}
    return raw, copy, header


def _certify(raw, copy):
    try:
        return _prefix.issue(raw, copy)
    except ValueError as err:
        # The archived issuer distinguishes these two scientific failures
        # from malformed rosters and execution errors by their messages.
        message = str(err)
        if (message.startswith("terminal stage is missing word ")
                or (message.startswith("birth ") and message.endswith(" was missing an equal word before it was written"))):
            return None
        raise


def check_supplied(raw, copy):
    """Certify all written prefixes of a supplied copy, or its first failure.

    Prefix zero is the faithful supplied raw roster. The copy is written in
    order, with no proposal-support requirement. The first failed prefix, if
    any, is indexed from one in the copy.
    """
    raw, copy, header = _inputs(raw, copy)
    certificate = _certify(raw, copy)
    if certificate is not None:
        return {**header, "passes": True, "prefixes_certified": len(copy) + 1,
                "failed_prefix": None, "certificate": certificate}

    # "Every prefix through k passes" is monotone even when the gate on the
    # k-th roster alone is not. Retain a cover of the good side of the bracket.
    good, bad = 0, len(copy)
    while bad - good > 1:
        middle = (good + bad) // 2
        proof = _certify(raw, copy[:middle])
        if proof is None:
            bad = middle
        else:
            good, certificate = middle, proof
    if certificate is None:
        certificate = _certify(raw, ())
    if certificate is None or not copy:
        raise ValueError("the supplied raw roster is not faithful")
    failure = check_append(raw + copy[:good], copy[good])
    if failure["passes"]:
        raise RuntimeError("prefix proof disagrees with the literal append gate")
    return {**header, "passes": False, "prefixes_certified": good + 1, "failed_prefix": bad,
            "certificate": certificate, "failure": failure,
            "missing_triple": failure["missing_triple"], "missing_word": failure["missing_word"]}


def verify_supplied(raw, copy, result):
    """Replay the certificate of every earlier prefix and any first failure."""
    raw, copy, header = _inputs(raw, copy)
    if any(result[key] != value for key, value in header.items()) or type(result["passes"]) is not bool:
        raise ValueError("supplied-prefix result does not match this ordered roster")

    first_bad = result["failed_prefix"]
    if result["passes"]:
        if first_bad is not None or "failure" in result:
            raise ValueError("positive supplied-prefix result contains a failure")
        checked = _prefix.verify(raw, copy, result["certificate"])
        if checked["prefixes_certified"] != result["prefixes_certified"]:
            raise ValueError("supplied-prefix count does not match its proof")
        return {"passes": True, "failed_prefix": None, **checked}

    if type(first_bad) is not int or not 1 <= first_bad <= len(copy):
        raise ValueError("failed prefix must identify a written knot in the copy")
    earlier = copy[:first_bad - 1]
    checked = _prefix.verify(raw, earlier, result["certificate"])
    if checked["prefixes_certified"] != result["prefixes_certified"]:
        raise ValueError("supplied-prefix count does not match its proof")
    failure = verify_append(raw + earlier, copy[first_bad - 1], result["failure"])
    if (failure["passes"] or failure["missing_triple"] != result["missing_triple"]
            or failure["missing_word"] != result["missing_word"]):
        raise ValueError("failure proof does not match the first missing-word query")
    return {**checked, **failure, "failed_prefix": first_bad}
