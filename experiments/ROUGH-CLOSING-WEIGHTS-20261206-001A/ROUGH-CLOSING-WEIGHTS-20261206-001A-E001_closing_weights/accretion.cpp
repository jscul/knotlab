// Weighted sampling of the protected one-knot accretion law on its reachable states.
#include <algorithm>
#include <array>
#include <cassert>
#include <charconv>
#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <queue>
#include <span>
#include <stdexcept>
#include <string_view>
#include <vector>

using Name = std::uint32_t;
using Knot = std::array<Name, 3>;
using Pair = std::array<Name, 2>;
using Clock = std::chrono::steady_clock;

constexpr Name absent = std::numeric_limits<Name>::max();
constexpr std::uint64_t golden = 0x9e3779b97f4a7c15ULL;

std::uint64_t mix(std::uint64_t value) {
    value = (value ^ (value >> 30)) * 0xbf58476d1ce4e5b9ULL;
    value = (value ^ (value >> 27)) * 0x94d049bb133111ebULL;
    return value ^ (value >> 31);
}

class Random {
public:
    explicit Random(std::uint64_t seed) : state_(seed) {}

    std::uint64_t below(std::uint64_t limit) {
        assert(limit);
        const auto threshold = (std::uint64_t(0) - limit) % limit;
        while (true) {
            state_ += golden;
            const auto word = mix(state_);
            if (word >= threshold) return word % limit;
        }
    }

private:
    std::uint64_t state_;
};

struct Node {
    struct Holding {
        Name partner;
        Name slot;
    };

    std::vector<Name> neighbors;
    // At most two outside a write. Visiting the outer pair before a paid
    // pair during an old write can briefly make three.
    std::array<Holding, 3> singly{};
    unsigned counts_singly = 0;
    Name close_slot = absent;
    Name incident = 0;

    Node() { neighbors.reserve(6); }

    auto singles() const { return std::span(singly).first(counts_singly); }

    Holding *paying_pair(Name partner) {
        auto all = std::span(singly).first(counts_singly);
        auto found = std::ranges::find(all, partner, &Holding::partner);
        return found == all.end() ? nullptr : &*found;
    }

    void add_singly(Name partner, Name slot) {
        assert(counts_singly < singly.size());
        singly[counts_singly++] = {partner, slot};
    }

    void remove_singly(Name partner) {
        auto *found = paying_pair(partner);
        assert(found);
        *found = singly[--counts_singly];
    }
};

struct Affected {
    std::array<Name, 15> names{};
    std::size_t size = 0;

    void add(Name name) {
        assert(size < names.size());
        names[size++] = name;
    }

    auto sort_unique() {
        auto all = std::span(names).first(size);
        std::ranges::sort(all);
        auto repeated = std::ranges::unique(all);
        return all.first(repeated.begin() - all.begin());
    }
};

class Growth {
public:
    Growth(Name horizon, bool prefix, bool replay = false)
        : keep_rows_(prefix || replay), replay_(replay) {
        nodes.reserve(horizon);
        levels_.reserve(horizon);
        for (int i = 0; i < 3; ++i) {
            nodes.emplace_back();
            levels_.push_back(0);
        }
        if (keep_rows_) rows.reserve(replay ? 2ULL * horizon : horizon);
        write({0, 1, 2});
    }

    void step(Random &rng, std::uint64_t numerator, std::uint64_t denominator) {
        const auto fresh_weight = denominator * fresh.size();
        const auto old_weight = numerator * close.size();
        if (old_weight > std::numeric_limits<std::uint64_t>::max() - fresh_weight)
            throw std::overflow_error("weighted menu exceeds 64 bits");
        assert(fresh_weight);
        const auto total_weight = fresh_weight + old_weight;
        expected_old_sum += static_cast<double>(old_weight) / static_cast<double>(total_weight);
        const auto choice = rng.below(total_weight);
        if (choice < fresh_weight) {
            const auto [a,b] = fresh[choice / denominator];
            const auto new_name = static_cast<Name>(nodes.size());
            nodes.emplace_back();
            const auto route = 1 + std::min(levels_[a], levels_[b]);
            levels_.push_back(route);
            parent_route_max = std::max(parent_route_max, route);
            write({a, b, new_name});
            return;
        }
        const auto center = close[(choice - fresh_weight) / numerator];
        const auto partners = nodes[center].singles();
        Knot knot{center, partners[0].partner, partners[1].partner};
        std::ranges::sort(knot);
        write(knot);
    }

