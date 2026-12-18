// WEAVE-ROOTS-20261218-001: the archived accretion kernel, included unchanged, with
// added measurement only.  The growth loop, rational reduction, PRNG, seed knot and
// the registered fields (seed set, two hash-ranked grown names, deepest name) are
// those of fine_accretion.cpp (FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A-E001).
// Added: roots in fixed birth-index epochs, the three seed names singly, the
// selvage length at every birth, and per-ball birth spans.  Growth consumes no
// measurement draws.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main unused_archived_command
#include "../../../experiments/ROUGH-CLOSING-WEIGHTS-20261206-001A/ROUGH-CLOSING-WEIGHTS-20261206-001A-E001_closing_weights/accretion.cpp"
#undef main
#pragma GCC diagnostic pop
#include <bit>

// ---- verbatim from fine_accretion.cpp (measurement output of the registered fields) ----
void counts_json(const std::map<Name, std::uint64_t> &counts) {
    std::cout << '{';
    bool first = true;
    for (auto [count, tally] : counts) {
        if (!first) std::cout << ',';
        std::cout << '"' << count << "\":" << tally;
        first = false;
    }
    std::cout << '}';
}

void curve_json(const std::vector<Name> &shell, Name n, Name clearance) {
    std::array<unsigned, 10> percentages{1, 5, 10, 25, 50, 75, 90, 95, 99, 100};
    std::array<Name, 10> quantiles{};
    std::uint64_t cumulative = 0;
    std::size_t next = 0;
    std::cout << "{\"eccentricity\":" << shell.size() - 1
              << ",\"clearance\":" << clearance << ",\"counts\":{";
    for (std::size_t r = 0; r < shell.size(); ++r) {
        cumulative += shell[r];
        while (next < percentages.size() && 100 * cumulative >= std::uint64_t(n) * percentages[next])
            quantiles[next++] = r;
        if (r <= 16 || (r & (r - 1)) == 0 || r + 1 == shell.size()) {
            if (r) std::cout << ',';
            std::cout << '"' << r << "\":" << cumulative;
        }
    }
    assert(next == percentages.size() && cumulative == n);
    std::cout << "},\"radii_at_percent\":";
    array_json(quantiles);
    std::cout << '}';
}
// ---- end of verbatim part ----

// Fixed birth-index epochs [lo, hi); eight roots per epoch by a new fixed hash rank.
constexpr std::array<Name, 8> epoch_edges{3, 64, 512, 4096, 32768, 262144, 2097152, 16777216};
constexpr std::size_t epochs = epoch_edges.size() - 1;
constexpr std::size_t per_epoch = 8;
constexpr std::uint64_t age_salt = 0x6a09e667f3bcc908ULL;  // first SHA-512 IV word, low bit cleared
constexpr Name truncate_radius = 512;
// Late roots (born at or after 2^20 names) whose selvage length at birth was short or long.
constexpr Name late_from = 1048576, narrow_below = 128, wide_from = 2048;
constexpr std::uint64_t narrow_salt = 0xbb67ae8584caa73aULL, wide_salt = 0x3c6ef372fe94f82aULL;  // SHA-512 IV words 2, 3 (low bit cleared)

// Breadth-first search to a fixed radius directly over the kernel's neighbour lists.
class Truncated {
public:
    explicit Truncated(Name n) : stamp_(n, 0) {}

    struct Ball {
        std::vector<Name> shells;      // count at each exact distance 0..R (or to exhaustion)
        bool exhausted = false;        // the whole roster lies within the last shell
        std::vector<Name> min_birth;   // smallest name index within each dyadic radius
        std::vector<Name> max_birth;   // largest name index within each dyadic radius
        std::vector<Name> min_selvage; // smallest selvage-length-at-birth within each dyadic radius
        std::vector<Name> median_selvage; // median (upper) selvage-length-at-birth within each dyadic radius
        std::vector<Name> min_from_seed;  // least step count from the seed set within each dyadic radius
        std::vector<Name> max_from_seed;  // largest step count from the seed set within each dyadic radius
        std::vector<Name> own_shell;      // names at the root's own seed step count within each dyadic radius
    };

