"""Decide whether to offer two particular available names using their present knots."""


def selected(x, y, adj, d):
    """x,y hold the proposed names. adj[t][u] counts names shared by t,u.
    d[t] is the number of shared names of t. No input is ordered by age.
    """
    def count(p, multiplicity, degree):
        return sum(w == multiplicity and d[t] == degree for t, w in adj[p].items())

    def active(p):
        return count(p, 1, 2) and count(p, 2, 2)

    if max(d[x], d[y]) > 7 or (x == y and d[x] > 6):
        return False
    a, b = sorted((d[x], d[y]))
    if (a, b) == (2, 2):
        for p in adj[x].keys() & adj[y].keys():
            if d[p] != 8 or not active(p):
                continue
            singles = count(p, 1, 2)

            def first(t):
                return adj[p].get(t) == 1 and any(
                    d[h] in (3, 4) and h in adj[p] for h in adj[t])

            def last(t):
                return adj[p].get(t) == 2

            if singles == 3:
                if x == y and first(x):
                    return True
            elif singles == 2 and not count(p, 2, 4):
                if x == y and last(x):
                    return True
            elif singles in (1, 2) and ((first(x) and last(y)) or (first(y) and last(x))):
                return True
        return False
    if (a, b) in ((3, 3), (3, 5)):
        return x != y and any(d[t] == 2 for t in adj[x].keys() & adj[y].keys())
    if (a, b) == (2, 4):
        u, f = (x, y) if d[x] == 2 else (y, x)
        return f in adj[u] and all(d[v] == 4 for v in adj[u]) and any(
            d[p] == 8 and w == 1 and not active(p) for p, w in adj[f].items())
    return x == y and a == 6
