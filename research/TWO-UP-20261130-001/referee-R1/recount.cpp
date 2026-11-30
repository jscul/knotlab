#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using Assignment = std::uint32_t;
using Witnesses = std::uint64_t;
constexpr int witness_blocks = 4;

struct Reading {
    Assignment carrier;
    std::array<std::vector<Assignment>, 2> values;
    std::array<Witnesses, witness_blocks> agree{};
};

struct Counts {
    std::uint64_t carriers = 0;
    std::uint64_t nonconstant = 0;
    std::uint64_t disjoint_pairs = 0;
    std::uint64_t free_pairs = 0;
    std::uint64_t disjoint_triples = 0;
    std::uint64_t pair_free_triples = 0;
    std::uint64_t triples_checked_by_extension = 0;
    std::uint64_t words_checked_by_extension = 0;
    std::uint64_t bonds = 0;
};

// Maintain the possible values of the current even-numbered distinction.
// A fixed odd distinction only forbids both even ones equalling it.
bool extends(int length, Assignment fixed, Assignment ones) {
    unsigned possible = fixed & 1u ? 1u << (ones & 1u) : 3u;
    for (int knot = 0; knot < length; ++knot) {
        const Assignment middle = 1u << (2 * knot + 1);
        const Assignment right = middle << 1;
        const unsigned opposite = ones & middle ? 1u : 2u;
        possible = !(fixed & middle) || (possible & opposite) ? 3u : opposite;
        if (fixed & right) {
            possible &= ones & right ? 2u : 1u;
            if (!possible) return false;
        }
    }
    return true;
}

Reading make_reading(Assignment carrier) {
    Reading reading{carrier, {}, {}};
    Assignment ones = carrier;
    do {
        reading.values[ones == 0 || ones == carrier].push_back(ones);
        if (!ones) break;
        ones = (ones - 1) & carrier;
    } while (true);
    return reading;
}

bool possible_reading(int length, const Reading& reading, int value,
                      Assignment fixed = 0, Assignment ones = 0) {
    for (const Assignment candidate : reading.values[value]) {
        const Assignment conflict = (candidate ^ ones) & fixed & reading.carrier;
        if (!conflict && extends(length, fixed | reading.carrier, ones | candidate)) {
            return true;
        }
    }
    return false;
}

bool determined_at_a_knot(int length, const Reading& reading) {
    for (int knot = 0; knot < length; ++knot) {
        // It suffices to test one value triple from each complementary pair.
        bool both_values = false;
        for (const unsigned values : {2u, 4u, 6u}) {
            const auto fixed = 7u << (2 * knot);
            const auto ones = values << (2 * knot);
            if (possible_reading(length, reading, 0, fixed, ones) &&
                possible_reading(length, reading, 1, fixed, ones)) {
                both_values = true;
                break;
            }
        }
        if (!both_values) return true;
    }
    return false;
}

Assignment state_at_rank(int length, std::uint64_t rank) {
    Assignment state = 0;
    unsigned left = 0;
    for (int knot = 0; knot < length; ++knot) {
        // The three lawful extensions for a chosen left value.
        const unsigned choice = rank % 3;
        const unsigned middle = left ^ (choice != 1);
        const unsigned right = left ^ (choice != 0);
        state |= (middle | (right << 1)) << (2 * knot + 1);
        left = right;
        rank /= 3;
    }
    return state;
}

std::vector<Assignment> make_witnesses(int length, std::uint64_t ranks) {
    // These states certify presence only. The extension test decides every
    // word not witnessed here, so the choice cannot cause a false exclusion.
    std::vector<Assignment> states;
    std::vector<bool> used(ranks);
    std::mt19937_64 rng(412977);
    const auto distinct = std::min<std::uint64_t>(ranks, 64 * witness_blocks);
    while (states.size() < distinct) {
        const auto rank = rng() % ranks;
        if (used[rank]) continue;
        used[rank] = true;
        states.push_back(state_at_rank(length, rank));
    }
    while (states.size() < 64 * witness_blocks) {
        states.push_back(states[states.size() % distinct]);
    }
    return states;
}

void add_reading(int length, Assignment carrier, const std::vector<Assignment>& states,
                 Counts& counts, std::vector<Reading>& readings) {
    ++counts.carriers;
    Reading reading = make_reading(carrier);
    if (!possible_reading(length, reading, 0) || !possible_reading(length, reading, 1)) {
        return;
    }
    ++counts.nonconstant;
    if (determined_at_a_knot(length, reading)) return;

    for (std::size_t index = 0; index < states.size(); ++index) {
        const auto ones = states[index] & carrier;
        if (!ones || ones == carrier) {
            reading.agree[index / 64] |= Witnesses{1} << (index % 64);
        }
    }
    readings.push_back(std::move(reading));
}

bool pair_possible(int length, const Reading& first, const Reading& second, int word) {
    const auto fixed = first.carrier | second.carrier;
    // Complementing the whole chain preserves every agreement value.
    const auto fixed_zero = first.carrier & (0u - first.carrier);
    for (const auto a : first.values[word >> 1]) {
        if (a & fixed_zero) continue;
        for (const auto b : second.values[word & 1]) {
            if (extends(length, fixed, a | b)) return true;
        }
    }
    return false;
}

bool triple_possible(int length, const Reading& first, const Reading& second,
                     const Reading& third, int word) {
    const auto fixed = first.carrier | second.carrier | third.carrier;
    const auto fixed_zero = first.carrier & (0u - first.carrier);
    for (const auto a : first.values[word >> 2]) {
        if (a & fixed_zero) continue;
        for (const auto b : second.values[(word >> 1) & 1]) {
            for (const auto c : third.values[word & 1]) {
                if (extends(length, fixed, a | b | c)) return true;
            }
        }
    }
    return false;
}

