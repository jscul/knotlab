#include <cstddef>
#include <cstdint>

extern "C" void audit_rosters(
    std::size_t count, std::size_t models, const std::uint32_t* rosters,
    const std::uint8_t* lower, const std::uint64_t* word_cover,
    const std::uint64_t* full_cover, std::uint64_t* missing) {
    for (std::size_t i = 0; i < count; ++i) {
        const std::uint8_t* values[9];
        for (int b = 0; b < 9; ++b)
            values[b] = lower + rosters[9*i+b] * models;
        std::uint64_t remains[5];
        for (int k = 0; k < 5; ++k) remains[k] = full_cover[k];
        for (std::size_t j = 0; j < models; ++j) {
            unsigned word = 0;
            for (int b = 0; b < 9; ++b) word |= unsigned(values[b][j]) << b;
            const std::uint64_t* cover = word_cover + 5*word;
            std::uint64_t any = 0;
            for (int k = 0; k < 5; ++k) {
                remains[k] &= ~cover[k];
                any |= remains[k];
            }
            if (!any) break;
        }
        for (int k = 0; k < 5; ++k) missing[5*i+k] = remains[k];
    }
}
