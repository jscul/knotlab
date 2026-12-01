// Count unordered packings of three disjoint eligible three-member blocks.
// The derivation and the unrestricted control are in strict_method.md.
#include <algorithm>
#include <cstdint>
#include <string>
#include <vector>

using Count = __int128_t;
using Int = std::int64_t;

static std::string decimal(Count x) {
    if (x == 0) return "0";
    std::string answer;
    while (x > 0) {
        answer.push_back(char('0' + x % 10));
        x /= 10;
    }
    std::reverse(answer.begin(), answer.end());
    return answer;
}

extern "C" const char* packing_count(int n, const unsigned char* compatible) {
    static std::string answer;
    if (n < 9) {
        answer = "0";
        return answer.c_str();
    }
    // d[x,y] is the number of eligible blocks containing this pair.
    std::vector<Int> d(n * n), degree(n), bad_degree(n);
    Int dsum = 0, forbidden_pairs = 0;
    for (int x = 0; x < n; ++x) {
        const auto* cx = compatible + n*x;
        for (int y = x+1; y < n; ++y) {
            if (!cx[y]) {
                ++forbidden_pairs;
                ++bad_degree[x];
                ++bad_degree[y];
                continue;
            }
            const auto* cy = compatible + n*y;
            Int count = 0;
            for (int z = 0; z < n; ++z) count += cx[z] & cy[z];
            d[n*x+y] = d[n*y+x] = count;
            degree[x] += count;
            degree[y] += count;
            dsum += count;
        }
    }
    for (auto& value : degree) value /= 2;
    const Int blocks = dsum / 3;
    Count twice_pairs = 0, sum_squares = 0, correction = 0;
    std::vector<int> excluded;
    for (int x = 0; x < n; ++x) {
        const auto* cx = compatible + n*x;
        const auto* dx = d.data() + n*x;
        for (int y = x+1; y < n; ++y) {
            const Int h = dx[y];
            if (!h) continue;
            const auto* cy = compatible + n*y;
            const auto* dy = d.data() + n*y;
            Int inner = 0, weights = 0, total_degree = 0;
            Int bad_inside = 0, excluded_degrees = 0;
            excluded.clear();
            for (int z = 0; z < n; ++z) {
                inner += dx[z] * dy[z];
                if (cx[z] && cy[z]) {
                    weights += dx[z] + dy[z] - 1;
                    total_degree += degree[z];
                    if (z > y) {
                        const Int avoid = blocks - degree[x] - degree[y] - degree[z]
                                        + h + dx[z] + dy[z] - 1;
                        twice_pairs += avoid;
                        sum_squares += Count(avoid) * avoid;
                    }
                } else {
                    for (int w : excluded) bad_inside += !compatible[n*z+w];
                    excluded.push_back(z);
                    excluded_degrees += bad_degree[z];
                }
            }
            // e is the number of compatible pairs among common neighbors.
            const Int e = h*(h-1)/2 - (forbidden_pairs - excluded_degrees + bad_inside);
            const Int cross = (degree[x]-h)*(degree[y]-h) - inner + weights;
            correction += Count(h)*cross - Count(h-1)*(total_degree-weights)
                        + Count(3*h-4)*e;
        }
    }
    const Count three_packings = sum_squares - Count(blocks)*(twice_pairs/2) + correction;
    if (three_packings < 0 || three_packings % 3 || twice_pairs % 2) {
        answer = "arithmetic_error";
    } else {
        answer = decimal(three_packings / 3);
    }
    return answer.c_str();
}
