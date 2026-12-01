// Check all 280 groupings of each packing against actual allowed raw states.
#include <algorithm>
#include <array>
#include <cstdint>

using U = std::uint64_t;
struct Audit {
    const int *offset, *destination, *selection;
    const unsigned char *reading;
    const U *first_words, *rejections;
    int words, keep;
    U limit, total = 0, single = 0, covered = 0, leftover = 0;
    int *saved;
    std::array<int, 9> lower{};

    void check(U almost) {
        ++total;
        if (almost) {
            ++single;
            return;
        }
        std::array<U, 5> live{~U(0), ~U(0), ~U(0), ~U(0), (U(1) << 24) - 1};
        std::array<const unsigned char *, 9> row;
        for (int i = 0; i < 9; ++i) row[i] = reading + words * lower[i];
        for (int w = 0; w < words; ++w) {
            int pattern = 0;
            for (int i = 0; i < 9; ++i) pattern |= int(row[i][w]) << i;
            const U *dead = rejections + 5 * pattern;
            U any = 0;
            for (int j = 0; j < 5; ++j) {
                live[j] &= ~dead[j];
                any |= live[j];
            }
            if (!any) {
                ++covered;
                return;
            }
        }
        if (leftover < U(keep)) std::copy(lower.begin(), lower.end(), saved + 9 * leftover);
        ++leftover;
    }

    void visit(int node, int k, U zero, U almost) {
        if (total == limit) return;
        if (node == 0) {
            check(almost);
            return;
        }
        for (int j = offset[node]; j < offset[node + 1]; ++j) {
            const int b = selection[j];
            if (b < 0) {
                visit(destination[j], k, zero, almost);
            } else {
                lower[k] = b;
                const U marked = first_words[b];
                visit(destination[j], k + 1, zero & ~marked, zero | (almost & ~marked));
            }
            if (total == limit) break;
        }
    }
};

extern "C" void census(const int *offset, const int *dest, const int *selection,
                       const unsigned char *read, const U *first, const U *rejections,
                       int root, int words, int keep, U limit, int *saved, U *numbers) {
    Audit a{offset, dest, selection, read, first, rejections, words, keep, limit, 0, 0, 0, 0, saved};
    const U present = words >= 64 ? ~U(0) : (U(1) << words) - 1;
    a.visit(root, 0, present, present);
    numbers[0] = a.total;
    numbers[1] = a.single;
    numbers[2] = a.covered;
    numbers[3] = a.leftover;
}
