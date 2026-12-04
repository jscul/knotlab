// Witness generation and whole-stage word coverage for an unsigned NAE stage.
// Search failures only request exact SAT queries. They cannot refuse a birth.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <random>
#include <vector>

using Knot = std::array<int, 3>;

static inline bool equal_knot(const uint8_t *row, const Knot &knot) {
    return row[knot[0]] == row[knot[1]] && row[knot[1]] == row[knot[2]];
}

// First 'known' clauses are satisfied in every input row. Set known=0 for
// random starting rows. Successful rows remain full model certificates.
extern "C" int repair(int n, int m, const int *triples, int known, int rows,
                      uint8_t *states, uint64_t seed, int step_limit) {
    std::vector<Knot> knots(m);
    std::vector<std::vector<int>> incident(n);
    for (int i = 0; i < m; ++i)
        for (int j = 0; j < 3; ++j) {
            knots[i][j] = triples[3 * i + j];
            incident[knots[i][j]].push_back(i);
        }

    std::mt19937_64 rng(seed);
    std::vector<int> index(m, -1), bad;
    int kept = 0;
    for (int i = 0; i < rows; ++i) {
        uint8_t *row = states + n * i;
        for (int t = known; t < m; ++t)
            if (equal_knot(row, knots[t])) {
                index[t] = static_cast<int>(bad.size());
                bad.push_back(t);
            }
        for (int step = 0; !bad.empty() && step < step_limit; ++step) {
            Knot order = knots[bad[rng() % bad.size()]];
            std::shuffle(order.begin(), order.end(), rng);
            int flip = order[0];
            if ((rng() & 7) != 0) {
                int best = 1 << 28;
                for (int x : order) {
                    int broken = 0;
                    row[x] ^= 1;
                    for (int t : incident[x])
                        if (equal_knot(row, knots[t]) && ++broken >= best) break;
                    row[x] ^= 1;
                    if (broken < best) { best = broken; flip = x; }
                    if (best == 0) break;
                }
            }
            row[flip] ^= 1;
            for (int t : incident[flip]) {
                bool now = equal_knot(row, knots[t]);
                if (now && index[t] == -1) {
                    index[t] = static_cast<int>(bad.size());
                    bad.push_back(t);
                } else if (!now && index[t] >= 0) {
                    int at = index[t], last = bad.back();
                    bad[at] = last;
                    index[last] = at;
                    bad.pop_back();
                    index[t] = -1;
                }
            }
        }
        if (bad.empty()) {
            if (kept != i) std::memcpy(states + kept * n, row, n);
            ++kept;
        } else {
            for (int t : bad) index[t] = -1;
            bad.clear();
        }
    }
    return kept;
}

// One word and its global complement form a class: relative to a, b and c
// either agree or differ. Return uncovered classes in lexicographic windows.
// Column masks must contain complete states, including any padding rows.
extern "C" int uncovered(int n, int blocks, const uint64_t *columns,
                         const int64_t *held, int m, int64_t begin, int capacity,
                         int64_t *out, int64_t *next) {
    int count = 0;
    int first_a = begin / (int64_t(n) * n);
    int first_b = (begin / n) % n, first_c = begin % n;
    for (int a = first_a; a < n - 2; ++a) {
        const uint64_t *ca = columns + a * blocks;
        for (int b = a == first_a ? std::max(a + 1, first_b) : a + 1; b < n - 1; ++b) {
            const uint64_t *cb = columns + b * blocks;
            int c0 = a == first_a && b == first_b ? std::max(b + 1, first_c) : b + 1;
            uint64_t ab0 = ca[0] ^ cb[0];
            for (int c = c0; c < n; ++c) {
                const uint64_t *cc = columns + c * blocks;
                uint64_t ac0 = ca[0] ^ cc[0];
                unsigned missing = (!(~ab0 & ~ac0)) | ((!(~ab0 & ac0)) << 1)
                    | ((!(ab0 & ~ac0)) << 2) | ((!(ab0 & ac0)) << 3);
                if (!missing) continue;
                for (int k = 1; k < blocks && missing; ++k) {
                    uint64_t ab = ca[k] ^ cb[k], ac = ca[k] ^ cc[k];
                    unsigned unavailable = (!(~ab & ~ac)) | ((!(~ab & ac)) << 1)
                        | ((!(ab & ~ac)) << 2) | ((!(ab & ac)) << 3);
                    missing &= unavailable;
                }
                if (!missing) continue;
                int64_t key = (int64_t(a) * n + b) * n + c;
                if ((missing & 1) && std::binary_search(held, held + m, key))
                    missing &= ~1u;  // The displayed NAE law excludes this class.
                if (missing) {
                    out[2 * count] = key;
                    out[2 * count + 1] = missing;
                    if (++count == capacity) {
                        *next = key + 1;
                        return count;
                    }
                }
            }
        }
    }
    *next = -1;
    return count;
}
