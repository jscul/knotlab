#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <unordered_set>
#include <vector>

namespace {

std::uint64_t choose(int n, int k) {
    std::uint64_t result = 1;
    for (int i = 0; i < k; ++i) {
        result = result * (n - i) / (i + 1);
    }
    return result;
}

std::array<int, 3> at_rank(int n, int k, std::uint64_t rank) {
    std::array<int, 3> indices{};
    int next = 0;
    for (int j = 0; j < k; ++j) {
        for (; next <= n - (k - j); ++next) {
            const auto count = choose(n - next - 1, k - j - 1);
            if (rank < count) {
                indices[j] = next++;
                break;
            }
            rank -= count;
        }
    }
    return indices;
}

void advance(std::array<int, 3>& indices, int n, int k) {
    for (int j = k - 1; j >= 0; --j) {
        if (indices[j] < n - (k - j)) {
            ++indices[j];
            for (int i = j + 1; i < k; ++i) {
                indices[i] = indices[i - 1] + 1;
            }
            return;
        }
    }
}

struct Blockers {
    std::array<std::unordered_set<std::uint64_t>, 5> by_size;

    Blockers(const std::uint64_t* codes, std::size_t count, int size) {
        for (std::size_t i = 0; i < count; ++i) {
            const auto key = codes[i];
            const int arity = key >> 48 ? 4 : key >> 32 ? 3 : 2;
            if (arity < size) {
                by_size[arity].insert(key);
            }
        }
    }

    bool contains_proper_support(std::array<int, 5> support, int size) const {
        if (by_size[2].empty() && by_size[3].empty() && by_size[4].empty()) {
            return false;
        }
        std::sort(support.begin(), support.begin() + size);
        for (int i = 0; i < size; ++i) {
            const auto first = static_cast<std::uint64_t>(support[i] + 1);
            for (int j = i + 1; j < size; ++j) {
                const auto pair = first | (static_cast<std::uint64_t>(support[j] + 1) << 16);
                if (by_size[2].find(pair) != by_size[2].end()) {
                    return true;
                }
                if (by_size[3].empty() && by_size[4].empty()) {
                    continue;
                }
                for (int k = j + 1; k < size; ++k) {
                    const auto triple = pair | (static_cast<std::uint64_t>(support[k] + 1) << 32);
                    if (by_size[3].find(triple) != by_size[3].end()) {
                        return true;
                    }
                    if (by_size[4].empty()) {
                        continue;
                    }
                    for (int l = k + 1; l < size; ++l) {
                        const auto quartet = triple | (static_cast<std::uint64_t>(support[l] + 1) << 48);
                        if (by_size[4].find(quartet) != by_size[4].end()) {
                            return true;
                        }
                    }
                }
            }
        }
        return false;
    }
};

using RootWords = std::array<std::uint64_t, 4>;

template<int Extra, int RootCount>
bool full(const std::array<int, 5>& support, const std::uint64_t* columns,
          const std::vector<RootWords>& root_words, std::uint64_t models) {
    constexpr int word_count = RootCount << Extra;
    constexpr std::uint32_t all_words = UINT32_MAX >> (32 - word_count);
    if (models < word_count) {
        return false;
    }
    const std::size_t lanes = root_words.size();
    std::uint32_t seen = 0;
    for (std::size_t lane = 0; lane < lanes; ++lane) {
        std::uint64_t words[word_count];
        for (int i = 0; i < RootCount; ++i) {
            words[i] = root_words[lane][i];
        }
        for (int i = 0; i < Extra; ++i) {
            const auto column = columns[support[i + 2] * lanes + lane];
            const int prior_words = RootCount << i;
            for (int j = 0; j < prior_words; ++j) {
                auto ones = words[j] & column;
                words[j + prior_words] = ones;
                words[j] ^= ones;
            }
        }
        for (int w = 0; w < word_count; ++w) {
            seen |= static_cast<std::uint32_t>(words[w] != 0) << w;
        }
        if (seen == all_words) {
            return true;
        }
    }
    return false;
}

}  // namespace

extern "C" int cover_scan(
    int n, int u, int v, int size, int complement, const std::uint64_t* columns, std::uint64_t models,
    const std::uint64_t* codes, std::size_t code_count, std::uint64_t cursor, std::uint64_t limit,
    int emit, std::uint16_t* uncovered, std::uint64_t* accounting
) {
    try {
        const int extra = size - 2;
        const int roster_size = n - 2;
        const auto end = cursor + std::min(limit, choose(roster_size, extra) - cursor);
        std::vector<int> roster;
        for (int i = 0; i < n; ++i) {
            if (i != u && i != v) {
                roster.push_back(i);
            }
        }
        auto positions = at_rank(roster_size, extra, cursor);
        const Blockers blocked_supports(codes, code_count, size);
        const std::size_t lanes = (models + 63) / 64;
        std::vector<RootWords> root_words(lanes);
        std::vector<std::uint64_t> normalized;
        const auto* cover_columns = columns;
        if (complement && lanes > 0) {
            normalized.resize(n * lanes);
            cover_columns = normalized.data();
        }
        for (std::size_t lane = 0; lane < lanes; ++lane) {
            const auto left = columns[u * lanes + lane];
            const auto right = columns[v * lanes + lane];
            const auto valid = (lane + 1 == lanes && models % 64)
                ? (std::uint64_t{1} << (models % 64)) - 1
                : UINT64_MAX;
            if (complement) {
                const auto changes = left ^ right;
                root_words[lane] = {valid & ~changes, valid & changes, 0, 0};
                for (int i = 0; i < n; ++i) {
                    normalized[i * lanes + lane] = columns[i * lanes + lane] ^ left;
                }
            } else {
                root_words[lane] = {
                    valid & ~left & ~right, valid & left & ~right,
                    valid & ~left & right, valid & left & right,
                };
            }
        }
        auto complete = extra == 2
            ? (complement ? full<2, 2> : full<2, 4>)
            : (complement ? full<3, 2> : full<3, 4>);
        std::uint64_t blocked = 0, covered = 0;
        int written = 0;
        while (cursor < end && written < emit) {
            std::array<int, 5> support{u, v};
            for (int j = 0; j < extra; ++j) {
                support[j + 2] = roster[positions[j]];
            }
            if (blocked_supports.contains_proper_support(support, size)) {
                ++blocked;
            } else if (complete(support, cover_columns, root_words, models)) {
                ++covered;
            } else {
                auto* row = uncovered + static_cast<std::size_t>(written) * size;
                std::copy_n(support.begin(), size, row);
                ++written;
            }
            ++cursor;
            advance(positions, roster_size, extra);
        }
        accounting[0] = cursor;
        accounting[1] = blocked;
        accounting[2] = covered;
        return written;
    } catch (...) {
        return -1;
    }
}
