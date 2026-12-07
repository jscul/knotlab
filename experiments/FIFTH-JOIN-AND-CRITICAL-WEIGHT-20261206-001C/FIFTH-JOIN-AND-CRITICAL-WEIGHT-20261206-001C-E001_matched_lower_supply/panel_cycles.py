"""Exact original words on the original rough lower for up to thirteen names."""

import ctypes
from functools import lru_cache
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

import numpy as np


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / 'artifacts' / FAMILY.parent.name / FAMILY.name


@lru_cache(maxsize=1)
def checker():
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.cycle-build-', dir=OUT) as scratch:
        binary = Path(scratch) / 'panel.so'
        run(['c++', '-std=c++17', '-O3', '-fPIC', '-shared', str(FAMILY / 'panel_cycles.cpp'), '-o', str(binary)], check=True)
        function = ctypes.CDLL(str(binary)).cyclic_blocker
        integers = ctypes.POINTER(ctypes.c_int)
        function.argtypes = [ctypes.c_int, integers, integers]
        function.restype = ctypes.c_int
        return function


class CyclicReading:
    def __init__(self, distances):
        self.distance = distances
        self.cache = {}
        self.call = checker()
        self.ptr = ctypes.POINTER(ctypes.c_int)

    def check(self, bits):
        if bits in self.cache:
            return self.cache[bits]
        remaining = bits
        axes = []
        while remaining:
            low = remaining & -remaining
            axes.append(low.bit_length()-1)
            remaining ^= low
        assert 3 <= len(axes) <= 13
        cost = np.ascontiguousarray(self.distance[np.ix_(axes, axes)], dtype=np.int32)
        output = (ctypes.c_int * 13)()
        size = self.call(len(axes), cost.ctypes.data_as(self.ptr), output)
        assert size >= 0
        row = {'axes': axes, 'method': 'all_simple_cycles_on_intact_three_class_lower'}
        if size:
            cycle = [axes[output[i]] for i in range(size)]
            total = sum(int(self.distance[a, b]) for a, b in zip(cycle, cycle[1:] + cycle[:1]))
            assert len(set(cycle)) == size and total <= 3 * (size - 2)
            row.update(status='missing', violating_cycle=cycle, cycle_cost=total)
        else:
            row.update(status='full', exact_number_of_original_words=1 << len(axes))
        self.cache[bits] = row
        return row
