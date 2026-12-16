"""Independent referee: the authors' pullback and implementation table, re-implemented
from the text of products.md (not from their code), so that both can be tested
against brute force.  Questions are lists of (frozenset of labels, required_even)."""

def canon(question):
    return tuple(sorted(((tuple(sorted(g)), int(r)) for g, r in question)))

def pull(question, a, b, F):
    """Pull a successor question back over the payment (a, b) issuing fresh labels F.
    Returns the old question, or None when the successor question is always false."""
    if question is None:
        return None
    F = list(F)
    Fs = set(F)
    old_groups = []
    W = {a, b}
    mixed_flags = []
    pieces_t = []          # size parity of each piece (free wholly fresh group or singleton)
    used = set()
    for g, r in question:
        g = set(g)
        fr = g & Fs
        used |= fr
        if not fr:
            old_groups.append((frozenset(g), r))
        elif fr == g:
            if not r:
                pieces_t.append(len(g) % 2)
            # wholly fresh required-even group: contributes nothing
        else:
            W |= (g - Fs)
            mixed_flags.append(r)
    pieces_t.extend([1] * len(Fs - used))
    d = len(pieces_t)
    if d == 0 or (d == 1 and pieces_t[0] == 1):
        return None
    row2 = (d == 1 and pieces_t[0] == 0) or (d == 2 and pieces_t == [1, 1])
    forced = row2 and all(mixed_flags)
    if forced:
        assert len(W) % 2 == 0, 'pulled required-even group of odd size'
    return old_groups + [(frozenset(W), int(forced))]

def cost(size, req, q):
    if not req:
        return size - 1
    return (q - 1) * size - q + 2

def implement(question, next_label, q, order='lifo'):
    """The prescribed sequence of named payments for a question whose groups are sets
    of living labels.  Fresh labels are issued consecutively from next_label."""
    pending = [(sorted(g), int(r)) for g, r in sorted(question, key=lambda x: min(x[0]))]
    seq = []
    lab = next_label
    while pending:
        g, r = pending.pop() if order == 'lifo' else pending.pop(0)
        x, y, rest = g[0], g[1], g[2:]
        F = list(range(lab, lab + q))
        lab += q
        seq.append((x, y))
        new = []
        if not r:
            if rest:
                new.append((rest + [F[0]], 0))
        else:
            if not rest:
                new.append((F, 0))
            else:
                s1, s2 = rest[:1], rest[1:]
                new.append((s1 + [F[0]], 1))
                new.append((s2 + [F[1]], 1))
                new.append((F[2:], 0))
        pending.extend(new)
    return seq

def pull_sequence(seq, start_next_label, q, final=()):
    """Pull the final question (default: the empty family) back along the sequence."""
    labels = [list(range(start_next_label + k * q, start_next_label + (k + 1) * q)) for k in range(len(seq))]
    Q = list(final)
    for (a, b), F in zip(reversed(seq), reversed(labels)):
        Q = pull(Q, a, b, F)
        if Q is None:
            return None
    return Q