    Ball run(const Growth &growth, std::span<const Name> roots, const std::vector<Name> &born_selvage,
             const std::vector<Name> &from_seed, Name radius) {
        ++tick_;
        Ball ball;
        queue_.assign(roots.begin(), roots.end());
        for (Name v : roots) stamp_[v] = tick_;
        ball.shells.push_back(static_cast<Name>(roots.size()));
        Name lo = absent, hi = 0, low_selvage = absent, near = absent, far = 0, own = 0;
        const Name level = from_seed[roots[0]];
        values_.clear();
        auto visit = [&](Name v) {
            lo = std::min(lo, v); hi = std::max(hi, v); low_selvage = std::min(low_selvage, born_selvage[v]);
            values_.push_back(born_selvage[v]);
            near = std::min(near, from_seed[v]); far = std::max(far, from_seed[v]);
            own += from_seed[v] == level;
        };
        for (Name v : roots) visit(v);
        auto record = [&](Name r) {
            if ((r & (r - 1)) == 0 || r == 0) {
                ball.min_birth.push_back(lo); ball.max_birth.push_back(hi); ball.min_selvage.push_back(low_selvage);
                auto middle = values_.begin() + values_.size() / 2;
                std::nth_element(values_.begin(), middle, values_.end());
                ball.median_selvage.push_back(*middle);
                ball.min_from_seed.push_back(near); ball.max_from_seed.push_back(far); ball.own_shell.push_back(own);
            }
        };
        record(0);
        std::size_t begin = 0;
        for (Name r = 1; r <= radius; ++r) {
            const std::size_t end = queue_.size();
            if (begin == end) break;
            Name found = 0;
            for (std::size_t i = begin; i < end; ++i) {
                for (Name w : growth.nodes[queue_[i]].neighbors) {
                    if (stamp_[w] == tick_) continue;
                    stamp_[w] = tick_;
                    queue_.push_back(w);
                    ++found;
                    visit(w);
                }
            }
            begin = end;
            if (!found) break;
            ball.shells.push_back(found);
            record(r);
        }
        ball.exhausted = queue_.size() == growth.nodes.size();
        return ball;
    }

private:
    std::vector<std::uint32_t> stamp_;
    std::uint32_t tick_ = 0;
    std::vector<Name> queue_;
    std::vector<Name> values_;
};

void ball_json(const Truncated::Ball &ball, const std::vector<std::uint64_t> &seed_prefix) {
    std::uint64_t cumulative = 0;
    std::cout << "{\"exhausted\":" << (ball.exhausted ? "true" : "false")
              << ",\"reached\":" << ball.shells.size() - 1 << ",\"counts\":{";
    for (std::size_t r = 0; r < ball.shells.size(); ++r) {
        cumulative += ball.shells[r];
        if (r <= 16 || (r & (r - 1)) == 0 || r + 1 == ball.shells.size()) {
            if (r) std::cout << ',';
            std::cout << '"' << r << "\":" << cumulative;
        }
    }
    std::cout << "},\"min_birth\":";
    array_json(ball.min_birth);
    std::cout << ",\"max_birth\":";
    array_json(ball.max_birth);
    std::cout << ",\"min_selvage_at_birth\":";
    array_json(ball.min_selvage);
    std::cout << ",\"median_selvage_at_birth\":";
    array_json(ball.median_selvage);
    std::cout << ",\"min_from_seed\":";
    array_json(ball.min_from_seed);
    std::cout << ",\"max_from_seed\":";
    array_json(ball.max_from_seed);
    std::cout << ",\"own_shell\":";
    array_json(ball.own_shell);
    // mean seed shell size over the seed step counts the ball spans (prefix sums of the seed shells)
    std::cout << ",\"mean_seed_shell\":[";
    for (std::size_t k = 0; k < ball.min_from_seed.size(); ++k) {
        const auto a = ball.min_from_seed[k], b = ball.max_from_seed[k];
        if (k) std::cout << ',';
        std::cout << static_cast<double>(seed_prefix[b + 1] - seed_prefix[a]) / static_cast<double>(b - a + 1);
    }
    std::cout << "]}";
}