    std::vector<Node> nodes;
    std::vector<Pair> fresh;
    std::vector<Name> close;
    std::vector<Knot> rows;
    std::vector<Pair> menus;
    std::uint64_t knots = 0;
    std::uint64_t write_hash = 0xcbf29ce484222325ULL;
    double expected_old_sum = 0;
    Name parent_route_max = 0;

private:
    bool keep_rows_;
    bool replay_;
    // The levels record birth routes for measurement only.
    std::vector<Name> levels_;

    void add_pair(Name a, Name b) {
        assert(std::ranges::find(nodes[a].neighbors, b) == nodes[a].neighbors.end());
        const auto slot = static_cast<Name>(fresh.size());
        fresh.push_back({a, b});
        nodes[a].add_singly(b, slot);
        nodes[b].add_singly(a, slot);
        nodes[a].neighbors.push_back(b);
        nodes[b].neighbors.push_back(a);
    }

    void close_pair(Name a, Name b, Name slot) {
        const auto [last_a, last_b] = fresh.back();
        fresh[slot] = fresh.back();
        nodes[last_a].paying_pair(last_b)->slot = slot;
        nodes[last_b].paying_pair(last_a)->slot = slot;
        fresh.pop_back();
        nodes[a].remove_singly(b);
        nodes[b].remove_singly(a);
    }

    void forget_close(Name center) {
        auto &slot = nodes[center].close_slot;
        if (slot == absent) return;
        close[slot] = close.back();
        nodes[close.back()].close_slot = slot;
        close.pop_back();
        slot = absent;
    }

    void refresh_close(Name center) {
        auto &node = nodes[center];
        if (node.counts_singly != 2 || node.incident < 3 || !(node.incident & 1)) return;
        auto a = node.singly[0].partner;
        auto b = node.singly[1].partner;
        if (nodes[a].neighbors.size() > nodes[b].neighbors.size()) std::swap(a, b);
        const auto &short_list = nodes[a].neighbors;
        const auto &long_list = nodes[b].neighbors;
        for (Name u : short_list) {
            if (u == b) return;
            if (u != center && std::ranges::find(long_list, u) != long_list.end()) return;
        }
        // The written rows contain every triple with all three pairs present.
        // An old write can therefore only have two present pairs, and its
        // unique center identifies its unordered written triple.
        node.close_slot = static_cast<Name>(close.size());
        close.push_back(center);
    }

    void write(Knot knot) {
        assert(knot[0] < knot[1] && knot[1] < knot[2]);
        Affected affected;
        for (Name v : knot) {
            affected.add(v);
            for (const auto &held : nodes[v].singles()) affected.add(held.partner);
            ++nodes[v].incident;
        }
        for (std::size_t i = 0; i < knot.size(); ++i) {
            for (std::size_t j = i + 1; j < knot.size(); ++j) {
                const Name a = knot[i], b = knot[j];
                if (auto *held = nodes[a].paying_pair(b)) close_pair(a, b, held->slot);
                else add_pair(a, b);
            }
        }
        for (Name v : knot) {
            assert(nodes[v].counts_singly == 0 || nodes[v].counts_singly == 2);
            for (const auto &held : nodes[v].singles()) affected.add(held.partner);
        }
        const auto indexes = affected.sort_unique();
        for (Name v : indexes) forget_close(v);
        for (Name v : indexes) refresh_close(v);
        ++knots;
        for (Name v : knot) write_hash = (write_hash ^ v) * 0x100000001b3ULL;
        if (keep_rows_) rows.push_back(knot);
        if (replay_) menus.push_back({static_cast<Name>(fresh.size()), static_cast<Name>(close.size())});
    }
};

