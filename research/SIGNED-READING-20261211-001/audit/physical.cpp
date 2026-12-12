// Direct contractions for every labeled table. No gauge or color identifications.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <utility>
#include <vector>

using Mask = std::uint16_t;
using Key = std::pair<Mask, Mask>;
using Histogram = std::map<Key, int>;
constexpr int all_words = (1 << 16) - 1;

int weight(int bits) { return __builtin_popcount(static_cast<unsigned>(bits)); }

struct TableSet {
    Mask support;
    std::vector<Mask> signs{0};
    std::vector<unsigned char> passes;

    explicit TableSet(int allowed) : support(allowed) {
        for (int bit = 1; bit <= (1 << 15); bit *= 2) {
            if (!(allowed & bit)) continue;
            auto count = signs.size();
            for (size_t i = 0; i < count; ++i) signs.push_back(signs[i] | bit);
        }
        passes.assign(signs.size(), 3);  // singleton bit 1, pair bit 2
    }
};

bool has_all_projections(int support) {
    for (int w = 0; w < 16; ++w)
        for (int c = 0; c < 4; ++c)
            if (!(support & ((1 << w) | (1 << (w ^ (1 << c)))))) return false;
    return true;
}

using Matching = std::array<std::pair<int, int>, 4>;
const Matching simple = {{{0,1},{2,3},{4,5},{6,7}}};
const Matching cross = {{{0,2},{1,3},{4,5},{6,7}}};
const Matching together = {{{0,6},{7,4},{5,1},{2,3}}};
const Matching separate = {{{0,4},{5,1},{2,6},{7,3}}};

Histogram difference(int insert, int j) {
    Histogram result;
    for (bool same : {true, false}) {
        std::array<std::pair<int,int>, 16> ends;
        for (int color = 0; color < 4; ++color) {
            const auto &m = (insert & (1 << color)) ? (same ? together : separate)
                          : (color == j ? cross : simple);
            std::copy(m.begin(), m.end(), ends.begin() + 4*color);
        }
        for (int assignment = 0; assignment <= all_words; ++assignment) {
            std::array<int,8> word{};
            for (int occupied = assignment; occupied; occupied &= occupied-1) {
                int link = __builtin_ctz(static_cast<unsigned>(occupied));
                auto [u,v] = ends[link];
                int place = 1 << (link / 4);
                word[u] |= place;
                word[v] |= place;
            }
            Mask used = 0, odd = 0;
            for (auto w : word) {
                used |= 1 << w;
                odd ^= 1 << w;
            }
            result[{used,odd}] += same ? 1 : -1;
        }
    }
    for (auto it = result.begin(); it != result.end();) {
        if (it->second == 0) it = result.erase(it);
        else ++it;
    }
    return result;
}

void update(TableSet &s, int kind, const Histogram &histogram) {
    if (std::none_of(s.passes.begin(), s.passes.end(),
                     [kind](unsigned char flags) { return flags & kind; })) return;
    // Defined for every submask that can be accessed below.
    static std::array<int, 1 << 16> index;
    for (size_t i = 0; i < s.signs.size(); ++i) index[s.signs[i]] = i;
    std::vector<int> values(s.signs.size());
    for (const auto &[key, count] : histogram) {
        auto [used,odd] = key;
        if ((used & s.support) == used) values[index[odd]] += count;
    }
    // Sum the signed products for every negative-word choice at once.
    for (size_t half = 1; half < values.size(); half *= 2)
        for (size_t base = 0; base < values.size(); base += 2*half)
            for (size_t k = base; k < base + half; ++k) {
                int a = values[k], b = values[k+half];
                values[k] = a+b;
                values[k+half] = a-b;
            }
    for (size_t i = 0; i < values.size(); ++i)
        if (values[i]) s.passes[i] &= ~kind;
}

std::array<std::set<Key>,4> predicted() {
    std::array<std::set<Key>,4> families;
    for (int family = 0; family < 4; ++family)
        for (int pair = 0; pair < 16; ++pair) {
            if (weight(pair) != 2 || (family != 1 && pair != 3)) continue;
            for (int flips = 0; flips < 16; ++flips)
                for (int affine = 0; affine < 32; ++affine) {
                    Mask support = 0, negative = 0;
                    for (int w = 0; w < 16; ++w) {
                        int x = w ^ flips, k = weight(x);
                        bool allowed = family == 3 ? (k%2 || k==0 || k==4) : k%2==0;
                        if (!allowed) continue;
                        support |= 1 << w;
                        bool base = (family == 1 && (x & pair) == pair)
                                 || (family == 2 && k == 2) || (family == 3 && x == 15);
                        if (base ^ (weight(affine & (w|16)) % 2)) negative |= 1 << w;
                    }
                    families[family].insert({support,negative});
                }
        }
    return families;
}

int main(int argc, char **argv) {
    bool pilot = argc == 2 && std::string(argv[1]) == "--pilot";
    assert(argc == 1 || pilot);
    std::vector<TableSet> tables;
    for (int s = 1; s < all_words; ++s) {
        if (pilot && s != 0x9669) continue;  // even support
        if (has_all_projections(s)) tables.emplace_back(s);
    }
    for (int kind : {1,2})
        for (int insert = 1; insert < 16; ++insert) {
            if (weight(insert) != kind || (pilot && insert != (1 << kind)-1)) continue;
            for (int j = 0; j < 4; ++j) {
                if ((insert & (1 << j)) || (pilot && j != 3)) continue;
                auto delta = difference(insert, j);
                for (auto &s : tables) update(s, kind, delta);
            }
        }
    int total = 0, single = 0, pair = 0;
    std::set<Key> passing;
    for (const auto &s : tables)
        for (size_t i = 0; i < s.signs.size(); ++i) {
            ++total;
            auto b = s.passes[i];
            single += bool(b & 1);
            pair += bool(b & 2);
            if (b == 3) passing.insert({s.support, s.signs[i]});
        }
    std::cout << "supports " << tables.size() << ", tables " << total
              << ", single " << single << ", pair " << pair
              << ", both " << passing.size() << '\n';
    if (pilot) return 0;
    auto classes = predicted();
    std::set<Key> expected;
    std::cout << "distinct tables per class";
    for (const auto &group : classes) {
        std::cout << ' ' << group.size();
        for (auto key : group) assert(expected.insert(key).second);
    }
    std::cout << '\n';
    assert(passing == expected);
}
