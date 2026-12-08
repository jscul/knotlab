"""Read the walk-law run: the pairing ladder (frozen and rerun, full panel first) and the separate recheck on every census,
then the counts per arm, by reusing the missing-cells reader on this study's folder (as ONE-LAW-CHANCE's read_olc.py).
Run from the repository root:
  .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/read_walk.py --ladder
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'MISSING-CELLS-20261208-001'))
import read_cells   # noqa: E402

read_cells.HERE = HERE

if __name__ == '__main__':
    read_cells.main()