template <typename Range> void array_json(const Range &values) {
    std::cout << '[';
    bool first = true;
    for (const auto &value : values) {
        if (!first) std::cout << ',';
        std::cout << value;
        first = false;
    }
    std::cout << ']';
}

template <typename Range> void rows_json(const Range &rows) {
    std::cout << '[';
    bool first = true;
    for (const auto &row : rows) {
        if (!first) std::cout << ',';
        array_json(row);
        first = false;
    }
    std::cout << ']';
}

class BreadthFirst {
public:
    explicit BreadthFirst(const Growth &growth) : distances(growth.nodes.size()) {
        offsets.reserve(growth.nodes.size() + 1);
        neighbors.reserve(6 * growth.nodes.size());
        for (const auto &node : growth.nodes) {
            offsets.push_back(neighbors.size());
            neighbors.insert(neighbors.end(), node.neighbors.begin(), node.neighbors.end());
        }
        offsets.push_back(neighbors.size());
        queue.reserve(growth.nodes.size());
    }

    auto shells(std::span<const Name> roots) {
        assert(!roots.empty());
        std::fill(distances.begin(), distances.end(), absent);
        queue.assign(roots.begin(), roots.end());
        for (Name v : roots) distances[v] = 0;
        std::vector<Name> counts{static_cast<Name>(queue.size()), 0};
        for (std::size_t read = 0; read < queue.size(); ++read) {
            const Name v = queue[read];
            const auto next = distances[v] + 1;
            for (auto i = offsets[v]; i < offsets[v + 1]; ++i) {
                const Name w = neighbors[i];
                if (distances[w] == absent) {
                    distances[w] = next;
                    if (next == counts.size()) counts.push_back(0);
                    ++counts[next];
                    queue.push_back(w);
                }
            }
        }
        assert(queue.size() == distances.size());
        if (counts.back() == 0) counts.pop_back();
        return counts;
    }

    std::vector<Name> distances;

private:
    std::vector<std::size_t> offsets;
    std::vector<Name> neighbors;
    std::vector<Name> queue;
};

using RankedName = std::pair<std::uint64_t, Name>;
using RootHeap = std::priority_queue<RankedName>;

void maybe_root(RootHeap &heap, std::size_t quota, RankedName entry) {
    if (!quota) return;
    if (heap.size() < quota) heap.push(entry);
    else if (entry < heap.top()) {
        heap.pop();
        heap.push(entry);
    }
}

auto selected_names(RootHeap &heap) {
    std::vector<Name> names(heap.size());
    for (std::size_t i = names.size(); i > 0; --i) {
        names[i - 1] = heap.top().second;
        heap.pop();
    }
    return names;
}

double elapsed(Clock::time_point start) {
    return std::chrono::duration<double>(Clock::now() - start).count();
}

void prefix_json(const Growth &growth, bool replay) {
    std::cout << "{\"names\":" << growth.nodes.size() << ",\"writes\":" << growth.knots
              << ",\"write_hash\":" << growth.write_hash << ",\"knots\":";
    rows_json(growth.rows);
    if (replay) {
        std::cout << ",\"menus\":";
        rows_json(growth.menus);
    }
    std::cout << "}\n";
}