void roots_snapshot(const Growth &growth, std::uint64_t seed, std::uint64_t peak,
                    std::uint64_t first_peak_write, double growth_seconds,
                    const std::vector<Name> &born_selvage, Truncated &truncated, bool last,
                    const std::array<std::uint64_t, 33> &bin_writes, const std::array<double, 33> &bin_rho,
                    const std::array<double, 33> &bin_mu) {
    const auto start = Clock::now();
    const auto n = static_cast<Name>(growth.nodes.size());
    // ---- registered part: identical computation and output order to fine_snapshot ----
    RootHeap grown;
    std::array<RootHeap, epochs> aged;
    RootHeap narrow, wide;
    std::vector<Name> boundary;
    boundary.reserve(growth.fresh.size());
    std::map<Name,std::uint64_t> closed, open;
    std::uint64_t neighbors = 0;
    for (Name v = 0; v < n; ++v) {
        const auto &node = growth.nodes[v];
        neighbors += node.neighbors.size();
        if (node.counts_singly == 2) {
            boundary.push_back(v);
            ++open[node.incident];
        } else {
            assert(node.counts_singly == 0 && node.incident >= 4 && !(node.incident & 1));
            ++closed[node.incident];
        }
        if (v >= 3) {
            maybe_root(grown, 2, {mix(seed ^ 0xa4093822299f31d0ULL ^ v), v});
            const auto e = static_cast<std::size_t>(std::ranges::upper_bound(epoch_edges, v) - epoch_edges.begin()) - 1;
            assert(e < epochs);
            maybe_root(aged[e], per_epoch, {mix(seed ^ age_salt ^ v), v});
            if (v >= late_from && born_selvage[v] < narrow_below) maybe_root(narrow, per_epoch, {mix(seed ^ narrow_salt ^ v), v});
            if (v >= late_from && born_selvage[v] >= wide_from) maybe_root(wide, per_epoch, {mix(seed ^ wide_salt ^ v), v});
        }
    }
    assert(boundary.size() == growth.fresh.size() && growth.close.size() <= boundary.size());
    assert(neighbors % 2 == 0 && n + growth.knots == neighbors/2 + 1);
    BreadthFirst graph(growth);
    auto boundary_shells = graph.shells(boundary);
    const auto depth = graph.distances;
    RankedName deepest{std::numeric_limits<std::uint64_t>::max(), absent};
    for (Name v=0; v<n; ++v) {
        if (depth[v]+1 == boundary_shells.size())
            deepest=std::min(deepest, RankedName{mix(seed ^ 0x082efa98ec4e6c89ULL ^ v), v});
    }
    std::cout << "{\"names\":" << n << ",\"knots\":" << growth.knots
              << ",\"pairs\":" << neighbors/2 << ",\"selvage\":" << boundary.size()
              << ",\"peak_selvage\":" << peak << ",\"first_peak_write\":" << first_peak_write
              << ",\"old_offers\":" << growth.close.size() << ",\"expected_old_sum\":" << growth.expected_old_sum
              << ",\"write_hash\":" << growth.write_hash << ",\"parent_route_max\":" << growth.parent_route_max
              << ",\"closed_incident\":";
    counts_json(closed);
    std::cout << ",\"selvage_incident\":";
    counts_json(open);
    std::cout << ",\"depth_from_selvage\":";
    curve_json(boundary_shells,n,0);
    const std::array<Name,3> seed_names{0,1,2};
    std::cout << ",\"seed_set\":";
    const auto seed_shells = graph.shells(seed_names);
    curve_json(seed_shells, n, std::min({depth[0],depth[1],depth[2]}));
    std::vector<std::uint64_t> seed_prefix{0};
    for (Name c : seed_shells) seed_prefix.push_back(seed_prefix.back() + c);
    const auto from_seed = graph.distances;   // added: steps from the seed set, read for the added roots
    const auto grown_names = selected_names(grown);
    std::cout << ",\"grown_names\":";
    array_json(grown_names);
    std::cout << ",\"deepest_name\":" << deepest.second << ",\"root_curves\":{";
    auto roots = grown_names;
    if (std::ranges::find(roots, deepest.second) == roots.end()) roots.push_back(deepest.second);
    bool first = true;
    for (Name v : roots) {
        if (!first) std::cout << ',';
        std::cout << '"' << v << "\":";
        curve_json(graph.shells(std::array{v}),n,depth[v]);
        first=false;
    }
    std::cout << '}';
    // ---- added part ----
    auto root_json = [&](Name v) {
        std::cout << "{\"name\":" << v << ",\"clearance\":" << depth[v] << ",\"from_seed\":" << from_seed[v]
                  << ",\"incident\":" << growth.nodes[v].incident << ",\"selvage_at_birth\":" << born_selvage[v]
                  << ",\"ball\":";
        ball_json(truncated.run(growth, std::array{v}, born_selvage, from_seed, truncate_radius), seed_prefix);
        std::cout << '}';
    };
    std::cout << ",\"seed_single\":[";
    for (Name v = 0; v < 3; ++v) {
        if (v) std::cout << ',';
        root_json(v);
    }
    std::cout << "],\"seed_set_ball\":";
    ball_json(truncated.run(growth, seed_names, born_selvage, from_seed, truncate_radius), seed_prefix);
    std::cout << ",\"grown_balls\":[";
    first = true;
    for (Name v : roots) {
        if (!first) std::cout << ',';
        root_json(v);
        first = false;
    }
    std::cout << "],\"epochs\":[";
    for (std::size_t e = 0; e < epochs; ++e) {
        if (e) std::cout << ',';
        const auto names = selected_names(aged[e]);
        std::cout << "{\"lo\":" << epoch_edges[e] << ",\"hi\":" << epoch_edges[e + 1] << ",\"roots\":[";
        bool any = false;
        for (Name v : names) {
            if (any) std::cout << ',';
            root_json(v);
            any = true;
        }
        std::cout << "]}";
    }
    std::cout << ']';
    for (auto [label, heap] : {std::pair{"late_narrow", &narrow}, std::pair{"late_wide", &wide}}) {
        std::cout << ",\"" << label << "\":[";
        bool any = false;
        for (Name v : selected_names(*heap)) {
            if (any) std::cout << ',';
            root_json(v);
            any = true;
        }
        std::cout << ']';
    }
    if (last) {
        std::cout << ",\"seed_shells\":";
        array_json(seed_shells);
    }
    {   // seed step counts of the selvage names: least, quartiles, largest
        std::vector<Name> levels;
        levels.reserve(boundary.size());
        for (Name v : boundary) levels.push_back(from_seed[v]);
        std::ranges::sort(levels);
        const auto q = [&](std::size_t k) { return levels[std::min(levels.size() - 1, k * levels.size() / 4)]; };
        std::cout << ",\"selvage_from_seed\":[" << levels.front() << ',' << q(1) << ',' << q(2) << ',' << q(3)
                  << ',' << levels.back() << ']';
    }
    // writes binned by floor(log2 L) before each write: count, summed C/L and summed conditional selvage change
    std::cout << ",\"drift_bins\":{\"writes\":";
    array_json(bin_writes);
    std::cout << ",\"rho_sum\":";
    array_json(bin_rho);
    std::cout << ",\"mu_sum\":";
    array_json(bin_mu);
    std::cout << '}';
    if (last) {
        // The selvage length at every 4096th birth and the least value in each block of 4096 births.
        std::vector<Name> at, low;
        for (std::size_t b = 0; b < born_selvage.size(); b += 4096) {
            at.push_back(born_selvage[b]);
            Name m = absent;
            for (std::size_t i = b; i < std::min(born_selvage.size(), b + 4096); ++i) m = std::min(m, born_selvage[i]);
            low.push_back(m);
        }
        std::cout << ",\"selvage_trajectory_every_4096\":";
        array_json(at);
        std::cout << ",\"selvage_block_minimum_4096\":";
        array_json(low);
    }
    std::cout << ",\"growth_seconds\":" << growth_seconds << ",\"metric_seconds\":" << elapsed(start) << "}\n";
    std::cout.flush();
}

