// Recount the five-triple carrier rows from the deposited direct-cover masks.
// Input is one decimal mask per line in the deposited order. Output rows
// contain five unsigned 32-bit masks, each written least-significant byte first.

#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_set>
#include <vector>

using Mask = std::uint32_t;
using Triple = std::array<int, 3>;
using Row = std::array<Mask, 5>;

constexpr int levels = 5;
constexpr int blocks = 9;
constexpr int distinctions = 3 * blocks;
constexpr int law_capacity = distinctions - 1;
constexpr std::array<Triple, levels> triples{{
    {0, 3, 6}, {0, 4, 7}, {1, 3, 7}, {2, 4, 6}, {0, 5, 8}
}};
constexpr std::array<Triple, 6> permutations{{
    {0, 1, 2}, {0, 2, 1}, {1, 0, 2}, {1, 2, 0}, {2, 0, 1}, {2, 1, 0}
}};

Mask bit(int i) {
    return Mask{1} << i;
}

Triple local_members(int id) {
    return {id / 9, id / 3 % 3, id % 3};
}

int local_id(const Triple& members) {
    return 9 * members[0] + 3 * members[1] + members[2];
}

struct Choice {
    Mask cover_mask{};
    int size{};
    std::array<Mask, 8> laws{};
    std::array<Mask, distinctions> holdings{};
};

Choice make_choice(Mask cover, const Triple& triple) {
    Choice choice;
    choice.cover_mask = cover;
    for (Mask rest = cover; rest; rest &= rest - 1) {
        const auto members = local_members(std::countr_zero(rest));
        Mask law = 0;
        for (int place = 0; place < 3; ++place) {
            const int distinction = 3 * triple[place] + members[place];
            law |= bit(distinction);
            choice.holdings[distinction] |= bit(choice.size);
        }
        choice.laws.at(choice.size++) = law;
    }
    return choice;
}

std::array<std::vector<Choice>, levels> build_options(const std::vector<Mask>& covers) {
    std::array<std::vector<Choice>, levels> options;
    Mask touched = 0;
    for (int level = 0; level < levels; ++level) {
        const auto& triple = triples[level];
        Triple permutation_counts{};
        for (int place = 0; place < 3; ++place) {
            const Mask flag = bit(triple[place]);
            permutation_counts[place] = (touched & flag) ? 1 : 6;
            touched |= flag;
        }
        std::vector<std::array<int, distinctions>> images;
        for (int p = 0; p < permutation_counts[0]; ++p) {
            for (int q = 0; q < permutation_counts[1]; ++q) {
                for (int r = 0; r < permutation_counts[2]; ++r) {
                    std::array<int, distinctions> image{};
                    for (int id = 0; id < distinctions; ++id) {
                        const auto members = local_members(id);
                        image[id] = local_id({
                            permutations[p][members[0]],
                            permutations[q][members[1]],
                            permutations[r][members[2]],
                        });
                    }
                    images.push_back(image);
                }
            }
        }
        // The input orders covers by size and then by their sorted law IDs.
        // All members of an orbit have the same size. Its first member is
        // the lexicographically least one under the current permutations.
        std::unordered_set<Mask> seen;
        for (Mask cover : covers) {
            if (seen.contains(cover)) {
                continue;
            }
            options[level].push_back(make_choice(cover, triple));
            for (const auto& image : images) {
                Mask transformed = 0;
                for (Mask remaining = cover; remaining; remaining &= remaining - 1) {
                    transformed |= bit(image[std::countr_zero(remaining)]);
                }
                seen.insert(transformed);
            }
        }
        assert(seen == std::unordered_set<Mask>(covers.begin(), covers.end()));
    }
    return options;
}

std::array<Mask, levels> make_block_masks() {
    std::array<Mask, levels> masks{};
    for (int level = 0; level < levels; ++level) {
        for (int block : triples[level]) {
            masks[level] |= bit(block);
        }
    }
    return masks;
}

struct Counts {
    std::uint64_t considered{};
    std::uint64_t budget_rejected{};
    std::uint64_t chronology_rejected{};
    std::uint64_t kept{};
};

using Holdings = std::array<Mask, distinctions>;
using Laws = std::array<Mask, law_capacity>;

bool allows_order(const Holdings& holders, const Laws& laws, int count) {
    Mask heavily_held = 0;
    for (int distinction = 0; distinction < distinctions; ++distinction) {
        if (std::popcount(holders[distinction]) >= 3) {
            heavily_held |= bit(distinction);
        }
    }
    Mask active = bit(count) - 1;
    Mask frontier = 0;
    for (int law = 0; law < count; ++law) {
        if (std::popcount(laws[law] & heavily_held) <= 1) {
            frontier |= bit(law);
        }
    }
    // Reach the monotone fixed point by removing all eligible laws together.
    // A distinction stops blocking removals when its remaining holders fall
    // below three. Only its remaining holders can become eligible that round.
    while (frontier) {
        active &= ~frontier;
        Mask affected = 0;
        for (; frontier; frontier &= frontier - 1) {
            affected |= laws[std::countr_zero(frontier)];
        }
        Mask next = 0;
        for (Mask tests = affected & heavily_held; tests; tests &= tests - 1) {
            const int distinction = std::countr_zero(tests);
            const Mask remaining = holders[distinction] & active;
            if (std::popcount(remaining) < 3) {
                heavily_held &= ~bit(distinction);
                next |= remaining;
            }
        }
        for (; next; next &= next - 1) {
            const int law = std::countr_zero(next);
            if (std::popcount(laws[law] & heavily_held) <= 1) {
                frontier |= bit(law);
            }
        }
    }
    return active == 0;
}

