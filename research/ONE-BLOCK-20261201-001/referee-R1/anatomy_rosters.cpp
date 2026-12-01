// Exact equal-word exclusions via joins on disjoint zero pairs.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

using Mask = std::uint64_t;
using Triple = std::array<int, 3>;

struct BareChain {
    int names;
    // The last three values are an eight-state transfer relation. A powerset
    // state records all suffixes still allowed at that position.
    std::array<std::array<unsigned char, 256>, 2> transition{};
    std::vector<std::array<unsigned char, 256>> free_run;

    explicit BareChain(int n) : names(n), free_run(n + 1) {
        for (int allowed = 0; allowed < 256; ++allowed) {
            for (int suffix = 0; suffix < 8; ++suffix) {
                if (!(allowed & (1 << suffix))) continue;
                for (int next = 0; next < 2; ++next) {
                    if ((suffix & 1) == next && (suffix >> 2) == next) continue;
                    int moved = 1 << (((suffix << 1) & 7) | next);
                    transition[1][allowed] |= moved;
                    if (!next) transition[0][allowed] |= moved;
                }
            }
            free_run[0][allowed] = allowed;
        }
        for (int r = 1; r <= n; ++r)
            for (int allowed = 0; allowed < 256; ++allowed)
                free_run[r][allowed] = transition[1][free_run[r - 1][allowed]];
    }

    bool excludes(Mask pinned) const {
        int initial = ((pinned & 1) << 2) | (pinned & 2) | ((pinned & 4) >> 2);
        int allowed = 0;
        for (int suffix = 0; suffix < 8; ++suffix)
            if (!(suffix & initial)) allowed |= 1 << suffix;
        int position = 3;
        for (Mask remainder = pinned & ~Mask(7); remainder; remainder &= remainder - 1) {
            int next = std::countr_zero(remainder);
            allowed = transition[0][free_run[next - position][allowed]];
            if (!allowed) return true;
            position = next + 1;
        }
        return !free_run[names - position][allowed];
    }
};

struct Join {
    struct Block { Mask mask; Triple pairs; Triple names; };
    int n;
    std::vector<Mask> zero_pairs;
    std::vector<Block> blocks;
    std::vector<std::vector<int>> first_pair_to_block;
    std::vector<Mask> third_pair_options;
    int pair_count, words;
    std::uint64_t exclusions = 0;

    Join(int names, const std::vector<Triple>& laws) : n(names) {
        std::vector<std::vector<int>> id(n, std::vector<int>(n, -1));
        for (int i = 0; i < n; ++i) for (int j = i + 1; j < n; ++j) {
            bool in_a_law = std::any_of(laws.begin(), laws.end(), [i, j](const Triple& law) {
                return std::find(law.begin(), law.end(), i) != law.end()
                    && std::find(law.begin(), law.end(), j) != law.end();
            });
            if (!in_a_law) {
                id[i][j] = id[j][i] = zero_pairs.size();
                zero_pairs.push_back((Mask(1) << i) | (Mask(1) << j));
            }
        }
        pair_count = zero_pairs.size();
        words = (pair_count + 63) / 64;
        third_pair_options.resize(std::size_t(pair_count) * pair_count * words);
        first_pair_to_block.resize(pair_count);
        for (int i = 0; i < n; ++i) for (int j = i + 1; j < n; ++j) for (int k = j + 1; k < n; ++k) {
            if (id[i][j] < 0 || id[i][k] < 0 || id[j][k] < 0) continue;
            first_pair_to_block[id[i][j]].push_back(blocks.size());
            blocks.push_back({(Mask(1) << i) | (Mask(1) << j) | (Mask(1) << k),
                              {id[i][j], id[i][k], id[j][k]}, {i, j, k}});
        }
    }

    Mask* row(int a, int b) { return &third_pair_options[(std::size_t(a) * pair_count + b) * words]; }

