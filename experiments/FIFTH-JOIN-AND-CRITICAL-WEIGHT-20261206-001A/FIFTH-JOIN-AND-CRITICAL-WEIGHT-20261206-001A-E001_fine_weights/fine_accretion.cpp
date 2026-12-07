// The producer's menus, PRNG and complete co-knotted breadth-first walk are the
// archived implementations. The new entry records all-write peak and bounded summaries.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main unused_archived_command
#include "../../ROUGH-CLOSING-WEIGHTS-20261206-001A/ROUGH-CLOSING-WEIGHTS-20261206-001A-E001_closing_weights/accretion.cpp"
#undef main
#pragma GCC diagnostic pop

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

void fine_snapshot(const Growth &growth, std::uint64_t seed, std::uint64_t peak,
                   std::uint64_t first_peak_write, double growth_seconds) {
    const auto start = Clock::now();
    const auto n = static_cast<Name>(growth.nodes.size());
    RootHeap grown;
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
        if (v >= 3) maybe_root(grown, 2, {mix(seed ^ 0xa4093822299f31d0ULL ^ v), v});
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
    curve_json(graph.shells(seed_names), n, std::min({depth[0],depth[1],depth[2]}));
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
    std::cout << "},\"growth_seconds\":" << growth_seconds << ",\"metric_seconds\":" << elapsed(start) << "}\n";
}

int main(int argc, char **argv) {
    try {
        if (argc<4 || argc>5) throw std::invalid_argument("expected thousandths seed sizes [prefix|replay]");
        const auto w=unsigned_number(argv[1]), seed=unsigned_number(argv[2]);
        const auto sizes=names_argument(argv[3]);
        const std::string_view mode=argc==5?argv[4]:"";
        if (!w || w>100000 || (mode!="" && mode!="prefix" && mode!="replay") ||
            (!mode.empty() && sizes.size()!=1) || (mode=="replay" && sizes.back()>16384))
            throw std::invalid_argument("invalid weight, mode or checkpoint count");
        const auto divisor=std::gcd(w,std::uint64_t(1000));
        const auto numerator=w/divisor, denominator=1000/divisor;
        Random rng(seed);
        Growth growth(sizes.back(),!mode.empty(),mode=="replay");
        std::uint64_t peak=growth.fresh.size(), first_peak_write=growth.knots;
        std::cout << std::setprecision(17);
        for (Name n:sizes) {
            const auto start=Clock::now();
            while (growth.nodes.size()<n) {
                growth.step(rng,numerator,denominator);
                if (growth.fresh.size()>peak) {
                    peak=growth.fresh.size();
                    first_peak_write=growth.knots;
                }
            }
            const auto growth_seconds=elapsed(start);
            if (!mode.empty()) prefix_json(growth,mode=="replay");
            else fine_snapshot(growth,seed,peak,first_peak_write,growth_seconds);
        }
    } catch(const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
