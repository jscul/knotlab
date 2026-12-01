"""Retry an explicitly named difficult stage with room for alternative exact diagrams."""
import os
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import recount_repair


def setup(params):
    os.environ["LOWER_DIAGRAM_BUDGET"]="1500000"
    os.environ["LOWER_ALTERNATE_ORDERS"]="1"
    os.environ["LOWER_PHASE_TIMING"]="1"
    recount_repair.setup(params)


def cases():
    yield from recount_repair.cases()


def run(case_id,payload):
    return recount_repair.run(case_id,payload)
