// The raw-state and zero-prescription decision diagrams have separate tables.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace {
using Word = std::uint64_t;
using Mask = __uint128_t;
using Triple = std::array<Mask, 3>;

Mask bit(int i) { return Mask{1} << i; }
Mask lowest(Mask m) { return m & -m; }
int position(Mask m) {
    const Word low = static_cast<Word>(m);
    return low ? std::countr_zero(low) : 64 + std::countr_zero(static_cast<Word>(m >> 64));
}
int size(Mask m) {
    return std::popcount(static_cast<Word>(m)) + std::popcount(static_cast<Word>(m >> 64));
}

struct MaskHash {
    std::size_t operator()(Mask m) const {
        Word x = static_cast<Word>(m) ^ std::rotl(static_cast<Word>(m >> 64), 19);
        x ^= x >> 30;
        x *= 0xbf58476d1ce4e5b9ULL;
        x ^= x >> 27;
        x *= 0x94d049bb133111ebULL;
        return x ^ (x >> 31);
    }
};
struct TripleHash {
    std::size_t operator()(const Triple& t) const {
        const MaskHash h;
        return h(t[0]) ^ std::rotl(h(t[1]), 21) ^ std::rotl(h(t[2]), 42);
    }
};
struct Decision {
    int place;
    int lo;
    int hi;
    bool operator==(const Decision&) const = default;
};
struct DecisionHash {
    std::size_t operator()(const Decision& d) const {
        return MaskHash{}((Mask(d.hi) << 64) | (Word(d.lo) << 8) | Word(d.place));
    }
};
struct Diagram {
    std::vector<Decision> nodes{{128, 0, 0}, {128, 1, 1}};
    std::unordered_map<Decision, int, DecisionHash> labels;

    int add(int place, int lo, int hi) {
        if (lo == hi) return lo;
        const Decision label{place, lo, hi};
        auto [it, inserted] = labels.emplace(label, nodes.size());
        if (inserted) nodes.push_back(label);
        return it->second;
    }
};

std::vector<int> decision_order(const std::vector<Mask>& adjacent) {
    const int n = adjacent.size();
    auto order = std::vector<int>(n);
    for (int i = 0; i < n; ++i) order[i] = n - i - 1;

    auto price = [&](const std::vector<int>& sequence) {
        Mask pending = n == 128 ? ~Mask{0} : bit(n) - 1;
        std::uint64_t cost = 0;
        for (int v : sequence) {
            pending ^= bit(v);
            int count = 0;
            for (Mask placed = pending ^ (n == 128 ? ~Mask{0} : bit(n) - 1); placed;
                 placed ^= lowest(placed))
                count += bool(adjacent[position(placed)] & pending);
            cost += Word{1} << std::min(count, 52);
        }
        return cost;
    };
    auto best = price(order);
    auto candidate = order;
    // Reordering affects runtime only. The repeated local moves reduce the
    // number of previously assigned places a subsequent law can still read.
    for (int pass = 0; pass < 3; ++pass)
        for (int i = 1; i < n; ++i) {
            int at = (pass % 2) ? n - i : i;
            for (int step = 1; step <= 8 && at >= 1; ++step) {
                std::swap(candidate[at - 1], candidate[at]);
                auto cost = price(candidate);
                if (cost < best) {
                    best = cost;
                    order = candidate;
                }
                --at;
            }
            candidate = order;
        }
    return order;
}

struct RawStates {
    int n;
    Diagram states;
    std::vector<int> order;
    std::vector<std::vector<Mask>> closing;
    std::vector<Mask> live;
    std::vector<std::unordered_map<Mask, int, MaskHash>> memo;

    RawStates(const std::vector<Mask>& laws, const std::vector<Mask>& adjacent)
        : n(adjacent.size()), order(decision_order(adjacent)), closing(n), live(n + 1), memo(n) {
        std::vector<int> place(n);
        for (int i = 0; i < n; ++i) place[order[i]] = i;
        std::vector<int> last(n, -1);
        for (Mask law : laws) {
            int end = -1;
            for (Mask m = law; m; m ^= lowest(m))
                end = std::max(end, place[position(m)]);
            for (Mask m = law; m; m ^= lowest(m))
                last[place[position(m)]] = std::max(last[place[position(m)]], end);
            closing[end].push_back(law);
        }
        for (int t = 0; t < n; ++t)
            for (int i = 0; i < t; ++i)
                if (last[i] >= t) live[t] |= bit(order[i]);
    }

