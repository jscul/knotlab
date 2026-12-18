"""The ordinary rule with links of ISSUE-SIZE-20261216-001/design.md, as read
here (the reading is recorded as a scaffold in the review note):

 - parts are sets of names with complete menus: a pair is legal iff both
   names are in one part; the new six joins the payers' part;
 - every shortened group that reaches two names is put aside as its own
   part, unless it is a linked older remainder R;
 - a double of an intact six in a part of more than six names links the
   four survivors R to the fresh issue U;
 - when one R name pays outside the link leaving one, U is released as a
   separate part if intact; when one U name pays outside the link, the link
   is cancelled and R is put aside if it has two;
 - an internal R-R, R-U or U-U payment cancels the link before ordinary
   splitting and before new linking; a payment touching two links applies
   the rule to each, the other payer counting as outside;
 - a double of a separate pair leaves a part of six; links across a split
   are removed.
Variants: without links; without splitting.

Runs: (a) from the original eight along both histories; (b) from the actual
roster and parts at collection (given by the law, no links), the readings
U then P, U then Q, U then R on both histories; (c) from the actual roster
and parts at the eight final payers (state 76), the four receiving payments
then the readings.
"""
import json
import sys
from fractions import Fraction
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_histories as fh  # noqa: E402
import four_law as L  # noqa: E402


class Ordinary:
    def __init__(self, parts, groups, links=None, use_links=True, split=True, next_name=None, nextgid=None):
        self.parts = [set(p) for p in parts]
        self.groups = {g: set(v) for g, v in groups.items()}
        self.gof = {n: g for g, v in self.groups.items() for n in v}
        self.links = dict(links or {})
        self.use_links = use_links
        self.split = split
        self.next_name = next_name
        self.nextgid = nextgid

    @classmethod
    def from_seed(cls, **kw):
        return cls([set(range(1, 9))], {0: set(range(1, 9))}, next_name=9, nextgid=1, **kw)

    @classmethod
    def from_law(cls, st, **kw):
        parts = [set(st.part_names(i)) for i in range(len(st.parts))]
        return cls(parts, st.groups, next_name=st.next_name, nextgid=st.npay + 1, **kw)

    def part_of(self, n):
        for i, p in enumerate(self.parts):
            if n in p:
                return i
        raise KeyError(n)

    def menu(self):
        deg = {}
        for p in self.parts:
            for n in p:
                deg[n] = len(p) - 1
        e = sum(1 for n in deg if deg[n] > 0)
        return deg, e

    def price(self, a, b):
        deg, e = self.menu()
        if self.part_of(a) != self.part_of(b):
            return Fraction(0)
        return Fraction(1, e) * (Fraction(1, deg[a]) + Fraction(1, deg[b]))

    def pay(self, a, b):
        ia, ib = self.part_of(a), self.part_of(b)
        if ia != ib:
            return False
        P = self.parts[ia]
        size_before = len(P)
        ga, gb = self.gof[a], self.gof[b]
        intact_double = (ga == gb and len(self.groups[ga]) == 6)
        was_separate_pair = (size_before == 2)
        F = set(range(self.next_name, self.next_name + 6))
        gF = self.nextgid
        self.next_name += 6
        self.nextgid += 1
        for n in (a, b):
            g = self.gof.pop(n)
            self.groups[g].discard(n)
            P.discard(n)
        self.groups[gF] = set(F)
        for n in F:
            self.gof[n] = gF
        P |= F
        released = []
        put_aside = []
        linked_R = set()
        if self.use_links:
            for R, U in list(self.links.items()):
                inR = sum(1 for g in (ga, gb) if g == R) if ga != gb else (2 if ga == R else 0)
                inU = sum(1 for g in (ga, gb) if g == U) if ga != gb else (2 if ga == U else 0)
                if inR + inU == 2:            # internal R-R, R-U, U-U
                    del self.links[R]
                elif inR == 1:                 # one R pays outside the link
                    if len(self.groups.get(R, ())) == 1:
                        if len(self.groups.get(U, ())) == 6:
                            released.append(U)
                        del self.links[R]
                elif inU == 1:                 # one U pays outside the link
                    del self.links[R]
                    if len(self.groups.get(R, ())) == 2:
                        put_aside.append(R)
            linked_R = set(self.links)
        if self.split:
            for g in {ga, gb}:
                if g in self.groups and len(self.groups[g]) == 2 and g not in linked_R and not was_separate_pair:
                    if g not in put_aside:
                        put_aside.append(g)
        for g in put_aside:
            if g in self.groups and self.groups[g] and len(self.groups[g]) < len(P):
                P -= self.groups[g]
                self.parts.append(set(self.groups[g]))
        for U in released:
            if U in self.groups and self.groups[U] <= P and len(self.groups[U]) < len(P):
                P -= self.groups[U]
                self.parts.append(set(self.groups[U]))
        if self.use_links and intact_double and size_before > 6:
            self.links[ga] = gF
        # remove links across a split
        for R, U in list(self.links.items()):
            gR, gU = self.groups.get(R, set()), self.groups.get(U, set())
            if not gR or not gU or self.part_of(next(iter(gR))) != self.part_of(next(iter(gU))):
                del self.links[R]
        self.parts = [p for p in self.parts if p]
        for g in [g for g, v in self.groups.items() if not v]:
            del self.groups[g]
        return True

    def part_sizes(self):
        return sorted((len(p) for p in self.parts), reverse=True)


