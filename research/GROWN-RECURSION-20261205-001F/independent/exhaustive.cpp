// Literal finite check of the fresh-distinction faithfulness criterion.
#include <array>
#include <bit>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using States = std::bitset<128>;
using Names = std::array<unsigned, 3>;
using Mask = std::uint32_t;
constexpr unsigned AllWords = 255;
constexpr unsigned MixedWords = 126;
constexpr unsigned BlockedWords = (1U << 1U) | (1U << 6U);

struct Triple {
    Names names;
    std::array<States, 8> words;
};

struct Pair {
    unsigned x, z, new_law;
    Mask donors;
    std::vector<std::array<Mask, 2>> other_pair_laws;
};

std::vector<Triple> triple_tables(unsigned width) {
    std::vector<Triple> result;
    for (unsigned a = 0; a < width; ++a) {
        for (unsigned b = a + 1; b < width; ++b) {
            for (unsigned c = b + 1; c < width; ++c) {
                Triple triple{{a, b, c}, {}};
                for (unsigned v = 0; v < (1U << width); ++v) {
                    unsigned word = 4U * ((v >> a) & 1U) + 2U * ((v >> b) & 1U) + ((v >> c) & 1U);
                    triple.words[word].set(v);
                }
                result.push_back(triple);
            }
        }
    }
    return result;
}

unsigned index_of(const std::vector<Triple>& tables, unsigned a, unsigned b, unsigned c) {
    Names k{a, b, c};
    if (k[0] > k[1]) std::swap(k[0], k[1]);
    if (k[1] > k[2]) std::swap(k[1], k[2]);
    if (k[0] > k[1]) std::swap(k[0], k[1]);
    for (unsigned i = 0; i < tables.size(); ++i) {
        if (tables[i].names == k) return i;
    }
    throw std::logic_error("The proposed law did not have three distinct declared names");
}

std::vector<Pair> pair_index(unsigned width, const std::vector<Triple>& old, const std::vector<Triple>& grown) {
    std::vector<Pair> result;
    for (unsigned x = 0; x < width; ++x) {
        for (unsigned z = x + 1; z < width; ++z) {
            Pair pair{x, z, index_of(grown, x, z, width), 0, std::vector<std::array<Mask, 2>>(grown.size())};
            for (unsigned other = 0; other < width; ++other) {
                if (other != x && other != z) pair.donors |= Mask{1} << index_of(old, x, z, other);
            }
            for (unsigned u = 0; u < width; ++u) {
                for (unsigned v = u + 1; v < width; ++v) {
                    if (u == x || u == z || v == x || v == z) continue;
                    pair.other_pair_laws[index_of(grown, u, v, width)] = {
                        Mask{1} << index_of(old, u, v, x), Mask{1} << index_of(old, u, v, z)};
                }
            }
            result.push_back(pair);
        }
    }
    return result;
}

unsigned projection(const States& states, const Triple& triple) {
    unsigned table = 0;
    for (unsigned word = 0; word < triple.words.size(); ++word) {
        if ((triple.words[word] & states).any()) table |= 1U << word;
    }
    return table;
}

struct Counts {
    std::uint64_t faithful_parents = 0;
    std::uint64_t faithful_held = 0, faithful_unheld = 0, unfaithful_held = 0;
    std::uint64_t held_pass = 0, held_refused = 0, unheld_pass = 0, unheld_refused = 0;
    std::uint64_t blocked_test_pair_tables = 0;
    std::uint64_t grown_tables = 0;
};

