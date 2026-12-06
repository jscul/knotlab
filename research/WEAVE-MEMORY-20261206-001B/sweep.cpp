// Exact bounded comparison of bond distances under a held-pair fresh write.
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <optional>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

using States = std::bitset<128>;
using Mask = std::uint32_t;
using NamePair = std::array<unsigned, 2>;
using Triple = std::array<unsigned, 3>;
using Neighbors = std::array<Mask, 7>;
using Steps = std::array<std::array<unsigned, 7>, 7>;

constexpr unsigned Infinity = 99;

Mask bit(unsigned i) { return Mask{1} << i; }

template <std::size_t N>
Mask support(const std::array<unsigned, N>& names) {
    Mask mask = 0;
    for (unsigned name : names) mask |= bit(name);
    return mask;
}

template <std::size_t N>
void show(std::ostream& out, const std::array<unsigned, N>& names) {
    out << '[';
    for (unsigned i = 0; i < N; ++i) out << (i == 0 ? "" : ",") << names[i];
    out << ']';
}

struct Frame {
    unsigned width;
    std::vector<std::vector<States>> words;

    explicit Frame(unsigned n) : width(n), words(bit(n)) {
        for (Mask axes = 0; axes < bit(width); ++axes) {
            const unsigned arity = std::popcount(axes);
            // Every NAE relation here is closed under simultaneous complement.
            // Keep the representative with first measured value zero.
            words[axes].resize(arity == 0 ? 1 : bit(arity - 1));
            for (unsigned state = 0; state < bit(width); ++state) {
                unsigned word = 0;
                for (Mask remaining = axes; remaining; remaining &= remaining - 1) {
                    word = 2 * word + ((state >> std::countr_zero(remaining)) & 1);
                }
                if (word < words[axes].size()) words[axes][word].set(state);
            }
        }
    }

    States nae(Mask axes) const {
        States result;
        for (unsigned state = 0; state < bit(width); ++state) {
            const Mask values = state & axes;
            if (values != 0 && values != axes) result.set(state);
        }
        return result;
    }

    unsigned half_table(const States& states, Mask axes) const {
        unsigned result = 0;
        for (unsigned word = 0; word < words[axes].size(); ++word) {
            if ((states & words[axes][word]).any()) result |= bit(word);
        }
        return result;
    }

    std::vector<Mask> bonds(const States& states) const {
        if (states.none()) throw std::logic_error("A faithful relation must be nonempty");
        std::vector<bool> full(words.size());
        std::vector<Mask> minimal;
        for (Mask axes = 0; axes < words.size(); ++axes) {
            full[axes] = std::ranges::all_of(words[axes], [&](const States& label) {
                return (states & label).any();
            });
            if (full[axes] || std::popcount(axes) < 3) continue;
            bool parts_full = true;
            for (Mask remaining = axes; remaining; remaining &= remaining - 1) {
                const Mask one_name = bit(std::countr_zero(remaining));
                if (!full[axes ^ one_name]) parts_full = false;
            }
            if (parts_full) minimal.push_back(axes);
        }
        return minimal;
    }
};

struct Pair {
    NamePair names;
    Mask axes;
    Mask donors;
};

std::vector<Triple> triples(unsigned width) {
    std::vector<Triple> result;
    for (unsigned a = 0; a < width; ++a) {
        for (unsigned b = a + 1; b < width; ++b) {
            for (unsigned c = b + 1; c < width; ++c) result.push_back({a, b, c});
        }
    }
    return result;
}

std::vector<Pair> make_pairs(unsigned width, const std::vector<Mask>& laws) {
    std::vector<Pair> result;
    for (unsigned a = 0; a < width; ++a) {
        for (unsigned b = a + 1; b < width; ++b) {
            Pair pair{{a, b}, bit(a) | bit(b), 0};
            for (unsigned i = 0; i < laws.size(); ++i) {
                if ((laws[i] & pair.axes) == pair.axes) pair.donors |= bit(i);
            }
            result.push_back(pair);
        }
    }
    return result;
}