def reader_pairs(names, first_fresh):
    x = sorted(names)
    A0, B0 = first_fresh, first_fresh + 6
    return [(x[0], x[1]), (x[2], x[3]), (x[4], A0), (x[5], B0)]


def main():
    out = {}
    finals, states76, pairs_h = {}, {}, {}
    for h in (1, 2):
        st, rec, info = fh.build(h)
        finals[h] = st
        pairs_h[h] = [tuple(r["pair"]) for r in rec if r["legal"]]
        s = L.State()
        for a, b in pairs_h[h][:76]:
            s.pay(a, b)
        states76[h] = s
    variants = {"linked": dict(use_links=True, split=True),
                "no_links": dict(use_links=False, split=True),
                "no_splitting": dict(use_links=True, split=False)}
    for vname, kw in variants.items():
        V = {}
        for h in (1, 2):
            # (a) from the seed
            o = Ordinary.from_seed(**kw)
            first_refusal = None
            for k, (a, b) in enumerate(pairs_h[h], start=1):
                if not o.pay(a, b):
                    first_refusal = (k, (a, b))
                    break
            V["h%d_from_seed_first_refusal" % h] = first_refusal
            # (b) from the actual roster at collection
            for second in ("P", "Q", "R"):
                o = Ordinary.from_law(finals[h], **kw)
                st = finals[h]
                seq = []
                nm = o.next_name
                U = sorted(st.groups[77])
                rp = reader_pairs(U, nm)
                g2 = {"P": 78, "Q": 79, "R": 80}[second]
                X = sorted(st.groups[g2])
                rp2 = reader_pairs(X, nm + 24)
                for (a, b) in rp + rp2:
                    pr = o.price(a, b)
                    ok = o.pay(a, b)
                    seq.append((ok, str(pr), o.part_sizes()[:4]))
                    if not ok:
                        break
                V["h%d_roster_at_collection_U_then_%s" % (h, second)] = seq
            # (c) from the roster at the eight final payers
            o = Ordinary.from_law(states76[h], **kw)
            seq = []
            for (a, b) in pairs_h[h][76:80]:
                pr = o.price(a, b)
                ok = o.pay(a, b)
                seq.append((ok, str(pr)))
            V["h%d_roster_at_76_receivers" % h] = seq
            V["h%d_roster_at_76_parts_after" % h] = o.part_sizes()[:6]
        out[vname] = V
    for vname, V in out.items():
        print("==", vname)
        for k, v in V.items():
            print("  ", k, v)
    # law's own answers for comparison
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_ordinary.json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