using PairWitnesses = std::array<std::array<Witnesses, 4>, witness_blocks>;

PairWitnesses pair_witnesses(const Reading& first, const Reading& second) {
    PairWitnesses witnesses{};
    for (int block = 0; block < witness_blocks; ++block) {
        const auto a = first.agree[block];
        const auto b = second.agree[block];
        witnesses[block] = {~a & ~b, ~a & b, a & ~b, a & b};
    }
    return witnesses;
}

bool pair_is_free(int length, const Reading& first, const Reading& second) {
    const auto witnesses = pair_witnesses(first, second);
    for (int word = 0; word < 4; ++word) {
        const bool present = std::any_of(witnesses.begin(), witnesses.end(),
                                        [word](const auto& block) { return block[word]; });
        if (!present && !pair_possible(length, first, second, word)) return false;
    }
    return true;
}

unsigned unwitnessed_words(const PairWitnesses& pair, const Reading& third) {
    unsigned witnessed = 0;
    for (int block = 0; block < witness_blocks; ++block) {
        const auto c = third.agree[block];
        for (int word = 0; word < 4; ++word) {
            const auto base = pair[block][word];
            witnessed |= static_cast<unsigned>((base & ~c) != 0) << (word * 2);
            witnessed |= static_cast<unsigned>((base & c) != 0) << (word * 2 + 1);
        }
        if (witnessed == 255) break;
    }
    return 255 ^ witnessed;
}

void print_count(const std::string& key, std::uint64_t value) {
    std::cout << "N " << key << ' ' << value << '\n';
}

void census(int length, int anchor_limit) {
    Counts counts;
    const int distinctions = 2 * length + 1;
    std::uint64_t ranks = 1;
    for (int j = 0; j < length; ++j) ranks *= 3;
    const auto states = make_witnesses(length, ranks);
    std::vector<Reading> readings;
    for (int a = 0; a < distinctions; ++a) {
        for (int b = a + 1; b < distinctions; ++b) {
            add_reading(length, (1u << a) | (1u << b), states, counts, readings);
        }
    }
    for (int a = 0; a < distinctions; ++a) {
        for (int b = a + 1; b < distinctions; ++b) {
            for (int c = b + 1; c < distinctions; ++c) {
                add_reading(length, (1u << a) | (1u << b) | (1u << c), states, counts, readings);
            }
        }
    }

    const int size = readings.size();
    const int anchors = anchor_limit ? std::min(size, anchor_limit) : size;
    enum PairStatus : unsigned char { overlap, disjoint, free };
    std::vector<std::vector<PairStatus>> status(size, std::vector<PairStatus>(size, overlap));
    std::vector<std::vector<int>> disjoint_partners(size);
    for (int i = 0; i < size; ++i) {
        for (int j = i + 1; j < size; ++j) {
            const auto& a = readings[i];
            const auto& b = readings[j];
            if (a.carrier & b.carrier) continue;
            const bool pair_free = pair_is_free(length, a, b);
            status[i][j] = pair_free ? free : disjoint;
            disjoint_partners[i].push_back(j);
            ++counts.disjoint_pairs;
            counts.free_pairs += pair_free;
        }
    }

    for (int i = 0; i < anchors; ++i) {
        const auto& a = readings[i];
        const auto& others = disjoint_partners[i];
        for (std::size_t j_index = 0; j_index < others.size(); ++j_index) {
            const int j = others[j_index];
            const auto& b = readings[j];
            const auto witnessed_pair = pair_witnesses(a, b);
            for (std::size_t k_index = j_index + 1; k_index < others.size(); ++k_index) {
                const int k = others[k_index];
                if (status[j][k] == overlap) continue;
                ++counts.disjoint_triples;
                if (status[i][j] != free || status[i][k] != free || status[j][k] != free) continue;
                ++counts.pair_free_triples;
                const auto& c = readings[k];
                const unsigned needs_check = unwitnessed_words(witnessed_pair, c);
                if (!needs_check) continue;
                ++counts.triples_checked_by_extension;
                unsigned missing = 0;
                for (int word = 0; word < 8; ++word) {
                    if (!(needs_check & (1u << word))) continue;
                    ++counts.words_checked_by_extension;
                    if (!triple_possible(length, a, b, c, word)) missing |= 1u << word;
                }
                if (missing) {
                    ++counts.bonds;
                    std::cout << "B " << i << ' ' << j << ' ' << k << ' ' << missing << '\n';
                }
            }
        }
    }

    for (const auto& reading : readings) std::cout << "C " << reading.carrier << '\n';
    print_count("allowed_states", 2 * ranks);
    print_count("all_carriers", counts.carriers);
    print_count("nonconstant_readings", counts.nonconstant);
    print_count("eligible_readings", size);
    print_count("triple_anchors_checked", anchors);
    print_count("disjoint_eligible_pairs", counts.disjoint_pairs);
    print_count("free_disjoint_eligible_pairs", counts.free_pairs);
    print_count("disjoint_eligible_triples", counts.disjoint_triples);
    print_count("pair_free_disjoint_eligible_triples", counts.pair_free_triples);
    print_count("triple_word_opportunities", 8 * counts.pair_free_triples);
    print_count("triples_checked_by_extension", counts.triples_checked_by_extension);
    print_count("words_checked_by_extension", counts.words_checked_by_extension);
    print_count("bonds", counts.bonds);
}

int main(int argc, char** argv) {
    if (argc != 3) throw std::invalid_argument("usage: recount_engine LENGTH ANCHOR_LIMIT");
    const int length = std::stoi(argv[1]);
    const int limit = std::stoi(argv[2]);
    if (length < 1 || length > 12 || limit < 0) throw std::invalid_argument("invalid scope");
    census(length, limit);
}
