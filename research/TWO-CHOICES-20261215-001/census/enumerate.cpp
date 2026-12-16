#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <utility>
#include <vector>

using Pair = std::pair<int, int>;
using Tape = std::vector<Pair>;
constexpr std::array<int, 4> triples{7, 11, 13, 14};

struct Tensor {
    std::vector<int> sizes, stride;
    std::vector<unsigned char> missing;
    explicit Tensor(std::vector<int> sizes) : sizes(std::move(sizes)) {
        int entries = 1;
        for (int size : this->sizes) {
            assert(size >= 0);
            stride.push_back(entries);
            entries *= size + 1;
        }
        missing.resize(entries);
    }
    bool nonempty() const {
        return std::find(missing.begin(), missing.end(), 1) != missing.end();
    }
    bool operator<(const Tensor& other) const {
        if (sizes != other.sizes) return sizes < other.sizes;
        return missing < other.missing;
    }
};

Tensor seed() {
    Tensor out({8});
    for (int w : {2, 4, 6}) out.missing[w] = true;
    return out;
}

// Fix the weights of all unmarked slots and name witnesses by a single
// representative per count tuple. The marks can share an issuer.
template <typename Function>
void scan_exterior(const Tensor& before, const std::vector<int>& marks, Function inspect) {
    auto residual = before.sizes;
    for (int mark : marks) {
        assert(residual[mark] > 0);
        --residual[mark];
    }
    std::vector<int> weights(residual.size(), 0);
    int before_index = 0, residual_index = 0;
    for (;;) {
        if (!inspect(before_index, residual_index++)) return;
        int i = 0;
        for (; i < int(weights.size()); ++i) {
            if (weights[i] < residual[i]) {
                ++weights[i];
                before_index += before.stride[i];
                break;
            }
            weights[i] = 0;
            before_index -= residual[i] * before.stride[i];
        }
        if (i == int(weights.size())) return;
    }
}

std::array<int, 4> offsets(const Tensor& state, Pair pair) {
    auto [i, j] = pair;
    return {0, state.stride[j], state.stride[i], state.stride[i] + state.stride[j]};
}

int multiplicity(const std::vector<int>& free, Pair pair) {
    auto [i, j] = pair;
    return i == j ? free[i] * (free[i] - 1) / 2 : free[i] * free[j];
}

bool primitive_admits(int total) {
    return total % 2 || total == 0 || total == 8;
}

Tensor pay(const Tensor& before, Pair pair) {
    auto sizes = before.sizes;
    --sizes[pair.first];
    --sizes[pair.second];
    sizes.push_back(6);
    Tensor after(sizes);
    const auto fill = offsets(before, pair);
    scan_exterior(before, {pair.first, pair.second}, [&](int base, int shorter) {
        for (int w = 0; w <= 6; ++w) {
            bool possible = false;
            for (int bits = 0; bits < 4; ++bits) {
                const int total = w + (bits & 1) + (bits >> 1);
                possible |= !before.missing[base + fill[bits]] && primitive_admits(total);
            }
            after.missing[shorter + w * after.stride.back()] = !possible;
        }
        return true;
    });
    return after;
}

struct Menu {
    std::vector<int> degrees;
    std::vector<Pair> legal;
    int eligible = 0;

    explicit Menu(const Tensor& table) : degrees(table.sizes.size(), 0) {
        const int n = int(table.sizes.size());
        int aliases = 0;
        for (int i = 0; i < n; ++i) {
            for (int j = i; j < n; ++j) {
                Pair pair{i, j};
                const int count = multiplicity(table.sizes, pair);
                if (!count) continue;
                auto fill = offsets(table, pair);
                bool supported = false;
                scan_exterior(table, {i, j}, [&](int base, int) {
                    const auto* word = &table.missing[base];
                    supported = (word[fill[0]] && word[fill[3]]) ||
                                (word[fill[1]] && word[fill[2]]);
                    return !supported;
                });
                if (!supported) continue;
                legal.push_back(pair);
                aliases += count;
                degrees[i] += table.sizes[j] - (i == j);
                if (i != j) degrees[j] += table.sizes[i];
            }
        }
        int orientation_count = 0;
        for (int i = 0; i < n; ++i) {
            if (degrees[i]) eligible += table.sizes[i];
            orientation_count += degrees[i] * table.sizes[i];
        }
        assert(orientation_count == 2 * aliases);
    }
    bool has(Pair pair) const {
        return std::binary_search(legal.begin(), legal.end(), pair);
    }
    Pair price(Pair pair) const {
        if (!has(pair)) return {0, 1};
        auto [i, j] = pair;
        int a = degrees[i], b = degrees[j];
        return {a + b, eligible * a * b};
    }
};

