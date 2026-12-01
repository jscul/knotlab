// Finite strict-majority reader, widened to 127 distinctions (ONE-BLOCK-20261201-001): first_layer_search.cpp of
// the outside-take referee with 128-bit masks; nothing else changed. All integer masks index an ordered finite stage.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <limits>
#include <unordered_set>
#include <vector>

namespace {
using Mask = unsigned __int128;
using Roster = std::array<Mask, 3>;

struct Hash {
    std::size_t operator()(const Roster& r) const {
        std::uint64_t result = 0xcbf29ce484222325ULL;
        for (Mask value : r) {
            std::uint64_t lo = static_cast<std::uint64_t>(value), hi = static_cast<std::uint64_t>(value >> 64);
            result = (result ^ (lo ^ (lo >> 32))) * 0x100000001b3ULL;
            result = (result ^ (hi ^ (hi >> 32))) * 0x100000001b3ULL;
        }
        return result;
    }
};

Mask low(Mask s) { return s & -s; }
int count(Mask s) {
    return std::popcount(static_cast<std::uint64_t>(s)) + std::popcount(static_cast<std::uint64_t>(s >> 64));
}
int index(Mask x) {
    std::uint64_t lo = static_cast<std::uint64_t>(x);
    return lo ? std::countr_zero(lo) : 64 + std::countr_zero(static_cast<std::uint64_t>(x >> 64));
}

struct Clause {
    Mask positive, negative, marks;
    int weight() const { return count(positive | negative) + count(marks); }
    bool included(const Clause& other) const {
        return !(positive & ~other.positive) && !(negative & ~other.negative) &&
               !(marks & ~other.marks);
    }
};

struct Reader {
    int n;
    Mask universe;
    std::vector<Mask> laws, conflict, forbidden;
    std::unordered_set<Roster, Hash> visited;
    std::vector<Roster> candidates;
    std::size_t calls = 0;
    explicit Reader(int size, const Mask* first, int length)
        : n(size), universe((Mask(1) << size) - 1), laws(first, first + length),
          conflict(size, 0) {
        for (Mask law : laws)
            for (Mask s = law; s; s ^= low(s))
                conflict[index(low(s))] |= law;
    }
    bool separate(Mask x, Mask group) const {
        return !(group & conflict[index(x)]);
    }
    bool legal(Mask marks) const {
        if (count(marks) > 6) return false;
        if (count(marks) >= 4)
            for (Mask k : laws) if (count(k & marks) > 3) return false;
        return true;
    }
    // Eliminate the underlying truth variables, retaining zero-prescription flags.
    // Each clause is one factor. Its marks can only accumulate, so patterns that
    // cannot fit in two places per strict block can be discarded immediately.
    void constraints() {
        std::vector<Clause> clauses;
        for (Mask k : laws) {
            clauses.push_back({k, 0, 0});
            clauses.push_back({0, k, 0});
        }
        for (Mask s = universe; s; s ^= low(s))
            clauses.push_back({0, low(s), low(s)});

        for (Mask free = universe; free;) {
            std::array<int, 128> positives{}, negatives{};
            for (const Clause& cl : clauses) {
                for (Mask s = cl.positive; s; s ^= low(s)) ++positives[index(low(s))];
                for (Mask s = cl.negative; s; s ^= low(s)) ++negatives[index(low(s))];
            }
            Mask v = 0;
            long long best = std::numeric_limits<long long>::max();
            for (Mask s = free; s; s ^= low(s)) {
                int i = index(low(s));
                long long cost = static_cast<long long>(positives[i]) * negatives[i];
                if (cost < best) { best = cost; v = low(s); }
            }
            free ^= v;
            std::vector<Clause> a, b, rest;
            for (Clause c : clauses) {
                if (c.positive & v) { c.positive ^= v; a.push_back(c); }
                else if (c.negative & v) { c.negative ^= v; b.push_back(c); }
                else rest.push_back(c);
            }
            for (const Clause& p : a)
                for (const Clause& q : b) {
                    if ((p.positive & q.negative) || (p.negative & q.positive)) continue;
                    Mask marks = p.marks | q.marks;
                    if (legal(marks)) rest.push_back({p.positive | q.positive,
                                                      p.negative | q.negative, marks});
                }
            std::sort(rest.begin(), rest.end(), [](const Clause& c, const Clause& d) {
                if (c.weight() != d.weight()) return c.weight() < d.weight();
                if (c.positive != d.positive) return c.positive < d.positive;
                if (c.negative != d.negative) return c.negative < d.negative;
                return c.marks < d.marks;
            });
            clauses.clear();
            for (const Clause& c : rest) {
                if (std::none_of(clauses.begin(), clauses.end(),
                                 [&](const Clause& d) { return d.included(c); }))
                    clauses.push_back(c);
            }
        }
        for (const Clause& c : clauses) forbidden.push_back(c.marks);
    }
    bool fit_blocks(Mask free, int left) const {
        if (!left) return true;
        for (Mask a = free; a; a ^= low(a)) {
            Mask x = low(a);
            for (Mask b = (a ^ x) & ~conflict[index(x)]; b; b ^= low(b)) {
                Mask y = low(b);
                for (Mask c = (b ^ y) & ~conflict[index(y)]; c; c ^= low(c))
                    if (fit_blocks(free ^ x ^ y ^ low(c), left - 1)) return true;
            }
        }
        return false;
    }
    bool excludes(Mask zero) const {
        for (Mask support : forbidden) if (!(support & ~zero)) return true;
        return false;
    }
    // For a fixed pair of zeros in each block, some forbidden support must fit.
    // Extend the least incomplete still-uncovered choice. A complete zero choice
    // with no support rejects every extension at once.
    void enumerate(Roster r) {
        std::sort(r.begin(), r.end());
        if (!visited.insert(r).second) return;
        ++calls;
        std::array<std::array<Mask, 4>, 3> keep{};
        std::array<int, 3> nchoices{};
        Mask used = r[0] | r[1] | r[2];
        for (int i = 0; i < 3; ++i) {
            if (count(r[i]) < 3) keep[i][nchoices[i]++] = r[i];
            for (Mask s = r[i]; s; s ^= low(s))
                keep[i][nchoices[i]++] = r[i] ^ low(s);
        }
        int best = -1;
        Roster choice{};
        for (int i = 0; i < nchoices[0]; ++i)
            for (int j = 0; j < nchoices[1]; ++j)
                for (int k = 0; k < nchoices[2]; ++k) {
                    Mask fixed = keep[0][i] | keep[1][j] | keep[2][k];
                    int weight = count(fixed);
                    if (weight > best && !excludes(fixed)) {
                        if (weight == 6) return;
                        best = weight;
                        choice = {keep[0][i], keep[1][j], keep[2][k]};
                    }
                }
        if (best == -1) {
            for (int i = 0; i < 3; ++i) {
                if (count(r[i]) == 3) continue;
                for (Mask s = universe & ~used; s; s ^= low(s)) {
                    Mask x = low(s);
                    if (!separate(x, r[i])) continue;
                    Roster next = r;
                    next[i] |= x;
                    enumerate(next);
                }
                return;
            }
            candidates.push_back(r);
            return;
        }
        Mask fixed = choice[0] | choice[1] | choice[2];
        Mask out = used ^ fixed;
        std::array<int, 3> room{2-count(choice[0]), 2-count(choice[1]), 2-count(choice[2])};
        for (Mask bad : forbidden) {
            Mask extra = bad & ~fixed;
            if ((bad & out) || count(extra) > 6-best) continue;
            place(extra, r, room);
        }
    }
    void place(Mask extra, Roster r, std::array<int, 3> room) {
        if (!extra) { enumerate(r); return; }
        Mask x = low(extra);
        for (int i = 0; i < 3; ++i) {
            if (room[i] <= 0 || count(r[i]) == 3 || !separate(x, r[i])) continue;
            bool duplicate = false;
            for (int j = 0; j < i; ++j)
                if (r[j] == r[i] && room[j] == room[i]) duplicate = true;
            if (duplicate) continue;
            r[i] ^= x; --room[i];
            place(extra ^ x, r, room);
            r[i] ^= x; ++room[i];
        }
    }
    bool run() {
        if (n < 9 || !fit_blocks(universe, 3)) return false;
        constraints();
        if (!forbidden.empty()) enumerate({0, 0, 0});
        return true;
    }
};
}

extern "C" {
void* read_rosters(int size, const std::uint64_t* laws, int length,
                   std::uint64_t* summary) {
    // laws: two words per law, low then high
    std::vector<Mask> wide(length);
    for (int i = 0; i < length; ++i) wide[i] = (static_cast<Mask>(laws[2 * i + 1]) << 64) | laws[2 * i];
    auto* reader = new Reader(size, wide.data(), length);
    summary[0] = reader->run();
    summary[1] = reader->candidates.size();
    summary[2] = reader->forbidden.size();
    summary[3] = reader->calls;
    return reader;
}
void take_rosters(void* handle, std::uint64_t* out) {
    auto* reader = static_cast<Reader*>(handle);
    for (const auto& r : reader->candidates)
        for (Mask block : r) { *out++ = static_cast<std::uint64_t>(block); *out++ = static_cast<std::uint64_t>(block >> 64); }
    delete reader;
}
}