Steps distances(const Neighbors& neighbors, unsigned width) {
    Steps result{};
    for (unsigned source = 0; source < width; ++source) {
        result[source].fill(Infinity);
        Mask visited = 0;
        Mask frontier = bit(source);
        for (unsigned length = 0; frontier; ++length) {
            visited |= frontier;
            Mask next = 0;
            for (Mask remaining = frontier; remaining; remaining &= remaining - 1) {
                const unsigned name = std::countr_zero(remaining);
                result[source][name] = length;
                next |= neighbors[name];
            }
            frontier = next & ~visited;
        }
    }
    return result;
}

unsigned bond_distance(const std::vector<Mask>& bonds, Mask pair) {
    unsigned result = Infinity;
    for (Mask axes : bonds) {
        if ((axes & pair) == pair) result = std::min(result, unsigned(std::popcount(axes) - 1));
    }
    return result;
}

struct ReplayStep {
    unsigned law;
    int payer;

    auto operator<=>(const ReplayStep&) const = default;
};

using Replay = std::vector<ReplayStep>;

// Roster masks of proper subsets are numerically smaller. Reconstruct the
// lexicographically first legal trace from the exact predecessor relation.
Replay smallest_replay(Mask target, const std::vector<Replay>& paths,
                      const std::vector<Mask>& laws, const std::vector<Pair>& pairs) {
    if (std::has_single_bit(target)) return {{unsigned(std::countr_zero(target)), -1}};
    Replay best;
    for (Mask remaining = target; remaining; remaining &= remaining - 1) {
        const unsigned law = std::countr_zero(remaining);
        const Mask predecessor = target ^ bit(law);
        if (paths[predecessor].empty()) continue;
        for (unsigned payer = 0; payer < pairs.size(); ++payer) {
            const Pair& pair = pairs[payer];
            if ((pair.axes & laws[law]) != pair.axes || !(pair.donors & predecessor)) continue;
            Replay candidate = paths[predecessor];
            candidate.push_back({law, int(payer)});
            if (best.empty() || candidate < best) best = std::move(candidate);
        }
    }
    return best;
}

struct Counts {
    unsigned faithful_old = 0;
    unsigned held_writes = 0;
    unsigned faithful_writes = 0;
    unsigned refused_writes = 0;
    unsigned marked = 0;
    unsigned marked_before_below_four = 0;
    unsigned marked_before_unbonded = 0;
    unsigned unbonded_to_finite = 0;
    unsigned eligible = 0;
    unsigned eligible_writes = 0;
    unsigned eligible_rosters = 0;
    unsigned shortened = 0;
    unsigned shortened_writes = 0;
    unsigned shortened_rosters = 0;
    std::map<NamePair, unsigned> transition;
};

struct Case {
    Mask roster;
    unsigned payer;
    unsigned mark;
    unsigned before;
    unsigned after;
    unsigned steps;
    unsigned old_states;
    unsigned new_states;
    std::vector<Mask> old_bonds;
    std::vector<Mask> new_bonds;
    Replay path;
};

auto order(const Case& row) {
    return std::tuple{std::popcount(row.roster), row.roster, row.payer, row.mark};
}

void nominate(std::optional<Case>& best, Mask roster, unsigned payer, unsigned mark,
              unsigned before, unsigned after, unsigned steps, const States& old_states,
              const States& new_states, const std::vector<Mask>& old_bonds,
              const std::vector<Mask>& new_bonds, const Replay& path) {
    if (best && std::tuple{std::popcount(roster), roster, payer, mark} >= order(*best)) return;
    best = Case{roster, payer, mark, before, after, steps,
                unsigned(old_states.count()), unsigned(new_states.count()), old_bonds, new_bonds, path};
}

void show_support(std::ostream& out, Mask axes) {
    out << '[';
    bool first = true;
    for (Mask rest = axes; rest; rest &= rest - 1) {
        out << (first ? "" : ",") << std::countr_zero(rest);
        first = false;
    }
    out << ']';
}