struct Sections {
    unsigned masks = 0;
    unsigned sectors = 0;  // Bit 2*q_parity + p_parity.
    bool q_odd_before = false, p_odd_before = false;
    bool some_three() const {
        for (int m : triples) if (masks & (1u << m)) return true;
        return false;
    }
    bool full() const { return masks & (1u << 15); }
    bool every_three() const {
        if (full()) return true;
        for (int m : triples) if (!(masks & (1u << m))) return false;
        return true;
    }
    bool raw() const { return every_three() && !full(); }
    bool q_single() const { return sectors & 0b1100; }
    bool p_single() const { return sectors & 0b1010; }
};

Sections sections(const Tensor& state, Pair q, Pair p) {
    Sections out;
    auto q_fill = offsets(state, q);
    auto p_fill = offsets(state, p);
    scan_exterior(state, {q.first, q.second, p.first, p.second}, [&](int base, int) {
        std::array<unsigned, 4> for_q{};
        for (int q_bits = 0; q_bits < 4; ++q_bits) {
            for (int p_bits = 0; p_bits < 4; ++p_bits) {
                if (state.missing[base + q_fill[q_bits] + p_fill[p_bits]])
                    for_q[q_bits] |= 1u << p_bits;
            }
        }
        // Keep the four missing words at a single complete exterior.
        const unsigned mask = (for_q[0] & 1u) | ((for_q[0] & 8u) >> 2)
                            | ((for_q[3] & 1u) << 2) | (for_q[3] & 8u);
        out.masks |= 1u << mask;
        auto even_q = for_q[1] & for_q[2];
        auto odd_q = for_q[0] & for_q[3];
        out.q_odd_before |= bool(odd_q);
        for (unsigned one_q : for_q) out.p_odd_before |= (one_q & 9u) == 9u;
        if ((even_q & 6u) == 6u) out.sectors |= 1u;
        if ((even_q & 9u) == 9u) out.sectors |= 2u;
        if ((odd_q & 6u) == 6u) out.sectors |= 4u;
        if ((odd_q & 9u) == 9u) out.sectors |= 8u;
        return true;
    });
    assert(out.full() == bool(out.sectors & 8u));
    return out;
}

struct Names {
    std::vector<std::vector<int>> groups;
    explicit Names(int start = 8) : groups(1) {
        for (int n = 1; n <= start; ++n) groups[0].push_back(n);
    }
    Pair roles(Pair name) const {
        int a = -1, b = -1;
        for (int k = 0; k < int(groups.size()); ++k) {
            for (int n : groups[k]) {
                if (n == name.first) a = k;
                if (n == name.second) b = k;
            }
        }
        assert(a >= 0 && b >= 0 && name.first != name.second);
        return std::minmax(a, b);
    }
    Pair representative(Pair roles) const {
        return {groups[roles.first][0], groups[roles.second][roles.first == roles.second]};
    }
    void spend(Pair names, int first) {
        for (auto& group : groups) {
            std::erase(group, names.first);
            std::erase(group, names.second);
        }
        groups.push_back({first, first + 1, first + 2, first + 3, first + 4, first + 5});
    }
};

struct Witness {
    Names names;
    Tape tape;
};

struct Reached {
    Tensor state;
    Witness witness;
};

void show(std::ostream& out, Pair pair) {
    out << ' ' << pair.first << ' ' << pair.second;
}

struct Draw {
    Menu after;
    Pair price;
};

struct Placement {
    Pair q, p;
    int slots;
    Sections geometry;
    Pair q_price, p_price;
    bool q_legal() const { return q_price.first != 0; }
    bool legal() const { return p_price.first != 0; }
};

struct LocalTrial {
    bool first_three, fourth;
};

LocalTrial literal_trial(int entrance) {
    Tensor state({6});
    for (int w = 1; w <= 5; ++w) state.missing[w] = w % 2 == entrance;
    Names labels(6);
    Tape test{{1, 2}, {3, 4}, {5, 7}, {6, 13}};
    for (int k = 0; k < 4; ++k) {
        Pair names = test[k];
        Pair payer = labels.roles(names);
        Menu menu(state);
        state = pay(state, payer);
        assert(menu.has(payer) == state.nonempty());
        if (!state.nonempty()) return {k == 3, false};
        labels.spend(names, 7 + 6 * k);
    }
    return {true, true};
}