int main(int argc, char **argv) {
    try {
        if (argc != 4) throw std::invalid_argument("expected thousandths seed sizes");
        const auto w=unsigned_number(argv[1]), seed=unsigned_number(argv[2]);
        const auto sizes=names_argument(argv[3]);
        if (!w || w>100000 || sizes.back() > epoch_edges.back())
            throw std::invalid_argument("invalid weight or checkpoint count");
        const auto divisor=std::gcd(w,std::uint64_t(1000));
        const auto numerator=w/divisor, denominator=1000/divisor;
        Random rng(seed);
        Growth growth(sizes.back(),false,false);
        std::uint64_t peak=growth.fresh.size(), first_peak_write=growth.knots;
        // Added measurement: selvage length right after the write that gave each name.
        std::vector<Name> born_selvage(3, static_cast<Name>(growth.fresh.size()));
        born_selvage.reserve(sizes.back());
        Truncated truncated(sizes.back());
        std::array<std::uint64_t, 33> bin_writes{};
        std::array<double, 33> bin_rho{}, bin_mu{};
        std::cout << std::setprecision(17);
        for (Name n:sizes) {
            const auto start=Clock::now();
            while (growth.nodes.size()<n) {
                const auto before = growth.nodes.size();
                {   // added measurement before the write; reads the menu sizes only
                    const auto L = growth.fresh.size(), C = growth.close.size();
                    const auto b = static_cast<std::size_t>(std::bit_width(L) - 1);
                    ++bin_writes[b];
                    bin_rho[b] += static_cast<double>(C) / static_cast<double>(L);
                    const double fresh = static_cast<double>(denominator) * L, old = static_cast<double>(numerator) * C;
                    bin_mu[b] += (fresh - old) / (fresh + old);
                }
                growth.step(rng,numerator,denominator);
                if (growth.nodes.size() != before) born_selvage.push_back(static_cast<Name>(growth.fresh.size()));
                if (growth.fresh.size()>peak) {
                    peak=growth.fresh.size();
                    first_peak_write=growth.knots;
                }
            }
            assert(born_selvage.size() == growth.nodes.size());
            const auto growth_seconds=elapsed(start);
            roots_snapshot(growth,seed,peak,first_peak_write,growth_seconds,born_selvage,truncated,n==sizes.back(),
                           bin_writes,bin_rho,bin_mu);
        }
    } catch(const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
