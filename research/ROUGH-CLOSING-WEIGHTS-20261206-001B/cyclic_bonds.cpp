// Exact minimal constrained sets from whole-roster directed costs.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <unordered_set>
#include <vector>
using Costs = std::vector<std::vector<int>>;
using Set = std::vector<int>;

void emit(const Set& set) {
    for (int name : set) std::cout << name << ' ';
    std::cout << '\n';
}

// Held--Karp, fixing the least member of each subset as its starting name.
void exhaustive(const Costs& distance) {
    const int n = distance.size();
    if (n > 21) throw std::runtime_error("too many names for full subset table");
    const int end = 1 << n;
    constexpr uint16_t unreachable = 65535;
    std::vector<uint16_t> path(std::size_t(end)*n, unreachable);
    std::vector<char> constrained(end);
    for (int i = 0; i < n; ++i) path[std::size_t(1<<i)*n+i] = 0;
    for (int mask = 1; mask < end; ++mask) {
        const int start = __builtin_ctz(static_cast<unsigned>(mask));
        auto row = &path[std::size_t(mask)*n];
        int minimum = unreachable;
        bool smaller = false;
        for (int bits = mask; bits; bits &= bits-1) {
            const int i = __builtin_ctz(static_cast<unsigned>(bits));
            minimum = std::min(minimum, row[i]+distance[i][start]);
            smaller = smaller || constrained[mask^(1<<i)];
        }
        const int size = __builtin_popcount(static_cast<unsigned>(mask));
        const bool witnessed = size >= 3 && minimum <= 3*(size-2);
        constrained[mask] = smaller || witnessed;
        if (witnessed && !smaller) {
            Set support;
            for (int i = 0; i < n; ++i) if (mask & (1<<i)) support.push_back(i);
            emit(support);
        }
        const auto above_start = (end-1) & ~((2<<start)-1) & ~mask;
        for (int missing = above_start; missing; missing &= missing-1) {
            const int j = __builtin_ctz(static_cast<unsigned>(missing));
            int cost = unreachable;
            for (int bits = mask; bits; bits &= bits-1) {
                const int i = __builtin_ctz(static_cast<unsigned>(bits));
                cost = std::min(cost, row[i]+distance[i][j]);
            }
            path[std::size_t(mask|(1<<j))*n+j] = static_cast<uint16_t>(cost);
        }
    }
}

struct Clipped {
    const Costs& distance;
    explicit Clipped(const Costs& costs) : distance(costs) {}
    int order = 0;
    int budget = 0;
    std::unordered_set<uint64_t> smaller_bonds;
    std::vector<uint64_t> new_bonds;
    Set chosen;

    static uint64_t key(const Set& set, int subset) {
        uint64_t value = 0;
        for (int bits = subset; bits; bits &= bits-1) {
            const int i = __builtin_ctz(static_cast<unsigned>(bits));
            value = (value << 10) | (set[i]+1);
        }
        return value;
    }
    bool contains_known() const {
        const int full = (1<<chosen.size())-1;
        const int last_bit = 1<<(chosen.size()-1);
        // Earlier recursive calls checked every subset without the last member.
        for (int subset = full; subset; subset=(subset-1)&full) {
            const int size = __builtin_popcount(static_cast<unsigned>(subset));
            if ((subset & last_bit) && size >= 3 && size < order
                    && smaller_bonds.count(key(chosen, subset))) return true;
        }
        return false;
    }
    bool short_cycle(int last, int left, int spent) const {
        if (!left) return spent + distance[last][chosen.front()] <= budget;
        for (int bits=left; bits; bits&=bits-1) {
            const int i=__builtin_ctz(static_cast<unsigned>(bits));
            const int next=chosen[i], new_cost=spent+distance[last][next];
            // A shortest return through any remaining names costs at least the direct return.
            if (new_cost+distance[next][chosen.front()]<=budget
                    && short_cycle(next,left^(1<<i),new_cost)) return true;
        }
        return false;
    }
    void search(const Set& candidates) {
        for (std::size_t i=0; i<candidates.size(); ++i) {
            if (chosen.size()+candidates.size()-i < static_cast<std::size_t>(order)) break;
            const int v=candidates[i];
            chosen.push_back(v);
            if (!contains_known()) {
                if (static_cast<int>(chosen.size()) == order) {
                    if (short_cycle(chosen.front(),(1<<order)-2,0)) {
                        new_bonds.push_back(key(chosen,(1<<order)-1));
                        emit(chosen);
                    }
                } else {
                    Set tail;
                    for (std::size_t j=i+1; j<candidates.size(); ++j) {
                        const int w=candidates[j];
                        if (distance[v][w]+distance[w][v]<=budget) tail.push_back(w);
                    }
                    search(tail);
                }
            }
            chosen.pop_back();
        }
    }
    void run(int max_order) {
        if (distance.size()>=1023 || max_order>6 || max_order<3)
            throw std::runtime_error("unsupported clipped size");
        Set candidates;
        for (int i=0;i<static_cast<int>(distance.size());++i) candidates.push_back(i);
        for (order=3;order<=max_order;++order) {
            budget=3*(order-2);
            new_bonds.clear();
            search(candidates);
            smaller_bonds.insert(new_bonds.begin(),new_bonds.end());
        }
    }
};

int main() {
    int n, max_order;
    if (!(std::cin>>n>>max_order) || n<3) return 2;
    Costs distance(n, Set(n));
    for (auto& row : distance) for (int& d : row) {
        if (!(std::cin>>d) || d<0 || d>2*n) return 2;
    }
    if (max_order==0) exhaustive(distance);
    else Clipped{distance}.run(max_order);
}
