#include <array>
#include <cstddef>
#include <cstdint>
#include <vector>

// All block triples are counted. An allowed state giving 111 can only
// eliminate a candidate. Every survivor is checked on the full relation.
extern "C" std::size_t census_scan(
    unsigned block_count, const uint32_t* distinctions, const uint8_t* strict,
    unsigned witness_count, const uint64_t* block_witnesses,
    uint32_t* survivors, std::size_t capacity, uint64_t* counts
) {
    constexpr unsigned max_words = 25;  // C(22, 3) blocks, in words of 64 bits.
    const unsigned block_words = (block_count + 63) / 64;
    const unsigned witness_words = (witness_count + 63) / 64;
    std::vector<uint64_t> later_disjoint(block_count * block_words);
    std::vector<uint64_t> ones_at_witness(witness_count * block_words);
    std::array<uint64_t, max_words> strict_blocks{};

    for (unsigned i = 0; i < block_count; ++i) {
        const uint64_t i_bit = uint64_t{1} << (i % 64);
        if (strict[i]) {
            strict_blocks[i / 64] |= i_bit;
        }
        for (unsigned j = i + 1; j < block_count; ++j) {
            if (!(distinctions[i] & distinctions[j])) {
                later_disjoint[i * block_words + j / 64] |= uint64_t{1} << (j % 64);
            }
        }
        for (unsigned s = 0; s < witness_count; ++s) {
            if ((block_witnesses[i * witness_words + s / 64] >> (s % 64)) & 1) {
                ones_at_witness[s * block_words + i / 64] |= i_bit;
            }
        }
    }

    counts[0] = counts[1] = 0;
    std::size_t survivor_count = 0;
    for (unsigned i = 0; i < block_count; ++i) {
        const auto* i_disjoint = &later_disjoint[i * block_words];
        const auto* i_witnesses = &block_witnesses[i * witness_words];
        for (unsigned word = i / 64; word < block_words; ++word) {
            for (uint64_t js = i_disjoint[word]; js; js &= js - 1) {
                const unsigned j = 64 * word + __builtin_ctzll(js);
                const auto* j_disjoint = &later_disjoint[j * block_words];
                const auto* j_witnesses = &block_witnesses[j * witness_words];
                std::array<uint64_t, max_words> possible{};
                bool any = false;
                const bool strict_pair = strict[i] && strict[j];
                for (unsigned w = word; w < block_words; ++w) {
                    const auto common = i_disjoint[w] & j_disjoint[w];
                    possible[w] = common;
                    any |= common != 0;
                    counts[0] += __builtin_popcountll(common);
                    if (strict_pair) {
                        counts[1] += __builtin_popcountll(common & strict_blocks[w]);
                    }
                }
                for (unsigned sw = 0; sw < witness_words && any; ++sw) {
                    const auto common = i_witnesses[sw] & j_witnesses[sw];
                    for (uint64_t ss = common; ss && any; ss &= ss - 1) {
                        const unsigned s = 64 * sw + __builtin_ctzll(ss);
                        const auto* ones = &ones_at_witness[s * block_words];
                        any = false;
                        for (unsigned w = word; w < block_words; ++w) {
                            possible[w] &= ~ones[w];
                            any |= possible[w] != 0;
                        }
                    }
                }
                if (!any) {
                    continue;
                }
                for (unsigned w = word; w < block_words; ++w) {
                    for (uint64_t ks = possible[w]; ks; ks &= ks - 1) {
                        const unsigned k = 64 * w + __builtin_ctzll(ks);
                        if (survivor_count < capacity) {
                            survivors[survivor_count] = (i * block_count + j) * block_count + k;
                        }
                        ++survivor_count;
                    }
                }
            }
        }
    }
    return survivor_count;
}