bool can_seed(const std::array<Mask, levels>& block_masks, const Row& covers,
              std::array<Mask, levels>& seeds, int level, Mask all_seeds) {
    if (level == levels) {
        for (int i = 0; i < levels; ++i) {
            if (std::popcount(block_masks[i] & (all_seeds ^ seeds[i])) > 1) {
                return false;
            }
        }
        return true;
    }
    if (std::popcount(covers[level]) != 4) {
        return can_seed(block_masks, covers, seeds, level + 1, all_seeds);
    }
    for (Mask omitted = block_masks[level]; omitted; omitted &= omitted - 1) {
        const Mask pair = block_masks[level] ^ (omitted & (0u - omitted));
        if ((pair & all_seeds) == 0) {
            seeds[level] = pair;
            if (can_seed(block_masks, covers, seeds, level + 1, all_seeds | pair)) {
                return true;
            }
        }
    }
    seeds[level] = 0;
    return false;
}

class Search {
public:
    Search(const std::vector<Mask>& covers, const std::string& path)
        : options(build_options(covers)), block_masks(make_block_masks()),
          output(path, std::ios::binary) {
        output.exceptions(std::ios::failbit | std::ios::badbit);
        Mask used_later = 0;
        for (int level = levels - 1; level >= 0; --level) {
            newly_finished[level] = block_masks[level] & ~used_later;
            used_later |= block_masks[level];
        }
    }

    void run(int prefix) {
        const auto limit = prefix == 0 ? options[0].size()
                                      : static_cast<std::size_t>(prefix);
        assert(limit <= options[0].size());
        visit(0, 0, 2 * distinctions, Holdings{}, limit);
        output.close();
    }

    void report() const {
        std::cout << "{\"levels\":[";
        for (int level = 0; level < levels; ++level) {
            const auto& c = counts[level];
            std::cout << (level ? "," : "") << "{\"options\":" << options[level].size()
                      << ",\"tried\":" << c.considered
                      << ",\"failed_c1_bound\":" << c.budget_rejected
                      << ",\"failed_c2\":" << c.chronology_rejected
                      << ",\"kept\":" << c.kept << "}";
        }
        std::cout << "],\"complete\":" << counts.back().kept
                  << ",\"failed_c3\":" << c3_failures
                  << ",\"survived\":" << counts.back().kept - c3_failures << "}\n";
    }

private:
    void visit(int level, int count, int budget, const Holdings& holders, std::size_t limit) {
        const auto& triple = triples[level];
        const int remaining_covers = levels - level - 1;
        for (std::size_t index = 0; index < limit; ++index) {
            const auto& cover = options[level][index];
            auto& stats = counts[level];
            ++stats.considered;
            const int new_count = count + cover.size;
            const int needed = 2 * (new_count + 4 * remaining_covers) + 2;
            if (budget < needed) {
                ++stats.budget_rejected;
                continue;
            }
            int new_budget = budget;
            for (int block : triple) {
                if ((newly_finished[level] & bit(block)) == 0) {
                    continue;
                }
                for (int distinction = 3 * block; distinction < 3 * block + 3; ++distinction) {
                    const int count_here = std::popcount(holders[distinction])
                                         + std::popcount(cover.holdings[distinction]);
                    new_budget -= std::max(0, 2 - count_here);
                }
            }
            if (new_budget < needed) {
                ++stats.budget_rejected;
                continue;
            }
            Holdings new_holders = holders;
            for (int block : triple) {
                for (int distinction = 3 * block; distinction < 3 * block + 3; ++distinction) {
                    new_holders[distinction] |= cover.holdings[distinction] << count;
                }
            }
            assert(new_count <= law_capacity);
            std::copy_n(cover.laws.begin(), cover.size, laws.begin() + count);
            if (!allows_order(new_holders, laws, new_count)) {
                ++stats.chronology_rejected;
                continue;
            }
            ++stats.kept;
            selected[level] = cover.cover_mask;
            if (remaining_covers == 0) {
                std::array<Mask, levels> seeds{};
                c3_failures += !can_seed(block_masks, selected, seeds, 0, 0);
                for (Mask mask : selected) {
                    for (int byte = 0; byte < 4; ++byte) {
                        output.put(static_cast<char>((mask >> (8 * byte)) & 0xff));
                    }
                }
                continue;
            }
            visit(level + 1, new_count, new_budget, new_holders, options[level + 1].size());
        }
    }

    const std::array<std::vector<Choice>, levels> options;
    const std::array<Mask, levels> block_masks;
    std::array<Mask, levels> newly_finished{};
    std::array<Counts, levels> counts{};
    Row selected{};
    Laws laws{};
    std::uint64_t c3_failures{};
    std::ofstream output;
};

int main(int argc, char* argv[]) {
    if (argc != 3) {
        std::cerr << "usage: enumerate-bin ROOT_PREFIX OUTPUT_ROWS\n"
                     "ROOT_PREFIX=0 runs all first-cover choices\n";
        return 2;
    }
    std::vector<Mask> covers;
    for (Mask cover; std::cin >> cover;) {
        assert((cover >> distinctions) == 0);
        assert(std::popcount(cover) >= 4 && std::popcount(cover) <= 8);
        if (!covers.empty()) {
            const Mask previous = covers.back();
            const Mask difference = previous ^ cover;
            assert(difference != 0);
            assert(std::popcount(previous) < std::popcount(cover)
                || (std::popcount(previous) == std::popcount(cover)
                    && (previous & (difference & (0u - difference))) != 0));
        }
        covers.push_back(cover);
    }
    assert(!covers.empty());
    Search search(covers, argv[2]);
    search.run(std::stoi(argv[1]));
    search.report();
}