Counts check(unsigned width, Mask limit) {
    const auto old = triple_tables(width);
    const auto grown = triple_tables(width + 1U);
    const auto pairs = pair_index(width, old, grown);
    std::vector<Mask> grown_to_old(grown.size(), 0);
    std::vector<std::uint64_t> old_allowed;
    for (unsigned i = 0; i < old.size(); ++i) {
        const auto [a, b, c] = old[i].names;
        grown_to_old[index_of(grown, a, b, c)] = Mask{1} << i;
        old_allowed.push_back(~(old[i].words[0] | old[i].words[7]).to_ullong());
    }

    // The states of a subset are the states of that subset with one law
    // deleted, intersected with all states allowed by the deleted law.
    std::vector<std::uint64_t> models(limit);
    Counts totals;
    for (Mask written = 0; written < limit; ++written) {
        models[written] = written == 0 ? (width == 6 ? ~std::uint64_t{0} : (std::uint64_t{1} << (1U << width)) - 1U)
                                       : models[written & (written - 1U)] & old_allowed[std::countr_zero(written)];
        const States parent(models[written]);
        bool faithful = true;
        for (unsigned i = 0; i < old.size(); ++i) {
            const unsigned expected = ((written >> i) & 1U) ? MixedWords : AllWords;
            if (projection(parent, old[i]) != expected) faithful = false;
        }
        totals.faithful_parents += faithful;
        const States both = parent | (parent << (1U << width));

        for (const Pair& pair : pairs) {
            const bool held = (written & pair.donors) != 0;
            if (faithful && held) ++totals.faithful_held;
            if (faithful && !held) ++totals.faithful_unheld;
            if (!faithful && held) ++totals.unfaithful_held;
            if (!faithful && !held) continue;

            const Triple& new_law = grown[pair.new_law];
            const States child = both & ~(new_law.words[0] | new_law.words[7]);
            bool child_faithful = true;
            bool shared_pair = false;
            for (unsigned i = 0; i < grown.size(); ++i) {
                const unsigned required = (i == pair.new_law || (written & grown_to_old[i]))
                                              ? MixedWords : AllWords;
                const unsigned direct = projection(child, grown[i]);
                ++totals.grown_tables;
                if (direct != required) child_faithful = false;

                // Predict a mask from written-law incidence independently of
                // the literal 128-assignment table above.
                if (faithful) {
                    const auto [u_x, u_z] = pair.other_pair_laws[i];
                    const bool blocked = (written & u_x) && (written & u_z);
                    const unsigned predicted = blocked ? required & ~BlockedWords : required;
                    if (direct != predicted) {
                        throw std::runtime_error("Wrong exact grown table, old roster mask " + std::to_string(written) +
                                                 ", payer " + std::to_string(pair.x) + "," + std::to_string(pair.z) +
                                                 ", grown triple index " + std::to_string(i));
                    }
                    shared_pair |= blocked;
                    totals.blocked_test_pair_tables += blocked;
                }
            }
            if (child_faithful != (faithful && !shared_pair)) {
                throw std::runtime_error("Faithfulness criterion mismatch, old roster mask " + std::to_string(written));
            }
            if (faithful && held && child_faithful) ++totals.held_pass;
            if (faithful && held && !child_faithful) ++totals.held_refused;
            if (faithful && !held && child_faithful) ++totals.unheld_pass;
            if (faithful && !held && !child_faithful) ++totals.unheld_refused;
        }
    }
    return totals;
}

int main(int argc, char** argv) {
    try {
        if (argc != 2 && argc != 3) throw std::invalid_argument("usage: exhaustive OLD_WIDTH [ROSTER_LIMIT]");
        const unsigned width = std::stoul(argv[1]);
        if (width != 5 && width != 6) throw std::invalid_argument("only five and six old names are registered");
        const Mask total = Mask{1} << triple_tables(width).size();
        const auto requested = argc == 3 ? std::stoul(argv[2]) : total;
        if (requested == 0 || requested > total) throw std::invalid_argument("invalid roster prefix length");
        const Mask limit = requested;
        const auto began = std::chrono::steady_clock::now();
        const Counts counts = check(width, limit);
        const std::chrono::duration<double> elapsed = std::chrono::steady_clock::now() - began;
        std::cout << "{\n"
                  << "  \"declared_old_names\": " << width << ",\n"
                  << "  \"possible_old_rosters\": " << total << ",\n"
                  << "  \"checked_old_rosters\": " << limit << ",\n"
                  << "  \"faithful_old_rosters\": " << counts.faithful_parents << ",\n"
                  << "  \"faithful_held_pair_extensions\": " << counts.faithful_held << ",\n"
                  << "  \"faithful_held_pass\": " << counts.held_pass << ",\n"
                  << "  \"faithful_held_refused\": " << counts.held_refused << ",\n"
                  << "  \"faithful_unheld_pair_extensions\": " << counts.faithful_unheld << ",\n"
                  << "  \"faithful_unheld_pass\": " << counts.unheld_pass << ",\n"
                  << "  \"faithful_unheld_refused\": " << counts.unheld_refused << ",\n"
                  << "  \"unfaithful_held_pair_extensions_all_refused\": " << counts.unfaithful_held << ",\n"
                  << "  \"forbidden_grown_test_pair_tables\": " << counts.blocked_test_pair_tables << ",\n"
                  << "  \"grown_triple_tables_checked\": " << counts.grown_tables << ",\n"
                  << "  \"mismatches\": 0,\n"
                  << "  \"seconds\": " << elapsed.count() << "\n"
                  << "}\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
