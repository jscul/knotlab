"""Fixed dependencies for the saved four-level readings and raw growth."""

import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
RESULTS = ROOT / 'artifacts' / TICKET / HERE.name
RESEARCH = ROOT / 'research' / TICKET
E = 'ROUGH-CLOSING-WEIGHTS-20261206-001E'
FOURTH_FAMILY = f'{E}-E001_larger_joins'
PREVIOUS = ROOT / 'artifacts' / E / FOURTH_FAMILY
PREVIOUS_CODE = ROOT / 'experiments' / E / FOURTH_FAMILY

sys.path.insert(0, str(PREVIOUS_CODE))
try:
    import calibrate_parent_polarity
    import faithful_replay
    import local_sources
    import matched_width
    import paid_search
    import parent_polarity
    import role_bank
    import wide_reading
    from directed_cost import DirectedCosts
    from earlier import Cohorts, FirstJoin, ParentFeasibility, Section, base_payers, file_sha, names, object_sha
    from earlier import pair_donors, parents_on, prepare, read, save, signed_tests, variants_on
    from job import lower_input as saved_lower_input
    from plain_cohorts import PlainCohorts, PlainParentFeasibility
    from recovery_fast_job import short_rows
finally:
    sys.path.remove(str(PREVIOUS_CODE))