unsigned parity_sectors(const Tensor& state) {
    int q = int(state.sizes.size()) - 2, p = q + 1;
    unsigned sectors = 0;
    for (int exterior = 0; exterior < state.stride[q]; ++exterior) {
        for (int wq = 0; wq <= 6; ++wq) {
            for (int wp = 0; wp <= 6; ++wp) {
                const int tq = wq % 2, tp = wp % 2;
                const int base = exterior + wq * state.stride[q] + wp * state.stride[p];
                const int representative = exterior + (2 - tq) * state.stride[q]
                                         + (2 - tp) * state.stride[p];
                const bool mixed = wq > 0 && wq < 6 && wp > 0 && wp < 6;
                assert(bool(state.missing[base]) == (mixed && state.missing[representative]));
                if (state.missing[base]) sectors |= 1u << (2 * tq + tp);
            }
        }
    }
    return sectors;
}

void direct_case(std::string label, const Tensor& state, const Names& names, Pair q, Pair p,
                 bool result) {
    Pair q_role = names.roles(q), p_role = names.roles(p);
    auto seq = sections(state, q_role, p_role);
    assert(seq.full() == result);
    const unsigned expected_triples = (1u << 7) | (1u << 14);
    if (label == "one-companion")
        assert(seq.masks == (expected_triples | 1u) && !seq.raw() && seq.q_single() && seq.p_single());
    const int q_first = 9 + 6 * (int(names.groups.size()) - 1);
    Tensor after_q = pay(state, q_role);
    auto after_a = names;
    after_a.spend(q, q_first);
    assert(after_a.roles(p) == p_role);
    Tensor after_b = pay(after_q, p_role);
    assert(after_b.nonempty() == bool(seq.sectors) && parity_sectors(after_b) == seq.sectors);
    std::cout << "control " << label;
    show(std::cout, q);
    show(std::cout, p);
    std::cout << ' ' << seq.masks << ' ' << seq.sectors
              << ' ' << seq.q_odd_before << ' ' << seq.p_odd_before;
    show(std::cout, Menu(state).price(q_role));
    show(std::cout, Menu(after_q).price(p_role));
    // C block 51,57,63,69 and U block 75,81,87,93 for the registered
    // named case. The first three local steps work for either entrance.
    std::cout << ' ' << q_first + 11 << ' ' << q_first + 42 << '\n';
}

void show_raw(std::string label, const Tensor& state, const Witness& witness,
              const Placement& option, const std::map<Pair, Pair>& rivals) {
    auto fixed_p = witness.names.representative(option.p);
    auto non_p = witness.names;
    for (auto& group : non_p.groups) {
        std::erase(group, fixed_p.first);
        std::erase(group, fixed_p.second);
    }
    auto q = non_p.representative(option.q);
    direct_case(label, state, witness.names, q, fixed_p, false);
    auto rival = rivals.find(option.p);
    Pair alternative{0, 0};
    if (rival != rivals.end()) {
        alternative = non_p.representative(rival->second);
        direct_case(label + "-rival", state, witness.names, alternative, fixed_p, true);
    }
    std::cout << "raw-example " << label;
    for (Pair prior : witness.tape) show(std::cout, prior);
    show(std::cout, q);
    show(std::cout, fixed_p);
    show(std::cout, alternative);
    std::cout << '\n';
}

void controls() {
    Sections abstract;
    for (int mask : triples) abstract.masks |= 1u << mask;
    assert(abstract.raw());
    abstract.masks ^= 1u << 11;
    assert(!abstract.every_three() && !abstract.full());
    abstract.masks |= 1u << 15;
    assert(abstract.every_three() && abstract.full() && !abstract.raw());
    assert(literal_trial(0).first_three && !literal_trial(0).fourth);
    assert(literal_trial(1).first_three && literal_trial(1).fourth);

    Tensor state = seed();
    Names names;
    Tape tape{{1, 2}, {3, 9}, {4, 10}, {5, 19}, {11, 22}};
    for (int k = 0; k < int(tape.size()); ++k) {
        auto roles = names.roles(tape[k]);
        auto price = Menu(state).price(roles);
        assert(price.first);
        std::cout << "opening";
        show(std::cout, tape[k]);
        show(std::cout, price);
        std::cout << '\n';
        state = pay(state, roles);
        names.spend(tape[k], 9 + 6 * k);
    }
    direct_case("one-companion", state, names, {15, 16}, {17, 18}, false);
    direct_case("same-second-rival", state, names, {21, 23}, {17, 18}, true);
}