void show_bonds(std::ostream& out, const std::vector<Mask>& bonds, Mask mark) {
    out << '[';
    bool first = true;
    for (Mask axes : bonds) {
        if ((axes & mark) != mark) continue;
        if (!first) out << ',';
        show_support(out, axes);
        first = false;
    }
    out << ']';
}

void show_case(std::ostream& out, const std::optional<Case>& entry,
               const std::vector<Triple>& names, const std::vector<Pair>& pairs) {
    if (!entry) {
        out << "null";
        return;
    }
    const Case& row = *entry;
    const Pair& payer = pairs[row.payer];
    const Pair& mark = pairs[row.mark];
    out << "{\n    \"roster_mask\": " << row.roster << ",\n    \"old_roster\": [";
    for (Mask rest = row.roster; rest; rest &= rest - 1) {
        if (rest != row.roster) out << ',';
        show(out, names[std::countr_zero(rest)]);
    }
    out << "],\n    \"payer\": ";
    show(out, payer.names);
    out << ",\n    \"marked_pair\": ";
    show(out, mark.names);
    out << ",\n    \"before\": " << row.before << ",\n    \"after\": " << row.after
        << ",\n    \"steps_apart\": " << row.steps << ",\n    \"old_states\": " << row.old_states
        << ",\n    \"new_states\": " << row.new_states << ",\n    \"old_bonds_on_pair\": ";
    show_bonds(out, row.old_bonds, mark.axes);
    out << ",\n    \"new_bonds_on_pair\": ";
    show_bonds(out, row.new_bonds, mark.axes);
    out << ",\n    \"old_replay\": [";
    for (unsigned i = 0; i < row.path.size(); ++i) {
        const ReplayStep& step = row.path[i];
        out << (i == 0 ? "" : ",") << "{\"law\":";
        show(out, names[step.law]);
        out << ",\"payer\":";
        if (step.payer < 0) out << "null";
        else show(out, pairs[step.payer].names);
        out << '}';
    }
    out << "]\n  }";
}

void show_counts(std::ostream& out, const char* label, const Counts& c) {
    out << "  \"" << label << "\": {\n"
        << "    \"faithful_old_rosters\": " << c.faithful_old << ",\n"
        << "    \"held_writes\": " << c.held_writes << ",\n"
        << "    \"faithful_writes\": " << c.faithful_writes << ",\n"
        << "    \"refused_writes\": " << c.refused_writes << ",\n"
        << "    \"marked\": " << c.marked << ",\n"
        << "    \"marked_before_below_four\": " << c.marked_before_below_four << ",\n"
        << "    \"marked_before_unbonded\": " << c.marked_before_unbonded << ",\n"
        << "    \"unbonded_to_finite\": " << c.unbonded_to_finite << ",\n"
        << "    \"eligible\": " << c.eligible << ",\n"
        << "    \"eligible_writes\": " << c.eligible_writes << ",\n"
        << "    \"eligible_rosters\": " << c.eligible_rosters << ",\n"
        << "    \"shortened\": " << c.shortened << ",\n"
        << "    \"shortened_writes\": " << c.shortened_writes << ",\n"
        << "    \"shortened_rosters\": " << c.shortened_rosters << ",\n"
        << "    \"transition\": {";
    bool first = true;
    for (const auto& [change, amount] : c.transition) {
        out << (first ? "" : ", ") << '"' << change[0] << "->" << change[1] << "\": " << amount;
        first = false;
    }
    out << "}\n  },\n";
}

