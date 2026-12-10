"""ctypes wrapper of the referee's gate (gate.c): faithful(knots, n) and implied(knots, n). Knots are sorted triples."""
from ctypes import CDLL, POINTER, c_int, c_long, byref
from pathlib import Path
_lib = CDLL(str(Path(__file__).resolve().parent / 'libgate.so'))
_lib.faithful.argtypes = [c_int, c_int, POINTER(c_int), POINTER(c_long)]
_lib.faithful.restype = c_int
_lib.implied.argtypes = [c_int, c_int, POINTER(c_int), POINTER(c_int)]


def _arr(knots):
    flat = [v for k in knots for v in k]
    return (c_int * max(1, len(flat)))(*flat)


def faithful(knots, n):
    L = c_long(0)
    return bool(_lib.faithful(n, len(knots), _arr(knots), byref(L)))


def nsol(knots, n):
    L = c_long(0)
    _lib.faithful(n, len(knots), _arr(knots), byref(L))
    return L.value


def implied(knots, n):
    out = (c_int * max(1, len(knots)))()
    _lib.implied(n, len(knots), _arr(knots), out)
    return [bool(out[i]) for i in range(len(knots))]
