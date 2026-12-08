"""Read the one-law histories: the pairing ladder (frozen and rerun) and the separate recheck on every census, then the counts
per arm, by reusing the missing-cells reader on this study's folder. Run from the repository root:
  .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/read_olc.py --ladder
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'MISSING-CELLS-20261208-001'))
import read_cells   # noqa: E402

read_cells.HERE = HERE

if __name__ == '__main__':
    read_cells.main()