void snapshot(const Growth &growth, std::uint64_t seed, std::size_t roots, double growth_seconds) {
    const auto start = Clock::now();
    const auto n = static_cast<Name>(growth.nodes.size());
    const auto boundary = growth.fresh.size();
    assert(boundary && growth.close.size() <= boundary);
    std::vector<Name> selvage;
    selvage.reserve(boundary);
    std::array<RootHeap, 3> panels;
    std::map<Name, std::uint64_t> closed;
    std::map<Name, std::uint64_t> open;
    std::uint64_t pair_twice_sum = 0;
    for (Name v = 0; v < n; ++v) {
        const auto &node = growth.nodes[v];
        const auto incident = node.incident;
        pair_twice_sum += node.neighbors.size();
        if (node.counts_singly == 2) {
            selvage.push_back(v);
            ++open[incident];
            if (v >= 3) maybe_root(panels[2], roots, {mix(seed ^ 0x243f6a8885a308d3ULL ^ v), v});
        } else {
            assert(node.counts_singly == 0 && incident >= 4 && !(incident & 1));
            ++closed[incident];
            if (v >= 3) maybe_root(panels[1], roots, {mix(seed ^ 0x13198a2e03707344ULL ^ v), v});
        }
        if (v >= 3) maybe_root(panels[0], roots, {mix(seed ^ 0xa4093822299f31d0ULL ^ v), v});
    }
    assert(selvage.size() == boundary && pair_twice_sum % 2 == 0);
    const auto pairs = pair_twice_sum / 2;
    assert(n + growth.knots == pairs + 1);

    BreadthFirst graph(growth);
    auto selvage_shells = graph.shells(selvage);
    auto depth = graph.distances;
    RankedName deepest{std::numeric_limits<std::uint64_t>::max(), absent};
    for (Name v = 0; v < n; ++v) {
        if (depth[v] + 1 == selvage_shells.size())
            deepest = std::min(deepest, RankedName{mix(seed ^ 0x082efa98ec4e6c89ULL ^ v), v});
    }
    const std::array<Name, 3> seed_names{0, 1, 2};
    const auto seed_shells = graph.shells(seed_names);
    const auto histogram = [](const auto &counts) {
        std::cout << '{';
        bool first = true;
        for (const auto &[value,tally] : counts) {
            if (!first) std::cout << ',';
            std::cout << '"' << value << "\":" << tally;
            first = false;
        }
        std::cout << '}';
    };
    std::cout << "{\"names\":" << n << ",\"knots\":" << growth.knots
              << ",\"fresh_offers\":" << boundary << ",\"old_offers\":" << growth.close.size()
              << ",\"selvage_names\":" << boundary << ",\"pairs\":" << pairs
              << ",\"twice_held_pairs\":" << pairs - boundary
              << ",\"closed_names\":" << n - boundary << ",\"write_hash\":" << growth.write_hash
              << ",\"expected_old_sum\":" << growth.expected_old_sum
              << ",\"expected_selvage_change_sum\":" << double(growth.knots - 1) - 2 * growth.expected_old_sum
              << ",\"parent_route_max\":" << growth.parent_route_max
              << ",\"seed_union_radius\":" << seed_shells.size() - 1
              << ",\"seed_union_nearest_selvage\":" << std::min({depth[0],depth[1],depth[2]})
              << ",\"selvage_depth_shells\":";
    array_json(selvage_shells);
    std::cout << ",\"seed_union_shells\":";
    array_json(seed_shells);
    std::cout << ",\"closed_incident\":";
    histogram(closed);
    std::cout << ",\"selvage_incident\":";
    histogram(open);
    std::cout << ",\"root_groups\":{\"seed\":";
    array_json(seed_names);
    const std::array<std::string_view, 3> labels{"grown","closed","selvage"};
    std::vector<Name> requested(seed_names.begin(), seed_names.end());
    for (std::size_t i = 0; i < panels.size(); ++i) {
        auto group = selected_names(panels[i]);
        std::cout << ",\"" << labels[i] << "\":";
        array_json(group);
        requested.insert(requested.end(), group.begin(), group.end());
    }
    std::cout << ",\"deepest\":";
    array_json(std::array{deepest.second});
    std::cout << "},\"roots\":[";
    requested.push_back(deepest.second);
    std::ranges::sort(requested);
    const auto duplicates = std::ranges::unique(requested);
    requested.erase(duplicates.begin(), requested.end());
    bool first = true;
    for (Name v : requested) {
        if (!first) std::cout << ',';
        const auto shells = graph.shells(std::array{v});
        std::cout << "{\"name\":" << v << ",\"selvage_depth\":" << depth[v]
                  << ",\"incident\":" << growth.nodes[v].incident << ",\"shells\":";
        array_json(shells);
        std::cout << '}';
        first = false;
    }
    std::cout << "],\"seconds_growth\":" << growth_seconds << ",\"seconds_metrics\":" << elapsed(start) << "}\n";
}

