"""Interfaces to the frozen rough role and paid depth-three checkers."""

from pathlib import Path
import sys


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
TICKET = FAMILY.parent.name
RECORD = ROOT / 'research' / TICKET
ARTIFACTS = ROOT / 'artifacts' / TICKET / FAMILY.name
OLD_ROUGH = ROOT / 'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A'
B_FAMILY = 'GROWN-LOWER-SUPPLY-20261206-001B'
D_FAMILY = 'GROWN-LOWER-SUPPLY-20261206-001D'
ROLE = ROOT / 'experiments' / B_FAMILY / f'{B_FAMILY}-E001_size_and_supply'
SAMPLES = ROOT / 'experiments' / D_FAMILY / f'{D_FAMILY}-E001_older_words'
OUTER = ROOT / 'experiments/SIXTEEN-CAUSES-20261206-001A/SIXTEEN-CAUSES-20261206-001A-E001_sixteen_roles'

original_path = sys.path[:]
try:
    sys.path[:0] = [str(p) for p in (OLD_ROUGH, ROLE, SAMPLES, OUTER)]
    import paid_join
    import role_inventory
    from lower_frames import Lower, file_sha, object_sha, read, rough_lower, rough_tape, save
    from grouped_roles import Cohorts, ParentFeasibility, certificate
    from sample_distance_frame import RankFrame
    from sample_distance_panel import signed_context, signed_lower
    from original_projection import OriginalScreen, Limits, mask, names
    from scan_pairs import base_payers, prepare, signed_tests
    from screen_catalogue import canonical, proper_first_word
    from screen_supply import FirstJoin, Section, holds_pair, pair_donors, parents_on, variants_on
finally:
    sys.path[:] = original_path