    int build(int place, Mask ones) {
        if (place == n) return 1;
        ones &= live[place];
        if (auto it = memo[place].find(ones); it != memo[place].end()) return it->second;
        const int lo = extend(place, ones);
        const int hi = extend(place, ones | bit(order[place]));
        const int node = states.add(place, lo, hi);
        memo[place].emplace(ones, node);
        return node;
    }

    int extend(int place, Mask ones) {
        for (Mask law : closing[place]) {
            const Mask values = law & ones;
            if (!values || values == law) return 0;
        }
        return build(place + 1, ones);
    }
};

struct Prescriptions {
    const RawStates& raw;
    const std::vector<std::vector<Mask>>& incident;
    Diagram fails;
    std::vector<std::array<int, 7>> projection;
    std::unordered_map<Word, int> intersections;
    std::vector<Mask> minimal;

    Prescriptions(const RawStates& raw, const std::vector<std::vector<Mask>>& incident)
        : raw(raw), incident(incident), projection(raw.states.nodes.size()) {}

    int both(int a, int b) {
        if (a == b || b == 1) return a;
        if (a == 1) return b;
        if (!a || !b) return 0;
        if (a > b) std::swap(a, b);
        const Word key = (Word(a) << 32) | Word(b);
        if (auto it = intersections.find(key); it != intersections.end()) return it->second;
        const Decision left = fails.nodes[a], right = fails.nodes[b];
        const int place = std::min(left.place, right.place);
        const int lo = both(left.place == place ? left.lo : a, right.place == place ? right.lo : b);
        const int hi = both(left.place == place ? left.hi : a, right.place == place ? right.hi : b);
        const int node = fails.add(place, lo, hi);
        intersections.emplace(key, node);
        return node;
    }

    int project(int raw_node, int budget) {
        if (raw_node == 0) return 1;
        if (raw_node == 1 || !budget) return 0;
        int& result = projection[raw_node][budget];
        if (result) return result - 1;
        const Decision decision = raw.states.nodes[raw_node];
        const int no_prescription = both(project(decision.lo, budget),
                                         project(decision.hi, budget));
        const int prescribed = project(decision.lo, budget - 1);
        const int node = fails.add(decision.place, no_prescription, prescribed);
        result = node + 1;
        return node;
    }

    int move(int node, int place, bool hi) const {
        while (fails.nodes[node].place < place) node = fails.nodes[node].lo;
        if (fails.nodes[node].place > place) return node;
        return hi ? fails.nodes[node].hi : fails.nodes[node].lo;
    }

    void find_minimal(int main, Mask prescribed, std::array<int, 6> omissions, int count) {
        if (!main || std::find(omissions.begin(), omissions.begin() + count, 1) != omissions.begin() + count)
            return;
        if (main == 1) {
            for (int j = 0; j < count; ++j)
                if (move(omissions[j], 128, false) == 1) return;
            minimal.push_back(prescribed);
            return;
        }
        const Decision decision = fails.nodes[main];
        std::array<int, 6> low_omissions{}, high_omissions{};
        for (int j = 0; j < count; ++j) {
            low_omissions[j] = move(omissions[j], decision.place, false);
            high_omissions[j] = move(omissions[j], decision.place, true);
        }
        find_minimal(decision.lo, prescribed, low_omissions, count);
        if (!decision.hi || count == 6) return;
        const int place = raw.order[decision.place];
        const Mask extended = prescribed | bit(place);
        for (Mask law : incident[place]) if (size(law & extended) > 3) return;
        high_omissions[count] = decision.lo;
        find_minimal(decision.hi, extended, high_omissions, count + 1);
    }
};

struct Rosters {
    struct CacheEntry {
        Mask mask = 0;
        bool marked = false;
        bool fails = false;
    };
    int n;
    const std::vector<Mask>& incompatible;
    const std::vector<Mask>& cores;
    bool empty_core = false;
    Mask singletons = 0;
    std::array<Mask, 128> pair_tails{};
    std::array<std::array<Mask, 128>, 128> third{};
    std::array<std::array<Mask, 128>, 128> long_third{};
    std::unordered_map<int, std::vector<Mask>> long_tails;
    std::unordered_map<Mask, Mask, MaskHash> add_one;
    std::array<std::unordered_map<Mask, std::vector<Mask>, MaskHash>, 2> add_multiple;
    std::vector<CacheEntry> failure_cache;
    std::unordered_set<Triple, TripleHash> visited;
    std::vector<Triple> complete;

