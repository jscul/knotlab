"""Replay the five archived laws that make a change to 30 alone impossible."""
from itertools import product
import json

from census import ARCHIVE, ARCHIVE_SHA, HOLDER, OUTPUT, ROOT
from eligibility import read_sealed, require

BIRTHS = (23, 73, 59, 88, 104)
PARTNERS = (5, 22, 10, 37, 55)


def allowed(state, laws):
    return all(len({state[x] for x in knot}) == 2 for knot in laws)


def report():
    raw = read_sealed(ROOT / ARCHIVE, ARCHIVE_SHA)
    pairs = list(zip(PARTNERS, (*PARTNERS[1:], PARTNERS[0])))
    source = []
    for birth, (left, right) in zip(BIRTHS, pairs):
        knot = raw["births"][birth - 1]
        require(set(knot) == {HOLDER, left, right}, "wrong source law in the five comparisons")
        source.append(knot)
    partner_words = list(product((0, 1), repeat=len(PARTNERS)))
    solo = []
    for partner_word in partner_words:
        state = dict(zip(PARTNERS, partner_word))
        if all(allowed({**state, HOLDER: sign}, source) for sign in (0, 1)):
            solo.append(partner_word)
    require(not solo, "the five earlier laws admit a solo flip")
    leave_one_out = []
    for index, birth in enumerate(BIRTHS):
        reduced = source[:index] + source[index + 1:]
        admitted = ["".join(map(str, w)) for w in partner_words
                    if all(allowed({**dict(zip(PARTNERS, w)), HOLDER: sign}, reduced) for sign in (0, 1))]
        require(len(admitted) == 2, "the isolated five-law explanation was redundant")
        leave_one_out.append({"omit_birth_in_local_certificate_only": birth,
                              "partner_words_admitting_solo_flip": admitted})
    return {
        "source_sha256": ARCHIVE_SHA, "holder": HOLDER, "source_births_in_comparison_order": BIRTHS,
        "source_laws": source, "partners_in_comparison_order": PARTNERS, "certificate_present_by_birth": max(BIRTHS),
        "partner_assignments_checked": len(partner_words), "partner_assignments_allowing_a_solo_flip": solo,
        "local_single_omissions": leave_one_out,
        "consequence": "A solo flip of holder 30 requires each consecutive pair of the five partner names "
                       "to differ, including the last and first names. Five binary changes cannot return "
                       "to the first value. The impossibility persists in every later stage. Each single "
                       "omission check concerns only these five laws.",
    }


if __name__ == "__main__":
    result = json.loads(json.dumps(report()))
    path = OUTPUT.parent / "solo_obstruction.json"
    if path.exists():
        require(json.loads(path.read_text()) == result, "issued certificate differs from replay")
    else:
        with path.open("x") as fh:
            json.dump(result, fh, indent=2)
            fh.write("\n")
    print(path.relative_to(ROOT))
