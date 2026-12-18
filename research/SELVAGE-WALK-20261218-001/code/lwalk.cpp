// SELVAGE-WALK-20261218-001: the selvage walk with a drift that depends on L alone.
// Each write moves L up by one (a birth) with chance (1 + mu[k]) / 2, k = bit_width(L) - 1, else down by one;
// at L <= floor the write is a birth (the stored walk never returns below 4 after its first write).
// mode "scratch": from L = 3 with three seed names, to N names.  Each birth gets the step count
//   1 + floor(c * T), T = sum over births of 1 / (L after the birth).  Prints, per history, one JSON line with the
//   trajectory and block minima every 4096 names (same sampling as the WEAVE-ROOTS driver), L and height at the
//   checkpoints, and the synthetic seed shells.
// mode "from": from a given L0 for a given number of births; prints the least L after a birth, after a sample >= 1024
//   (a return below 128 is scored downstream), and the final L.
// usage: lwalk scratch <mu-table> <floor> <c> <N> <seed> <histories>
//        lwalk from <mu-table> <floor> <L0> <births> <seed> <replicates>
// <mu-table>: 33 comma-separated drifts per write, by k.
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <sstream>
#include <string>
#include <vector>

struct Rng {  // splitmix64 then xoshiro256**
    std::uint64_t s[4];
    explicit Rng(std::uint64_t seed) {
        for (auto &x : s) {
            seed += 0x9e3779b97f4a7c15ULL;
            std::uint64_t z = seed;
            z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
            z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
            x = z ^ (z >> 31);
        }
    }
    static std::uint64_t rotl(std::uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
    std::uint64_t next() {
        const std::uint64_t r = rotl(s[1] * 5, 7) * 9, t = s[1] << 17;
        s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3]; s[2] ^= t; s[3] = rotl(s[3], 45);
        return r;
    }
};

std::vector<double> parse(const char *text) {
    std::vector<double> v;
    std::stringstream in(text);
    std::string item;
    while (std::getline(in, item, ',')) v.push_back(std::stod(item));
    if (v.size() != 33) { std::fprintf(stderr, "need 33 drifts\n"); std::exit(2); }
    return v;
}

struct Walk {
    std::uint64_t thr[33];
    std::uint64_t floor;
    Walk(const std::vector<double> &mu, std::uint64_t floor_) : floor(floor_) {
        for (int k = 0; k < 33; ++k) {
            const double p = std::fmin(1.0, std::fmax(0.0, (1 + mu[k]) / 2));
            thr[k] = p >= 1.0 ? UINT64_MAX : static_cast<std::uint64_t>(std::ldexp(p, 64));
        }
    }
    // one write; returns true for a birth
    bool step(std::uint64_t &L, Rng &rng) const {
        if (L <= floor || rng.next() < thr[std::bit_width(L) - 1]) { ++L; return true; }
        --L;
        return false;
    }
};

int main(int argc, char **argv) {
    if (argc != 8) { std::fprintf(stderr, "bad arguments\n"); return 2; }
    const std::string mode = argv[1];
    const Walk walk(parse(argv[2]), std::strtoull(argv[3], nullptr, 10));
    const std::uint64_t seed = std::strtoull(argv[6], nullptr, 10), reps = std::strtoull(argv[7], nullptr, 10);
    if (mode == "scratch") {
        const double c = std::stod(argv[4]);
        const std::uint64_t N = std::strtoull(argv[5], nullptr, 10);
        const std::uint64_t checks[4] = {250000, 1000000, 4000000, 16000000};
        for (std::uint64_t rep = 0; rep < reps; ++rep) {
            Rng rng(seed * 1000003ULL + rep);
            std::uint64_t L = 3, names = 3;
            double T = 0;
            std::vector<std::uint64_t> at{3}, low{3}, shells{3};
            std::uint64_t cur_low = 3, ci = 0, Lc[4] = {}, hc[4] = {};
            std::uint64_t height = 0;
            while (names < N) {
                if (!walk.step(L, rng)) continue;
                const std::uint64_t v = names++;  // name index of this birth
                T += 1.0 / static_cast<double>(L);
                const auto h = 1 + static_cast<std::uint64_t>(c * T);
                if (h >= shells.size()) shells.resize(h + 1, 0);
                ++shells[h];
                if (h > height) height = h;
                if (v % 4096 == 0) { at.push_back(L); low.push_back(cur_low); cur_low = L; }
                // block minimum: the block holding names [4096 i, 4096 (i+1)); low[i] is pushed when block i+1 starts
                if (L < cur_low) cur_low = L;
                while (ci < 4 && names == checks[ci]) { Lc[ci] = L; hc[ci] = height; ++ci; }
            }
            low.push_back(cur_low);
            low.erase(low.begin());  // align: low[i] = least L over the names of block i
            std::printf("{\"rep\":%llu,\"L\":[%llu,%llu,%llu,%llu],\"h\":[%llu,%llu,%llu,%llu],\"T\":%.6f,\"traj\":[",
                        (unsigned long long)rep, (unsigned long long)Lc[0], (unsigned long long)Lc[1],
                        (unsigned long long)Lc[2], (unsigned long long)Lc[3], (unsigned long long)hc[0],
                        (unsigned long long)hc[1], (unsigned long long)hc[2], (unsigned long long)hc[3], T);
            for (std::size_t i = 0; i < at.size(); ++i) std::printf("%s%llu", i ? "," : "", (unsigned long long)at[i]);
            std::printf("],\"low\":[");
            for (std::size_t i = 0; i < low.size(); ++i) std::printf("%s%llu", i ? "," : "", (unsigned long long)low[i]);
            std::printf("],\"shells\":[");
            for (std::size_t i = 0; i < shells.size(); ++i) std::printf("%s%llu", i ? "," : "", (unsigned long long)shells[i]);
            std::printf("]}\n");
        }
    } else if (mode == "from") {
        const std::uint64_t L0 = std::strtoull(argv[4], nullptr, 10), births = std::strtoull(argv[5], nullptr, 10);
        for (std::uint64_t rep = 0; rep < reps; ++rep) {
            Rng rng(seed * 1000003ULL + rep);
            std::uint64_t L = L0, done = 0, least_after_long = UINT64_MAX;
            bool armed = L0 >= 1024;
            while (done < births) {
                if (!walk.step(L, rng)) continue;
                ++done;
                if (armed && L < least_after_long) least_after_long = L;
                if (!armed && done % 4096 == 0 && L >= 1024) armed = true;
            }
            std::printf("%llu %llu\n", (unsigned long long)least_after_long, (unsigned long long)L);
        }
    }
    return 0;
}