std::uint64_t unsigned_number(std::string_view text) {
    std::uint64_t number;
    int base = 10;
    if (text.starts_with("0x")) {
        text.remove_prefix(2);
        base = 16;
    }
    const auto [ptr, error] = std::from_chars(text.data(), text.data() + text.size(), number, base);
    if (error != std::errc{} || ptr != text.data() + text.size())
        throw std::invalid_argument("expected an unsigned integer");
    return number;
}

auto names_argument(std::string_view text) {
    std::vector<Name> sizes;
    while (!text.empty()) {
        auto token = text.substr(0, text.find(','));
        const auto n = unsigned_number(token);
        if (n < 3 || n >= absent || (!sizes.empty() && n <= sizes.back()))
            throw std::invalid_argument("name checkpoints must be strictly increasing and start at three or more");
        sizes.push_back(static_cast<Name>(n));
        if (text.size() == token.size()) break;
        text.remove_prefix(token.size() + 1);
        if (text.empty()) throw std::invalid_argument("expected another name checkpoint");
    }
    return sizes;
}

int main(int argc, char **argv) {
    std::ios::sync_with_stdio(false);
    std::cout << std::setprecision(17);
    try {
        std::uint64_t seed = 0, numerator = 0, denominator = 1, roots = 4;
        bool have_seed = false;
        bool prefix = false;
        bool replay = false;
        std::vector<Name> sizes;
        for (int i = 1; i < argc; ++i) {
            const std::string_view flag(argv[i]);
            if (flag == "--prefix") prefix = true;
            else if (flag == "--replay-receipt") replay = true;
            else if (i + 1 >= argc) throw std::invalid_argument("missing option value");
            else if (flag == "--seed") {
                seed = unsigned_number(argv[++i]);
                have_seed = true;
            } else if (flag == "--weight") {
                const std::string_view ratio(argv[++i]);
                const auto slash = ratio.find('/');
                numerator = unsigned_number(ratio.substr(0, slash));
                denominator = slash == ratio.npos ? 1 : unsigned_number(ratio.substr(slash + 1));
            } else if (flag == "--names") sizes = names_argument(argv[++i]);
            else if (flag == "--roots") roots = unsigned_number(argv[++i]);
            else throw std::invalid_argument("unknown option");
        }
        if (!have_seed || !numerator || numerator > absent || !denominator || denominator > absent
            || sizes.empty() || roots > 128 || (prefix && sizes.size() != 1)
            || (replay && (!prefix || sizes.back() > 16384)))
            throw std::invalid_argument("invalid or missing input");
        const auto divisor = std::gcd(numerator, denominator);
        numerator /= divisor;
        denominator /= divisor;
        Random rng(seed);
        Growth growth(sizes.back(), prefix, replay);
        double growth_seconds = 0;
        for (auto n : sizes) {
            const auto start = Clock::now();
            while (growth.nodes.size() < n) growth.step(rng, numerator, denominator);
            growth_seconds += elapsed(start);
            if (prefix) prefix_json(growth, replay);
            else snapshot(growth, seed, roots, growth_seconds);
        }
    } catch (const std::exception &error) {
        std::cerr << error.what() << "\nUsage: weighted_accretion --seed UINT64 --weight P[/Q] "
                  << "--names COMMA_SEPARATED_COUNTS [--roots PER_STRATUM] [--prefix [--replay-receipt]]\n";
        return 2;
    }
}