    template <class Excludes>
    void fill(Excludes excludes) {
        // For each eligible six-name set, record all those partitions into
        // eligible pairs that give three zero-majority blocks.
        auto examine = [&](const auto& step, int start, int left, Mask mask) -> void {
            if (left) {
                for (int i = start; i <= n - left; ++i) step(step, i + 1, left - 1, mask | (Mask(1) << i));
                return;
            }
            if (!excludes(mask)) return;
            ++exclusions;
            std::array<int, 15> pairs{};
            int count = 0;
            Mask s = mask;
            while (s) {
                int a = std::countr_zero(s);
                s &= s - 1;
                for (Mask t = s; t; t &= t - 1) {
                    int b = std::countr_zero(t);
                    int id = pair_id[a * n + b];
                    if (id >= 0) pairs[count++] = id;
                }
            }
            for (int i = 0; i < count; ++i) {
                int a = pairs[i];
                for (int j = i + 1; j < count; ++j) {
                    int b = pairs[j];
                    if (zero_pairs[a] & zero_pairs[b]) continue;
                    Mask tail = mask ^ zero_pairs[a] ^ zero_pairs[b];
                    int c = pair_id[std::countr_zero(tail) * n + (63 - std::countl_zero(tail))];
                    if (c <= b) continue;
                    for (auto [x, y, z] : {Triple{a, b, c}, Triple{b, a, c}, Triple{a, c, b}, Triple{c, a, b},
                                            Triple{b, c, a}, Triple{c, b, a}})
                        row(x, y)[z / 64] |= Mask(1) << (z % 64);
                }
            }
        };
        pair_id.assign(n * n, -1);
        for (int id = 0; id < pair_count; ++id) {
            Mask p = zero_pairs[id];
            pair_id[std::countr_zero(p) * n + (63 - std::countl_zero(p))] = id;
        }
        examine(examine, 0, 6, 0);
    }

    std::uint64_t emit_rosters() {
        std::vector<Mask> with_first(std::size_t(pair_count) * words), available(words);
        std::uint64_t total = 0;
        for (int a = 0; a < int(blocks.size()); ++a) {
            const auto& one = blocks[a];
            for (int p = 0; p < pair_count; ++p) {
                for (int w = 0; w < words; ++w)
                    with_first[p * words + w] = row(one.pairs[0], p)[w] & row(one.pairs[1], p)[w] & row(one.pairs[2], p)[w];
            }
            for (int b = a + 1; b < int(blocks.size()); ++b) {
                const auto& two = blocks[b];
                if (one.mask & two.mask) continue;
                Mask earlier = one.mask | two.mask;
                int lowest_allowed = two.pairs[0];
                for (int w = lowest_allowed / 64; w < words; ++w)
                    available[w] = with_first[two.pairs[0] * words + w] & with_first[two.pairs[1] * words + w]
                                 & with_first[two.pairs[2] * words + w];
                for (int w = lowest_allowed / 64; w < words; ++w) {
                    for (Mask bits = available[w]; bits; bits &= bits - 1) {
                        int p = 64 * w + std::countr_zero(bits);
                        for (int c : first_pair_to_block[p]) {
                            const auto& three = blocks[c];
                            if (c <= b || (earlier & three.mask)) continue;
                            if (!(available[three.pairs[1] / 64] & (Mask(1) << (three.pairs[1] % 64)))) continue;
                            if (!(available[three.pairs[2] / 64] & (Mask(1) << (three.pairs[2] % 64)))) continue;
                            for (const auto& names : {one.names, two.names, three.names})
                                for (int id : names) std::cout << id << ' ';
                            std::cout << '\n';
                            ++total;
                        }
                    }
                }
            }
        }
        return total;
    }

private:
    std::vector<int> pair_id;
};

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::vector<Triple> laws;
    int n;
    if (std::string(argv[1]) == "table") {
        int count;
        std::cin >> n >> count;
        laws.resize(count);
        for (auto& law : laws) std::cin >> law[0] >> law[1] >> law[2];
        std::vector<Mask> blocked;
        for (Mask pin; std::cin >> pin;) blocked.push_back(pin);
        std::sort(blocked.begin(), blocked.end());
        Join join(n, laws);
        join.fill([&](Mask pin) { return std::binary_search(blocked.begin(), blocked.end(), pin); });
        auto count_rosters = join.emit_rosters();
        std::cerr << "excluded prescriptions=" << join.exclusions << " candidate rosters=" << count_rosters << '\n';
    } else {
        int length = std::stoi(argv[1]);
        n = length + 3;
        for (int t = 3; t < n; ++t) laws.push_back({t - 3, t - 1, t});
        Join join(n, laws);
        BareChain chain(n);
        join.fill([&](Mask pin) { return chain.excludes(pin); });
        auto count_rosters = join.emit_rosters();
        std::cerr << "excluded prescriptions=" << join.exclusions << " candidate rosters=" << count_rosters << '\n';
    }
}