    Rosters(const std::vector<Mask>& incompatible, const std::vector<Mask>& cores)
        : n(incompatible.size()), incompatible(incompatible), cores(cores),
          failure_cache(1 << 18) {
        for (Mask core : cores) {
            const int k = size(core);
            if (k == 0) empty_core = true;
            if (k == 1) singletons |= core;
            if (k >= 2) {
                const Mask a = lowest(core);
                const Mask b = lowest(core ^ a);
                const int i = position(a), j = position(b);
                if (k == 2) pair_tails[i] |= b;
                if (k == 3) third[i][j] |= core ^ a ^ b;
                if (k > 3) {
                    const Mask c = lowest(core ^ a ^ b);
                    long_third[i][j] |= c;
                    long_tails[(i * 128 + j) * 128 + position(c)].push_back(core ^ a ^ b ^ c);
                }
            }
            for (Mask a = core; a; a ^= lowest(a)) {
                add_one[core ^ lowest(a)] |= lowest(a);
                for (Mask b = a ^ lowest(a); b; b ^= lowest(b)) {
                    const Mask two = lowest(a) | lowest(b);
                    add_multiple[0][core ^ two].push_back(two);
                    for (Mask c = b ^ lowest(b); c; c ^= lowest(c)) {
                        const Mask three = two | lowest(c);
                        add_multiple[1][core ^ three].push_back(three);
                    }
                }
            }
        }
    }

    bool check_core(Mask marks) const {
        if (empty_core || (marks & singletons)) return true;
        for (Mask tail = marks; tail; tail ^= lowest(tail)) {
            const int i = position(tail);
            const Mask next = tail ^ lowest(tail);
            if (next & pair_tails[i]) return true;
            for (Mask more = next; more; more ^= lowest(more)) {
                const int j = position(more);
                const Mask remaining = more ^ lowest(more);
                if (third[i][j] & remaining) return true;
                for (Mask close = long_third[i][j] & remaining; close; close ^= lowest(close)) {
                    const int k = position(close);
                    for (Mask suffix : long_tails.at((i * 128 + j) * 128 + k))
                        if (!(suffix & ~remaining)) return true;
                }
            }
        }
        return false;
    }

    bool contains_core(Mask marks) {
        auto& cached = failure_cache[MaskHash{}(marks) & (failure_cache.size() - 1)];
        if (cached.marked && cached.mask == marks) return cached.fails;
        const bool found = check_core(marks);
        cached = {marks, true, found};
        return found;
    }

    void place(Mask remainder, const Triple& pref, std::array<int, 3> budgets) {
        if (!remainder) {
            search(pref);
            return;
        }
        const Mask next = lowest(remainder);
        for (int i = 0; i < 3; ++i) {
            if (!budgets[i] || size(pref[i]) == 3 || (pref[i] & incompatible[position(next)])) continue;
            bool redundant = false;
            for (int j = 0; j < i; ++j)
                redundant |= pref[j] == pref[i] && budgets[j] == budgets[i];
            if (redundant) continue;
            Triple work = pref;
            work[i] |= next;
            --budgets[i];
            place(remainder ^ next, work, budgets);
            ++budgets[i];
        }
    }

    void search(Triple pref) {
        std::sort(pref.begin(), pref.end());
        if (!visited.insert(pref).second) return;
        std::array<std::array<Mask, 4>, 3> choices{};
        std::array<std::array<int, 4>, 3> lengths{};
        std::array<int, 3> counts{size(pref[0]), size(pref[1]), size(pref[2])};
        std::array<int, 3> options{};
        const Mask used = pref[0] | pref[1] | pref[2];
        for (int i = 0; i < 3; ++i) {
            if (counts[i] < 3) {
                choices[i][0] = pref[i];
                lengths[i][0] = counts[i];
                ++options[i];
            }
            for (Mask m = pref[i]; m; m ^= lowest(m)) {
                lengths[i][options[i]] = counts[i] - 1;
                choices[i][options[i]++] = pref[i] ^ lowest(m);
            }
        }

        int maximum = -1;
        Mask fixed = 0;
        std::array<int, 3> room{};
        for (int a = 0; a < options[0]; ++a)
            for (int b = 0; b < options[1]; ++b)
                for (int c = 0; c < options[2]; ++c) {
                    const int total = lengths[0][a] + lengths[1][b] + lengths[2][c];
                    if (total <= maximum) continue;
                    const Mask marks = choices[0][a] | choices[1][b] | choices[2][c];
                    if (contains_core(marks)) continue;
                    if (total == 6) return;
                    maximum = total;
                    fixed = marks;
                    room = {2 - lengths[0][a], 2 - lengths[1][b], 2 - lengths[2][c]};
                }
        if (maximum < 0) {
            for (int i = 0; i < 3; ++i) if (counts[i] < 3) {
                Mask available = (n == 128 ? ~Mask{0} : bit(n) - 1) & ~used;
                for (Mask m = pref[i]; m; m ^= lowest(m)) available &= ~incompatible[position(m)];
                for (Mask m = available; m; m ^= lowest(m)) {
                    auto extended = pref;
                    extended[i] |= lowest(m);
                    search(extended);
                }
                return;
            }
            complete.push_back(pref);
            return;
        }

        if (maximum >= 3) {
            complete_prescription(fixed, used, pref, room, 6 - maximum);
        } else {
            const Mask forbidden = used ^ fixed;
            for (Mask core : cores)
                if (!(core & forbidden) && size(core & ~fixed) <= 6 - maximum)
                    place(core & ~fixed, pref, room);
        }
    }

