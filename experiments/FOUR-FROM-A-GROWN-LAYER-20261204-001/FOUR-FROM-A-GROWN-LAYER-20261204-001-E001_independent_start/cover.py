"""Stream rooted supports past verified model coverage and constrained proper subsets.

The caller supplies checked full-state masks and constrained supports from one
stage. An uncovered support still needs an exact projection query. Enable
complement filling only when complementing any allowed state preserves the
stage. A scan accounts for one contiguous interval of lexicographic ranks.
Resume with the same roster, roots, size and complement setting. Adding
verified models or constrained supports preserves the exclusions behind the
cursor.
"""

from ctypes import CDLL, POINTER, c_int, c_size_t, c_uint16, c_uint64
from dataclasses import dataclass
from functools import cache
from math import comb
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Lock


@cache
def _reader():
    source = Path(__file__).with_suffix(".cpp")
    with TemporaryDirectory(prefix="rooted-cover-") as temp:
        library = Path(temp) / "cover.so"
        subprocess.run(["g++", "-std=c++17", "-O3", "-fPIC", "-shared", str(source), "-o", str(library)],
                       check=True)
        read = CDLL(str(library)).cover_scan
    words = POINTER(c_uint64)
    read.argtypes = [c_int, c_int, c_int, c_int, c_int, words, c_uint64, words, c_size_t,
                     c_uint64, c_uint64, c_int, POINTER(c_uint16), words]
    read.restype = c_int
    return read


@dataclass(frozen=True)
class Batch:
    next_cursor: int
    total: int
    blocked: int
    covered: int
    uncovered: tuple[tuple[int, ...], ...]

    @property
    def done(self):
        return self.next_cursor == self.total

    @property
    def visited(self):
        return self.blocked + self.covered + len(self.uncovered)


class Cover:
    """Accumulate sound exclusions for a fixed roster of distinctions."""

    def __init__(self, names, constrained=(), *, complement=False):
        names = tuple(names)
        if any(type(x) is not int or x < 0 for x in names) or len(set(names)) != len(names):
            raise ValueError("names must be distinct nonnegative integers")
        if len(names) > 65_535:
            raise ValueError("the native scanner uses 16-bit roster positions")
        if type(complement) is not bool:
            raise ValueError("complement must declare whether the stage is complement-closed")
        self.names = tuple(sorted(names))
        self._index = {x: j for j, x in enumerate(self.names)}
        self._complement = complement
        self._raw_mask = sum(1 << x for x in self.names)
        self._models = set()
        self._columns = [0] * len(self.names)
        self._packed = None
        self._constrained = set()
        self._codes = None
        self._lock = Lock()
        self.add_constraints(constrained)

    def add_models(self, states):
        """Add checked raw models. Names outside this scanner's roster are ignored."""
        states = tuple(states)
        if any(type(state) is not int or state < 0 for state in states):
            raise ValueError("models must be nonnegative Python integer masks")
        added = 0
        with self._lock:
            for state in states:
                state &= self._raw_mask
                if state in self._models:
                    continue
                lane = 1 << len(self._models)
                self._models.add(state)
                for i, name in enumerate(self.names):
                    if state & (1 << name):
                        self._columns[i] |= lane
                added += 1
            if added:
                self._packed = None
        return added

    def add_constraints(self, supports):
        """Add supports proved nonfree. Only strictly smaller subsets block a scan."""
        new = set()
        for support in supports:
            support = tuple(support)
            if (not 2 <= len(support) <= 4 or any(type(x) is not int for x in support)
                    or tuple(sorted(set(support))) != support or not set(support) <= self._index.keys()):
                raise ValueError("a constrained support must be a sorted set of two to four names")
            new.add(sum((self._index[x] + 1) << (16 * i) for i, x in enumerate(support)))
        with self._lock:
            added = len(new - self._constrained)
            if added:
                self._constrained.update(new)
                self._codes = None
        return added

    def scan(self, u, v, size, *, cursor=0, limit=65536, emit=128):
        """Visit up to limit ranks or emit uncovered supports, whichever comes first.

        Output supports are ordered as u, v, then ascending extras. The next
        cursor is usable after the caller has processed this batch.
        """
        if any(type(root) is not int or root not in self._index for root in (u, v)) or u == v:
            raise ValueError("roots must be two distinct roster names")
        if type(size) is not int or size not in (4, 5):
            raise ValueError("only size-four and size-five supports are scanned")
        total = comb(len(self.names) - 2, size - 2)
        if type(cursor) is not int or not 0 <= cursor <= total:
            raise ValueError("cursor is outside the support census")
        if any(type(value) is not int or value < 1 for value in (limit, emit)):
            raise ValueError("limit and emit must be positive integers")
        if cursor == total:
            return Batch(cursor, total, 0, 0, ())
        limit = min(limit, total - cursor)
        emit = min(emit, limit, 2**31 - 1)

        with self._lock:
            count = len(self._models)
            if self._packed is None:
                lanes = (count + 63) // 64
                column_type = c_uint64 * (lanes * len(self.names))
                word_mask = (1 << 64) - 1
                self._packed = column_type(*((column >> (64 * lane)) & word_mask
                                              for column in self._columns for lane in range(lanes)))
            if self._codes is None:
                self._codes = (c_uint64 * len(self._constrained))(*sorted(self._constrained))
            columns, codes = self._packed, self._codes

        found = (c_uint16 * (emit * size))()
        accounting = (c_uint64 * 3)()
        rows = _reader()(len(self.names), self._index[u], self._index[v], size, self._complement,
                         columns, count, codes, len(codes), cursor, limit, emit, found, accounting)
        if rows < 0:
            raise RuntimeError("the native coverage scan failed")
        next_cursor, blocked, covered = accounting
        advanced = next_cursor - cursor
        if not 0 < advanced <= limit or advanced != blocked + covered + rows:
            raise RuntimeError("the native coverage scan lost a rank")
        uncovered = tuple(tuple(self.names[index] for index in found[i:i + size])
                          for i in range(0, rows * size, size))
        return Batch(next_cursor, total, blocked, covered, uncovered)
