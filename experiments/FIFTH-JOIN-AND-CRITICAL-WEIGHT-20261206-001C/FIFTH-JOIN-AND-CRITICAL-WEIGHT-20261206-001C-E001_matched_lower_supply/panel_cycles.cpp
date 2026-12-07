#include <algorithm>
#include <cstdint>
#include <vector>

// Proposition 3: check every simple measured cycle, fixing its least name.
// dp[visited,last] is the cheapest simple walk from start through exactly
// visited, ending at last. A returned cycle consists entirely of named originals.
extern "C" int cyclic_blocker(int n, const int* distance, int* result) {
    if (n < 3 || n > 13) return -1;
    constexpr int unvisited = 1 << 27;
    for (int start = 0; start + 2 < n; ++start) {
        const int k = n - start - 1, states = 1 << k;
        std::vector<int> best(states * k, unvisited);
        std::vector<std::int8_t> previous(states * k, -1);
        for (int j = 0; j < k; ++j) best[(1 << j) * k + j] = distance[start * n + start + 1 + j];
        for (int seen = 1; seen < states; ++seen) {
            const int size = 1 + __builtin_popcount(static_cast<unsigned>(seen));
            for (int tails = seen; tails; tails &= tails - 1) {
                const int last = __builtin_ctz(static_cast<unsigned>(tails));
                const int last_name = start + 1 + last, at = seen * k + last;
                const int cost = best[at];
                if (size >= 3 && cost + distance[last_name * n + start] <= 3 * (size - 2)) {
                    result[0] = start;
                    int remaining = seen, end = last;
                    for (int i = size - 1; i >= 1; --i) {
                        result[i] = start + 1 + end;
                        const int prev = previous[remaining * k + end];
                        remaining ^= 1 << end;
                        end = prev;
                    }
                    return size;
                }
                for (int open = states - 1 - seen; open; open &= open - 1) {
                    const int next = __builtin_ctz(static_cast<unsigned>(open));
                    const int target = (seen | (1 << next)) * k + next;
                    const int added = cost + distance[last_name * n + start + 1 + next];
                    if (added < best[target]) {
                        best[target] = added;
                        previous[target] = last;
                    }
                }
            }
        }
    }
    return 0;
}