    void complete_prescription(Mask fixed, Mask used, const Triple& pref,
                               const std::array<int, 3>& room, int left) {
        // Each key is the part of a minimal failure already prescribed, and
        // each value lists what is still needed. New members cannot have
        // already been used elsewhere in the partial roster.
        Mask single = 0;
        for (Mask known = fixed;; known = (known - 1) & fixed) {
            if (auto it = add_one.find(known); it != add_one.end()) single |= it->second;
            if (!known) break;
        }
        single &= ~used;
        for (Mask m = single; m; m ^= lowest(m)) place(lowest(m), pref, room);
        if (left == 1) return;
        std::unordered_set<Mask, MaskHash> pairs;
        for (Mask known = fixed;; known = (known - 1) & fixed) {
            if (auto it = add_multiple[0].find(known); it != add_multiple[0].end())
                for (Mask missing : it->second)
                    if (!(missing & (used | single)) && pairs.insert(missing).second)
                        place(missing, pref, room);
            if (!known) break;
        }
        if (left == 2) return;
        std::unordered_set<Mask, MaskHash> seen_three;
        for (Mask known = fixed;; known = (known - 1) & fixed) {
            if (auto it = add_multiple[1].find(known); it != add_multiple[1].end())
                for (Mask missing : it->second) {
                    if ((missing & (used | single)) || !seen_three.insert(missing).second) continue;
                    bool superseded = false;
                    for (Mask m = missing; m && !superseded; m ^= lowest(m))
                        superseded = pairs.contains(missing ^ lowest(m));
                    if (!superseded) place(missing, pref, room);
                }
            if (!known) break;
        }
    }
};

struct Result {
    std::vector<Triple> rosters;
};
}

extern "C" {
void* recount_candidates(int n, const Word* flat_laws, int law_count, Word* stats) {
    auto* result = new Result;
    if (n < 9) return result;
    std::vector<Mask> laws;
    std::vector<Mask> adjacent(n);
    std::vector<std::vector<Mask>> incident(n);
    for (int j = 0; j < law_count; ++j) {
        Mask law = (Mask(flat_laws[2*j + 1]) << 64) | flat_laws[2*j];
        laws.push_back(law);
        for (Mask m = law; m; m ^= lowest(m)) {
            int i = position(m);
            adjacent[i] |= law ^ bit(i);
            incident[i].push_back(law);
        }
    }
    RawStates raw(laws, adjacent);
    const int root = raw.build(0, 0);
    Prescriptions prescriptions(raw, incident);
    const int failures = prescriptions.project(root, 6);
    prescriptions.find_minimal(failures, 0, {}, 0);
    stats[0] = raw.states.nodes.size();
    stats[1] = prescriptions.fails.nodes.size();
    stats[2] = prescriptions.minimal.size();
    if (root && !prescriptions.minimal.empty()) {
        Rosters search(adjacent, prescriptions.minimal);
        search.search({0, 0, 0});
        stats[3] = search.visited.size();
        result->rosters = std::move(search.complete);
    }
    stats[4] = result->rosters.size();
    stats[5] = bool(root);
    return result;
}

void recount_take(void* opaque, Word* flat) {
    auto* result = static_cast<Result*>(opaque);
    for (const auto& triple : result->rosters)
        for (Mask block : triple) {
            *flat++ = static_cast<Word>(block);
            *flat++ = static_cast<Word>(block >> 64);
        }
    delete result;
}
}
