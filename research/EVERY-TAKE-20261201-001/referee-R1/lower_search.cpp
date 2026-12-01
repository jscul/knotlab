// Compute all small zero prescriptions that fail, simultaneously with one law
// removed.  Then cover all ways to read three zeros on a candidate roster.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <stdexcept>
#include <unordered_set>
#include <unordered_map>
#include <vector>
#include <memory>
#include <cmath>
#include <deque>
#include <span>
#include <cstdlib>
#include <cstdio>
#include <chrono>
#include <numeric>

using M = unsigned __int128;
using R = std::array<M, 3>;
using U = uint64_t;
M one(int i) {
    return M(1)<<i;
}
int bits(M x) {
    return std::popcount(U(x))+std::popcount(U(x>>64));
}
M low(M x) {
    return x&-x;
}
int first(M x) {
    return U(x)?std::countr_zero(U(x)):64+std::countr_zero(U(x>>64));
}
struct H {
    size_t operator()(M x) const noexcept {
        return U(x)*11995408973635179863ULL ^ U(x>>64)*10150724397891781847ULL;
    }
};
U mix64(U x) {
    x ^= x>>30;
    x *= 0xbf58476d1ce4e5b9ULL;
    x ^= x>>27;
    x *= 0x94d049bb133111ebULL;
    return x^(x>>31);
}
const size_t diagram_budget = []{
    const char *requested = std::getenv("LOWER_DIAGRAM_BUDGET");
    return requested ? std::clamp<size_t>(std::strtoull(requested, nullptr, 10), 100000, 3000000) : 550000;
}();
struct Visited {
    std::vector<U> keys = std::vector<U>(256);
    size_t used = 0;
    void put_raw(U key) {
        size_t i = mix64(key)&(keys.size()-1);
        while (keys[i]) i = (i+1)&(keys.size()-1);
        keys[i] = key;
    }
    bool add(const R& parts) {
        U key = 0;
        int shift = 0;
        for (M part : parts) {
            int inner = shift;
            for (M p = part;p;p -= low(p)) {
                key |= U(first(p)+1)<<inner;
                inner += 7;
            }
            shift += 21;
        }
        ++key;
        size_t i = mix64(key)&(keys.size()-1);
        while (keys[i]) {
            if (keys[i] == key) return false;
            i = (i+1)&(keys.size()-1);
        }
        keys[i] = key;
        ++used;
        if (used*10>keys.size()*7) {
            std::vector<U> old(keys.size()*2);
            keys.swap(old);
            for (U e : old) if (e) put_raw(e);
        }
        return true;
    }
};
struct Clause {
    M pos, neg, mark, live;
};
struct Result {
    R blocks;
    M needed;
};
#include "lower_bdd.hpp"
struct Search {
    int n, m;
    M all, cases_mask;
    std::vector<M> law, meet, wide_laws;
    std::vector<int> order, rank;
    std::vector<std::vector<Clause>> buckets;
    std::vector<Clause> terminal;
    std::unordered_map<M, M, H> blockers;
    std::vector<M> minimal;
    std::unordered_map<M, M, H> query_cache;
    Visited visited;
    std::vector<M> last_key;
    std::vector<unsigned char> last_value;
    std::vector<Result> output;
    std::unordered_map<M, std::array<std::vector<M>, 7>, H> aug;
    std::unordered_set<M, H> minimal_lookup;
    std::unordered_map<M, M, H> singles;
    std::unordered_map<M, M, H> single_cache;
    size_t max_bucket = 0, calls = 0;
    bool deletion;
    std::unique_ptr<BProjection> projection;
    Search(int n_, int m_, const U *data, bool del):n(n_), m(m_), all(one(n)-1), cases_mask(one(m+1)-1), meet(n), rank(n), buckets(n), deletion(del) {
        for (int i = 0;i<m;++i) {
            M k = (M(data[2*i+1])<<64)|data[2*i];
            law.push_back(k);
            if (bits(k)>3) wide_laws.push_back(k);
            for (M s = k;s;s -= low(s)) meet[first(s)] |= k;
        }
    }
    // Choose a low-width order using the current neighbors, with later names
    // first on ties.  Each clause lives only in the bucket of its next variable.
    void choose_order() {
        auto neighbors = meet;
        M left = all;
        for (int at = 0;at<n;++at) {
            int best = -1, degree = 100000, fill = 100000;
            for (M s = left;s;s -= low(s)) {
                int v = first(s);
                M adj = neighbors[v]&left&~one(v);
                int d = bits(adj);
                if (d>degree) continue;
                int f = 0;
                for (M u = adj;u;u -= low(u)) f += bits(adj&~neighbors[first(u)]);
                if (d<degree || f<fill || (d == degree && f == fill && v>best)) {
                    degree = d;
                    fill = f;
                    best = v;
                }
            }
            rank[best] = at;
            order.push_back(best);
            left ^= one(best);
            M adj = neighbors[best]&left;
            for (M u = adj;u;u -= low(u)) neighbors[first(u)] |= adj;
        }
    }
    bool legal(M a) const {
        int count = bits(a);
        if (count>6) return false;
        if (count<4) return true;
        for (M k : wide_laws) if (bits(a&k)>3) return false;
        return true;
    }
    void put(Clause c) {
        if (!c.live) return;
        M rest = c.pos|c.neg;
        if (!rest) {
            terminal.push_back(c);
            return;
        }
        int k = n;
        for (M s = rest;s;s -= low(s)) k = std::min(k, rank[first(s)]);
        buckets[k].push_back(c);
    }
    static std::vector<Clause> reduce(std::vector<Clause>&v) {
        auto key = [](const Clause& c) {
            return std::tuple(bits(c.mark)+bits(c.pos)+bits(c.neg), c.pos, c.neg, c.mark);
        };
        std::sort(v.begin(), v.end(), [&](const auto&a, const auto&b) {
            return key(a)<key(b);
        });
        std::vector<Clause> keep;
        std::unordered_map<M, std::vector<size_t>, H> index;
        for (size_t i = 0;i<v.size();) {
            Clause c = v[i++];
            while (i<v.size() && v[i].pos == c.pos && v[i].neg == c.neg && v[i].mark == c.mark) c.live |= v[i++].live;
            for (M marks = c.mark;;marks = (marks-1)&c.mark) {
                if (auto found = index.find(marks);found != index.end()) for (size_t j : found->second) {
                    const Clause& d = keep[j];
                    if ((c.live&d.live) && !(d.pos&~c.pos) && !(d.neg&~c.neg)) {
                        c.live &= ~d.live;
                        if (!c.live) break;
                    }
                }
                if (!marks || !c.live) break;
            }
            if (c.live) {
                index[c.mark].push_back(keep.size());
                keep.push_back(c);
            }
        }
        return keep;
    }
    void project() {
        if (!deletion) {
            int trials = std::getenv("LOWER_ALTERNATE_ORDERS") ? 4 : 1;
            for (int trial = 0; trial < trials && !projection; ++trial) {
                try {
                    projection = std::make_unique<BProjection>(law, trial);
                } catch (const std::length_error&) {
                    projection.reset();
                }
            }
            if (projection) {
                minimal = projection->minima;
                for (M k : minimal) {
                    minimal_lookup.insert(k);
                    blockers[k] = one(m);
                    for (M s = k;;s = (s-1)&k) {
                        M e = k^s;
                        aug[s][bits(e)].push_back(e);
                        if (bits(e) == 1) singles[s] |= e;
                        if (!s) break;
                    }
                }
                max_bucket = projection->ban.nodes.size();
                return;
            }
        }
        choose_order();
        // Case i omits law i. The final case enforces all laws.
        for (int i = 0;i<m;++i) {
            M kept = deletion?(cases_mask^one(i)):one(m);
            put({law[i], 0, 0, kept});
            put({0, law[i], 0, kept});
        }
        for (int at = 0;at<n;++at) {
            M v = one(order[at]);
            auto terms = reduce(buckets[at]);
            std::vector<Clause>().swap(buckets[at]);
            max_bucket = std::max(max_bucket, terms.size());
            std::vector<Clause> pos, neg;
            for (auto c : terms) {
                if (c.pos&v) {
                    c.pos ^= v;
                    pos.push_back(c);
                    if (legal(c.mark|v)) put({c.pos, c.neg, c.mark|v, c.live});
                }
                else {
                    c.neg ^= v;
                    neg.push_back(c);
                }
            }
            for (const auto&a : pos) for (const auto&b : neg) {
                M live = a.live&b.live;
                if (!live || (a.pos&b.neg) || (a.neg&b.pos)) continue;
                M marks = a.mark|b.mark;
                if (legal(marks)) put({a.pos|b.pos, a.neg|b.neg, marks, live});
            }
        }
        // A prescription uses at most six names. Find a surviving subsuming term
        // by looking up its at most 64 subsets, including any empty obstruction.
        for (auto c : terminal) blockers[c.mark] |= c.live;
        std::vector<M> supports;
        for (const auto& p : blockers) supports.push_back(p.first);
        std::sort(supports.begin(), supports.end(), [](M a, M b) {
            return bits(a) != bits(b)?bits(a)<bits(b):a<b;
        });
        std::unordered_set<M, H> minimal_set;
        for (M k : supports) {
            bool covered = false;
            if (k) for (M s = (k-1)&k;;s = (s-1)&k) {
                if (minimal_set.count(s)) {
                    covered = true;
                    break;
                }
                if (!s) break;
            }
            if (!covered) {
                minimal.push_back(k);
                minimal_set.insert(k);
                minimal_lookup.insert(k);
                for (M s = k;;s = (s-1)&k) {
                    M extra = k^s;
                    aug[s][bits(extra)].push_back(extra);
                    if (bits(extra) == 1) singles[s] |= extra;
                    if (!s) break;
                }
            }
        }
    }
    bool impossible(M k) {
        if (projection) {
            if (last_value.empty()) {
                size_t requested = size_t(1) << (n<30?13:n<55?17:20);
                last_key.resize(requested);
                last_value.resize(requested);
            }
            size_t ix = mix64(U(k)^std::rotl(U(k>>64), 21))&(last_value.size()-1);
            if (last_value[ix] && last_key[ix] == k) return last_value[ix] == 2;
            bool bad = projection->test(k);
            last_key[ix] = k;
            last_value[ix] = 1+int(bad);
            return bad;
        }
        auto it = query_cache.find(k);
        if (it != query_cache.end()) return it->second;
        bool result = false;
        for (M s = k;;s = (s-1)&k) {
            if (minimal_lookup.count(s)) {
                result = true;
                break;
            }
            if (!s) break;
        }
        query_cache.emplace(k, result);
        return result;
    }
    M excluded(M k) {
        M w = 0;
        for (M s = k;;s = (s-1)&k) {
            if (auto i = blockers.find(s);i != blockers.end()) w |= i->second;
            if (!s || w == cases_mask) break;
        }
        return w;
    }
    void extend(R parts, std::array<int, 3> rooms, M todo) {
        if (!todo) {
            std::sort(parts.begin(), parts.end());
            list(parts);
            return;
        }
        M v = low(todo);
        int x = first(v);
        for (int j = 0;j<3;++j) {
            if (!rooms[j] || bits(parts[j]) == 3 || (meet[x]&parts[j])) continue;
            bool duplicate = false;
            for (int i = 0;i<j;++i) if (parts[i] == parts[j] && rooms[i] == rooms[j]) duplicate = true;
            if (duplicate) continue;
            parts[j] |= v;
            --rooms[j];
            extend(parts, rooms, todo^v);
            ++rooms[j];
            parts[j] ^= v;
        }
    }
    M single_extensions(M z) {
        auto c = single_cache.find(z);
        if (c != single_cache.end()) return c->second;
        M next = 0;
        for (M q = z;;q = (q-1)&z) {
            auto t = singles.find(q);
            if (t != singles.end()) next |= t->second;
            if (!q) break;
        }
        single_cache.emplace(z, next);
        return next;
    }
    void list(R r) {
        if (!visited.add(r)) return;
        ++calls;
        std::array<std::array<M, 4>, 3> choices;
        std::array<int, 3> nchoices{};
        auto each = [&](int j) {
            return std::span<const M>(choices[j].data(), nchoices[j]);
        };
        for (int j = 0;j<3;++j) {
            if (bits(r[j]) <= 2) choices[j][nchoices[j]++] = r[j];
            for (M s = r[j];s;s -= low(s)) choices[j][nchoices[j]++] = r[j]^low(s);
        }
        // Choose a possible majority-zero prescription with as many names already
        // determined as possible and whose extension still needs an obstruction.
        M used = r[0]|r[1]|r[2], needed = 0;
        int best = -1, tie = 1000;
        R selected{};
        M best_single = 0;
        R allowed{};
        for (int j = 0;j<3;++j) {
            allowed[j] = all&~used;
            for (M s = r[j];s;s -= low(s)) allowed[j] &= ~meet[first(s)];
        }
        bool complete = bits(used) == 9;
        for (M a : each(0)) for (M b : each(1)) for (M c : each(2)) {
            M z = a|b|c;
            int size = bits(z);
            if (size<best || (size == best && size != 5)) continue;
            if (!impossible(z)) {
                if (size == 6) return;
                if (size == 5) {
                    R part = {a, b, c};
                    int j = 0;
                    while (bits(part[j]) == 2)++j;
                    M next = single_extensions(z)&allowed[j];
                    int count = bits(next);
                    if (!count) return;
                    if (count<tie) {
                        tie = count;
                        best = size;
                        selected = part;
                        best_single = next;
                    }
                } else {
                    best = size;
                    selected = {a, b, c};
                }
            }

        }
        if (best<0) {
            if (complete) {
                if (deletion) for (M a : each(0)) for (M b : each(1)) for (M c : each(2)) needed |= cases_mask&~excluded(a|b|c);
                output.push_back({r, needed});
                return;
            }
            for (int j = 0;j<3;++j) if (bits(r[j])<3) {
                M candidates = all^used;
                for (M s = r[j];s;s -= low(s)) candidates &= ~meet[first(s)];
                for (M s = candidates;s;s -= low(s)) {
                    R n = r;
                    n[j] |= low(s);
                    std::sort(n.begin(), n.end());
                    list(n);
                }
                return;
            }
        }
        if (best == 5) {
            int j = 0;
            while (bits(selected[j]) == 2)++j;
            for (M s = best_single;s;s -= low(s)) {
                R n = r;
                n[j] |= low(s);
                std::sort(n.begin(), n.end());
                list(n);
            }
            return;
        }
        M fixed = selected[0]|selected[1]|selected[2];
        std::array<int, 3> rooms;
        for (int j = 0;j<3;++j) rooms[j] = 2-bits(selected[j]);
        std::array<const std::array<std::vector<M>, 7>*, 64> queries;
        int num = 0;
        for (M q = fixed;;q = (q-1)&fixed) {
            if (auto i = aug.find(q);i != aug.end()) queries[num++] = &i->second;
            if (!q) break;
        }
        std::unordered_set<M, H> minimal_add;
        for (int nadd = 1;nadd <= 6-best;++nadd) for (auto l : std::span(queries.data(), num)) for (M add : (*l)[nadd]) {
            if (add&used) continue;
            bool redundant = false;
            if (!minimal_add.empty()) for (M k = add;k;k = (k-1)&add) if (minimal_add.count(k)) {
                redundant = true;
                break;
            }
            if (!redundant) {
                minimal_add.insert(add);
                extend(r, rooms, add);
            }
        }
    }
    // Three disjoint legal blocks may be impossible even before any truth test.
    bool fits(M remain, int more) {
        if (!more) return true;
        for (M a = remain;a;a -= low(a)) {
            M x = low(a);
            for (M b = (a^x)&~meet[first(x)];b;b -= low(b)) {
                M y = low(b);
                for (M c = (b^y)&~meet[first(y)];c;c -= low(c))
                if (fits(remain^x^y^low(c), more-1)) return true;
            }
        }
        return false;
    }
    void run() {
        if (n<9 || !fits(all, 3)) return;
        const auto begun = std::chrono::steady_clock::now();
        project();
        const bool trace = std::getenv("LOWER_PHASE_TIMING") != nullptr;
        auto seconds = [&]{ return std::chrono::duration<double>(std::chrono::steady_clock::now() - begun).count(); };
        if (trace) std::fprintf(stderr, "projection %.3fs %zu minimal prescriptions; %s\n",
                                seconds(), minimal.size(), projection ? "diagram" : "clauses");
        if (!minimal.empty()) list({0, 0, 0});
        if (trace) std::fprintf(stderr, "rosters %.3fs %zu visited\n", seconds(), visited.used);
    }
};
extern "C" void* lower_find(int n, int m, const U *laws, U* stats, int deletion) {
    if (n > 127 || m > 126) return nullptr;
    auto p = std::make_unique<Search>(n, m, laws, deletion != 0);
    p->run();
    stats[0] = p->output.size();
    stats[1] = p->calls;
    stats[2] = p->blockers.size();
    stats[3] = p->max_bucket;
    stats[4] = p->query_cache.size();
    return p.release();
}
extern "C" void lower_collect(void* ptr, U* dest) {
    std::unique_ptr<Search> p(static_cast<Search*>(ptr));
    for (const auto& item : p->output) {
        for (M v : item.blocks) {
            *dest++ = U(v);
            *dest++ = U(v>>64);
        }
        *dest++ = U(item.needed);
        *dest++ = U(item.needed>>64);
    }
}