void sweep(unsigned width, const std::string& ledger_path) {
    const auto began = std::chrono::steady_clock::now();
    const Frame old(width), grown(width + 1);
    const auto names = triples(width);
    std::vector<Mask> law_axes;
    std::vector<std::uint64_t> law_states;
    for (const Triple& law : names) {
        law_axes.push_back(support(law));
        law_states.push_back(old.nae(law_axes.back()).to_ullong());
    }
    const auto pairs = make_pairs(width, law_axes);
    const Mask total = bit(unsigned(names.size()));
    const Mask ambient = bit(width) - 1;
    const Mask fresh = bit(width);
    std::vector<std::vector<std::array<Mask, 2>>> block(
        pairs.size(), std::vector<std::array<Mask, 2>>(pairs.size()));
    for (unsigned pay = 0; pay < pairs.size(); ++pay) {
        for (unsigned test = 0; test < pairs.size(); ++test) {
            if (pairs[pay].axes & pairs[test].axes) continue;
            for (unsigned side = 0; side < 2; ++side) {
                const Mask required = pairs[test].axes | bit(pairs[pay].names[side]);
                const auto match = std::ranges::find(law_axes, required);
                if (match == law_axes.end()) throw std::logic_error("Missing triple index");
                block[pay][test][side] = bit(unsigned(match - law_axes.begin()));
            }
        }
    }

    std::ofstream ledger;
    if (!ledger_path.empty()) {
        ledger.open(ledger_path);
        if (!ledger) throw std::runtime_error("Cannot open the eligible ledger");
        ledger << "roster_mask,old_knots,payer_a,payer_b,mark_a,mark_b,active_old_names,"
                  "connected_on_written,reachable,before,after,steps_apart,old_states,new_states,"
                  "old_states_hex,new_states_fresh_0_hex,new_states_fresh_1_hex\n";
    }

    std::vector<std::uint64_t> models(total);
    std::vector<Replay> paths(total);
    std::vector<Mask> faithful_rosters;
    std::array<Counts, 5> counts;
    std::optional<Case> shortest, shortest_reachable, shortest_active_reachable;
    std::optional<Case> first_eligible, first_eligible_active_reachable, unbonded_control;
    std::optional<Case> reachable_unbonded_control, reachable_unchanged_control;
    unsigned exact_old_projections = 0;
    unsigned exact_old_step_vectors = 0;
    unsigned predicted_fresh_tables = 0;
    for (Mask roster = 0; roster < total; ++roster) {
        models[roster] = roster == 0
            ? (width == 6 ? ~std::uint64_t{0} : (std::uint64_t{1} << bit(width)) - 1)
            : models[roster & (roster - 1)] & law_states[std::countr_zero(roster)];
        const States pre(models[roster]);
        bool faithful = true;
        for (unsigned law = 0; law < names.size(); ++law) {
            const unsigned expected = roster & bit(law) ? 14 : 15;
            if (old.half_table(pre, law_axes[law]) != expected) {
                faithful = false;
                break;
            }
        }
        if (!faithful) continue;
        paths[roster] = smallest_replay(roster, paths, law_axes, pairs);
        faithful_rosters.push_back(roster);
    }
    std::ranges::sort(faithful_rosters, [](Mask left, Mask right) {
        return std::pair{std::popcount(left), left} < std::pair{std::popcount(right), right};
    });

    bool stop = false;
    for (Mask roster : faithful_rosters) {
        const States pre(models[roster]);
        const bool reachable = !paths[roster].empty();
        Mask active = 0;
        for (Mask rest = roster; rest; rest &= rest - 1) active |= law_axes[std::countr_zero(rest)];
        const bool active_all = active == ambient;
        const auto pre_bonds = old.bonds(pre);
        const States both = pre | (pre << fresh);
        Neighbors neighbors{};
        for (const Pair& pair : pairs) {
            if (!(roster & pair.donors)) continue;
            neighbors[pair.names[0]] |= bit(pair.names[1]);
            neighbors[pair.names[1]] |= bit(pair.names[0]);
        }
        const auto pre_steps = distances(neighbors, width);
        bool connected = active != 0;
        for (Mask rest = active; rest; rest &= rest - 1) {
            const auto root = std::countr_zero(active);
            const auto name = std::countr_zero(rest);
            connected &= pre_steps[root][name] != Infinity;
        }
        if (reachable && !connected) throw std::logic_error("Reachable old roster disconnected");
        const std::array<bool, 5> classes{true, active_all, reachable, active_all && reachable, connected};
        const auto tally = [&counts, &classes](auto change) {
            for (unsigned i = 0; i < counts.size(); ++i) if (classes[i]) change(counts[i]);
        };
        tally([](Counts& c) { ++c.faithful_old; });
        bool roster_eligible = false;
        bool roster_shortens = false;
        for (unsigned pay = 0; pay < pairs.size(); ++pay) {
            const Pair& payer = pairs[pay];
            if (!(roster & payer.donors)) continue;
            tally([](Counts& c) { ++c.held_writes; });
            const States post = both & grown.nae(payer.axes | fresh);
            bool conserved = true;
            for (unsigned state = 0; state < fresh; ++state) {
                if (pre[state] != (post[state] || post[state + fresh])) conserved = false;
            }
            if (!conserved) throw std::logic_error("An old state changed under a fresh write");
            ++exact_old_projections;

            bool legal = true;
            for (unsigned test = 0; test < pairs.size(); ++test) {
                const unsigned required = pay == test ? 14 : 15;
                const auto [left, right] = block[pay][test];
                const bool common_pair = (roster & left) && (roster & right);
                const unsigned predicted = common_pair ? required & ~2U : required;
                const unsigned observed = grown.half_table(post, pairs[test].axes | fresh);
                if (predicted != observed) throw std::logic_error("F gate prediction mismatch");
                ++predicted_fresh_tables;
                legal &= observed == required;
            }
            if (!legal) {
                tally([](Counts& c) { ++c.refused_writes; });
                continue;
            }
            tally([](Counts& c) { ++c.faithful_writes; });
            auto child_neighbors = neighbors;
            child_neighbors[width] = payer.axes;
            for (unsigned name : payer.names) child_neighbors[name] |= fresh;
            const auto post_steps = distances(child_neighbors, width + 1);
            for (const Pair& pair : pairs) {
                const auto [a, b] = pair.names;
                if (pre_steps[a][b] != post_steps[a][b]) throw std::logic_error("Old steps changed");
            }
            ++exact_old_step_vectors;

            const auto post_bonds = grown.bonds(post);
            bool write_eligible = false;
            bool write_shortens = false;
            for (unsigned target = 0; target < pairs.size(); ++target) {
                const Pair& mark = pairs[target];
                if (mark.axes & payer.axes) continue;
                tally([](Counts& c) { ++c.marked; });
                const unsigned before = bond_distance(pre_bonds, mark.axes);
                const auto [a, b] = mark.names;
                const unsigned steps = pre_steps[a][b];
                const unsigned after = bond_distance(post_bonds, mark.axes);
                const auto add = [&](std::optional<Case>& result) {
                    nominate(result, roster, pay, target, before, after, steps, pre, post,
                             pre_bonds, post_bonds, paths[roster]);
                };
                if (before < 4) {
                    tally([](Counts& c) { ++c.marked_before_below_four; });
                    if (reachable && before == 3 && after == 3) add(reachable_unchanged_control);
                    continue;
                }
                if (before == Infinity) {
                    tally([after](Counts& c) {
                        ++c.marked_before_unbonded;
                        c.unbonded_to_finite += after != Infinity;
                    });
                    if (after != Infinity) {
                        add(unbonded_control);
                        if (reachable) add(reachable_unbonded_control);
                    }
                    continue;
                }
                if (after > before || after < 3) throw std::logic_error("Impossible old-pair minimum");
                tally([before, after](Counts& c) { ++c.eligible; ++c.transition[{before, after}]; });
                write_eligible = true;
                add(first_eligible);
                if (active_all && reachable) add(first_eligible_active_reachable);
                if (before > after) {
                    tally([](Counts& c) { ++c.shortened; });
                    write_shortens = true;
                    add(shortest);
                    if (reachable) add(shortest_reachable);
                    if (active_all && reachable) add(shortest_active_reachable);
                    stop = reachable;
                }
                if (ledger.is_open()) {
                    // Bit i represents the full old assignment whose binary
                    // index has value for name j at bit j. Keep fresh values separately.
                    std::uint64_t child_without = 0;
                    std::uint64_t child_with = 0;
                    for (unsigned state = 0; state < fresh; ++state) {
                        if (post[state]) child_without |= std::uint64_t{1} << state;
                        if (post[state + fresh]) child_with |= std::uint64_t{1} << state;
                    }
                    ledger << roster << ',' << std::popcount(roster) << ',' << payer.names[0] << ','
                           << payer.names[1] << ',' << a << ',' << b << ',' << std::popcount(active)
                           << ',' << connected << ',' << reachable << ',' << before << ',' << after
                           << ',' << steps << ',' << pre.count() << ',' << post.count() << ','
                           << std::hex << models[roster] << ',' << child_without << ',' << child_with
                           << std::dec << '\n';
                }
                if (stop) break;
            }
            tally([write_eligible, write_shortens](Counts& c) {
                c.eligible_writes += write_eligible;
                c.shortened_writes += write_shortens;
            });
            roster_eligible |= write_eligible;
            roster_shortens |= write_shortens;
            if (stop) break;
        }
        tally([roster_eligible, roster_shortens](Counts& c) {
            c.eligible_rosters += roster_eligible;
            c.shortened_rosters += roster_shortens;
        });
        if (stop) break;
    }

    if (ledger.is_open() && !ledger) throw std::runtime_error("Failed while writing the eligible ledger");
    const std::chrono::duration<double> elapsed = std::chrono::steady_clock::now() - began;
    std::cout << "{\n  \"declared_old_names\": " << width << ",\n  \"old_rosters_scanned_for_faithfulness\": " << total
              << ",\n  \"all_faithful_old_rosters\": " << faithful_rosters.size()
              << ",\n  \"terminal\": \"" << (stop ? "first_reachable_shortening" : "exact_exhaustion") << '"'
              << ",\n  \"exact_old_projections\": " << exact_old_projections
              << ",\n  \"exact_old_step_vectors\": " << exact_old_step_vectors
              << ",\n  \"predicted_fresh_tables_checked\": " << predicted_fresh_tables << ",\n";
    show_counts(std::cout, "all_labelled", counts[0]);
    show_counts(std::cout, "all_old_names_written", counts[1]);
    show_counts(std::cout, "reachable_from_one_knot", counts[2]);
    show_counts(std::cout, "all_old_names_written_and_reachable", counts[3]);
    show_counts(std::cout, "connected_on_written_old_names", counts[4]);
    for (const auto& [label, item] : std::array{
             std::pair{"smallest_shortening", &shortest},
             std::pair{"smallest_reachable_shortening", &shortest_reachable},
             std::pair{"smallest_active_reachable_shortening", &shortest_active_reachable},
             std::pair{"first_eligible", &first_eligible},
             std::pair{"first_active_reachable_eligible", &first_eligible_active_reachable},
             std::pair{"first_unbonded_to_finite_control", &unbonded_control},
             std::pair{"first_reachable_unbonded_to_finite_control", &reachable_unbonded_control},
             std::pair{"first_reachable_distance_three_unchanged_control", &reachable_unchanged_control}}) {
        std::cout << "  \"" << label << "\": ";
        show_case(std::cout, *item, names, pairs);
        std::cout << ",\n";
    }
    std::cout << "  \"seconds\": " << elapsed.count() << "\n}\n";
}

int main(int argc, char** argv) {
    try {
        if (argc < 2 || argc > 3) throw std::invalid_argument("usage: sweep OLD_WIDTH [ELIGIBLE_CSV]");
        const std::string requested_width = argv[1];
        if (requested_width != "5" && requested_width != "6") {
            throw std::invalid_argument("Calibrate width five; measure width six");
        }
        const unsigned width = requested_width == "5" ? 5 : 6;
        sweep(width, argc == 3 ? argv[2] : "");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