void census(int last_cut) {
    std::vector<Reached> current{{seed(), {Names(), {}}}};
    for (int cut = 0; cut <= last_cut; ++cut) {
        std::cout << "cut " << cut << ' ' << current.size() << '\n';
        std::map<Tensor, int> index;
        std::vector<Reached> next;
        std::array<bool, 5> witnessed{};
        for (int id = 0; id < int(current.size()); ++id) {
            const auto& [state, witness] = current[id];
            const auto& sizes = state.sizes;
            const Menu menu(state);
            const int n = int(sizes.size());
            std::cout << "state " << id << ' ' << menu.eligible << '\n';
            std::map<Pair, Draw> after_q;
            for (Pair q : menu.legal) {
                Tensor child = pay(state, q);
                assert(child.nonempty());
                Pair q_price = menu.price(q);
                after_q.emplace(q, Draw{Menu(child), q_price});
                const auto& next_menu = after_q.at(q).after;
                const int q_slots = multiplicity(sizes, q);
                if (!next_menu.eligible) {
                    std::cout << "second-stop " << q_slots;
                    show(std::cout, q_price);
                    std::cout << '\n';
                }
                for (Pair follow : next_menu.legal) {
                    if (follow.second != n) continue;
                    const int fresh = 1 + (follow.first == n);
                    std::cout << "fresh " << fresh << ' ' << q_slots;
                    show(std::cout, q_price);
                    std::cout << ' ' << multiplicity(child.sizes, follow);
                    show(std::cout, next_menu.price(follow));
                    std::cout << '\n';
                }
                if (cut == last_cut) continue;
                auto [position, fresh] = index.try_emplace(child, int(next.size()));
                if (fresh) {
                    auto route = witness;
                    Pair q_names = route.names.representative(q);
                    route.tape.push_back(q_names);
                    route.names.spend(q_names, 9 + 6 * cut);
                    next.push_back({std::move(child), std::move(route)});
                }
                std::cout << "edge " << position->second << ' ' << multiplicity(sizes, q);
                show(std::cout, q_price);
                std::cout << '\n';
            }
            std::map<Pair, Pair> rivals;
            std::vector<Placement> choices;
            for (int a = 0; a < n; ++a) {
                for (int b = a; b < n; ++b) {
                    Pair q{a, b};
                    if (!multiplicity(sizes, q)) continue;
                    auto available = sizes;
                    --available[a];
                    --available[b];
                    auto first = after_q.find(q);
                    for (int c = 0; c < n; ++c) {
                        for (int d = c; d < n; ++d) {
                            Pair p{c, d};
                            int slots = multiplicity(sizes, q) * multiplicity(available, p);
                            if (!slots) continue;
                            auto sec = sections(state, q, p);
                            Pair q_price{0, 1}, p_price{0, 1};
                            if (first != after_q.end()) {
                                q_price = first->second.price;
                                p_price = first->second.after.price(p);
                            }
                            assert(bool(sec.sectors) == bool(p_price.first));
                            if (sec.full()) rivals.try_emplace(p, q);
                            choices.push_back({q, p, slots, sec, q_price, p_price});
                        }
                    }
                }
            }
            for (const auto& option : choices) {
                auto rival = rivals.find(option.p);
                const bool has_rival = rival != rivals.end();
                const auto& sec = option.geometry;
                std::cout << "place " << option.slots << ' ' << sec.masks << ' ' << sec.sectors
                          << ' ' << sec.q_odd_before << ' ' << sec.p_odd_before << ' ' << has_rival;
                show(std::cout, option.q_price);
                show(std::cout, option.p_price);
                std::cout << '\n';
                if (sec.raw()) {
                    int code = sec.sectors ? int(sec.q_single()) + 2 * int(sec.p_single()) : 4;
                    if (!witnessed[code]) {
                        std::string label = "cut-" + std::to_string(cut) + "-raw-" + std::to_string(code);
                        show_raw(label, state, witness, option, rivals);
                        witnessed[code] = true;
                    }
                }
                if (sec.raw() && sec.q_single() && sec.p_single() && has_rival) {
                    auto fixed_p = witness.names.representative(option.p);
                    auto without_p = witness.names;
                    for (auto& group : without_p.groups) {
                        std::erase(group, fixed_p.first);
                        std::erase(group, fixed_p.second);
                    }
                    auto q = without_p.representative(option.q);
                    auto alternative = without_p.representative(rival->second);
                    direct_case("matched-original", state, witness.names, q, fixed_p, false);
                    direct_case("matched-rival", state, witness.names, alternative, fixed_p, true);
                    std::cout << "match";
                    for (Pair prior : witness.tape) show(std::cout, prior);
                    show(std::cout, q);
                    show(std::cout, fixed_p);
                    show(std::cout, alternative);
                    std::cout << '\n';
                    return;
                }
            }
        }
        std::cout << "complete " << cut << '\n';
        current = std::move(next);
    }
}

int main(int argc, char** argv) {
    int end = argc > 1 ? std::stoi(argv[1]) : 4;
    assert(0 <= end && end <= 4);
    controls();
    census(end);
}
