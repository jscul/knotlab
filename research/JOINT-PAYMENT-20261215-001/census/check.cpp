#include <Python.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <tuple>
#include <utility>
#include <vector>
// The enumeration is independent C++. CPython supplies arbitrary-precision
// integer arithmetic for the common-denominator probability accounting.
class Integer {
    PyObject* value;
    explicit Integer(PyObject* value) : value(value) { assert(value); }
public:
    Integer(long long number = 0) : Integer(PyLong_FromLongLong(number)) {}
    Integer(const Integer& other) : value(Py_NewRef(other.value)) {}
    Integer(Integer&& other) noexcept : value(std::exchange(other.value, nullptr)) {}
    ~Integer() { Py_XDECREF(value); }
    Integer& operator=(Integer other) { std::swap(value, other.value); return *this; }
    int small() const { return int(PyLong_AsLong(value)); }
    friend Integer operator+(const Integer& a, const Integer& b) {
        return Integer(PyNumber_Add(a.value, b.value));
    }
    friend Integer operator*(const Integer& a, const Integer& b) {
        return Integer(PyNumber_Multiply(a.value, b.value));
    }
    friend Integer operator/(const Integer& a, const Integer& b) {
        return Integer(PyNumber_FloorDivide(a.value, b.value));
    }
    friend Integer operator%(const Integer& a, const Integer& b) {
        return Integer(PyNumber_Remainder(a.value, b.value));
    }
    friend bool operator==(const Integer& a, const Integer& b) {
        int same = PyObject_RichCompareBool(a.value, b.value, Py_EQ);
        assert(same >= 0);
        return same;
    }
    friend std::ostream& operator<<(std::ostream& out, const Integer& exact) {
        PyObject* decimal = PyObject_Str(exact.value);
        assert(decimal);
        out << PyUnicode_AsUTF8(decimal);
        Py_DECREF(decimal);
        return out;
    }
    Integer& operator+=(const Integer& other) { return *this = *this + other; }
    Integer& operator*=(const Integer& other) { return *this = *this * other; }
};
using Pair = std::pair<int, int>;
using Tape = std::vector<Pair>;
struct WeightTable {
    std::vector<int> sizes;
    std::vector<int> rows;
    auto operator<=>(const WeightTable&) const = default;
};
const WeightTable seed{{8}, {2, 4, 6}};

struct Layout {
    const std::vector<int>& sizes;
    std::vector<int> place;
    int range = 1;
    explicit Layout(const std::vector<int>& sizes) : sizes(sizes) {
        for (int size : sizes) {
            place.push_back(range);
            assert(range <= 40'000'000 / (size + 1));
            range *= size + 1;
        }
    }
    int weight(int row, int group) const {
        return row / place[group] % (sizes[group] + 1);
    }
};

int rule_mask(int fresh) {
    int required = 0;
    for (int old = 0; old != 4; ++old) {
        int total = fresh + (old / 2) + (old % 2);
        if (total % 2 || total == 0 || total == 8)
            required |= 1 << old;
    }
    return required;
}

WeightTable project(const WeightTable& source, Pair payer) {
    auto [i, j] = payer;
    WeightTable successor{source.sizes, {}};
    --successor.sizes[i];
    --successor.sizes[j];
    Layout old(source.sizes), surviving(successor.sizes);
    std::vector<unsigned char> masks(surviving.range);
    // Each row denotes all old words with these counts. For a fixed
    // surviving word, the array accumulates its four old fillings.
    for (int row : source.rows) {
        int index = 0;
        for (int group = 0; group < int(old.sizes.size()); ++group)
            index += old.weight(row, group) * surviving.place[group];
        for (int old_bits = 0; old_bits < 4; ++old_bits) {
            int a = old_bits / 2, b = old_bits % 2;
            int wi = old.weight(row, i) - a - (i == j ? b : 0);
            int wj = old.weight(row, j) - b;
            if (wi < 0 || wi > surviving.sizes[i]) continue;
            if (i != j && (wj < 0 || wj > surviving.sizes[j])) continue;
            int section = index - a * surviving.place[i] - b * surviving.place[j];
            masks[section] |= 1 << old_bits;
        }
    }
    for (int fresh = 0; fresh <= 6; ++fresh) {
        int required = rule_mask(fresh);
        for (int exterior = 0; exterior < surviving.range; ++exterior)
            if ((masks[exterior] & required) == required)
                successor.rows.push_back(exterior + fresh * surviving.range);
    }
    successor.sizes.push_back(6);
    return successor;
}

struct Support {
    bool opposite = false;
    bool equal = false;
    bool changes = false;
    bool legal() const { return opposite || equal; }
};

int slots(const std::vector<int>& counts, Pair pair) {
    auto [i, j] = pair;
    return i == j ? counts[i] * (counts[i] - 1) / 2 : counts[i] * counts[j];
}

Support inspect_pair(const WeightTable& table, const Layout& layout,
                     const std::vector<unsigned char>& present, Pair pair, bool swap) {
    auto [i, j] = pair;
    Support result;
    for (int row : table.rows) {
        int wi = layout.weight(row, i), wj = layout.weight(row, j);
        if (i == j) {
            result.opposite |= 0 < wi && wi < table.sizes[i];
            if (wi + 2 <= table.sizes[i])
                result.equal |= present[row + 2 * layout.place[i]];
        } else {
            if (wi < table.sizes[i] && wj < table.sizes[j])
                result.equal |= present[row + layout.place[i] + layout.place[j]];
            if (wi > 0 && wj < table.sizes[j]) {
                bool other = present[row - layout.place[i] + layout.place[j]];
                result.opposite |= other;
                result.changes |= !other;
            }
            if (wi < table.sizes[i] && wj > 0 && swap)
                result.changes |= !present[row + layout.place[i] - layout.place[j]];
        }
        if (result.opposite && result.equal && (!swap || i == j || result.changes)) break;
    }
    return result;
}

struct Menu {
    std::vector<std::vector<Support>> supports;
    std::vector<int> degree;
    std::vector<Pair> legal;
    int eligible = 0;
    long long pairs = 0;

    Support get(Pair pair) const { return supports[pair.first][pair.second]; }
    explicit Menu(const WeightTable& table, bool swap) {
        int n = int(table.sizes.size());
        Layout layout(table.sizes);
        std::vector<unsigned char> present(layout.range);
        for (int row : table.rows) present[row] = 1;
        supports.assign(n, std::vector<Support>(n));
        degree.assign(n, 0);
        for (int i = 0; i < n; ++i) {
            for (int j = i; j < n; ++j) {
                Pair pair{i, j};
                int multiplicity = slots(table.sizes, pair);
                if (!multiplicity) continue;
                auto support = inspect_pair(table, layout, present, pair, swap);
                supports[i][j] = supports[j][i] = support;
                if (!support.legal()) continue;
                legal.push_back(pair);
                degree[i] += table.sizes[j] - int(i == j);
                if (i != j) degree[j] += table.sizes[i];
                pairs += multiplicity;
            }
        }
        long long orientations = 0;
        for (int i = 0; i < n; ++i) {
            if (degree[i]) eligible += table.sizes[i];
            orientations += table.sizes[i] * degree[i];
        }
        assert(orientations == 2 * pairs);
    }
};

Integer denominator(int rank) {
    Integer lcm = 1;
    for (int i = 1; i <= 8 + 4 * rank; ++i)
        lcm *= i / std::gcd(i, (lcm % i).small());
    return lcm * lcm;
}

Integer price_units(const Menu& menu, Pair pair, const Integer& den, int count) {
    auto [i, j] = pair;
    const int forward = menu.eligible * menu.degree[i];
    const int backward = menu.eligible * menu.degree[j];
    assert(forward && backward && den % forward == 0 && den % backward == 0);
    return count * (den / forward + den / backward);
}

void verify_prices(const WeightTable& state, const Menu& menu, const Integer& den) {
    Integer total = 0;
    for (Pair p : menu.legal) total += price_units(menu, p, den, slots(state.sizes, p));
    assert(total == (menu.eligible ? den : Integer()));
}

void verify_issue(const WeightTable& child, Support parent) {
    Layout layout(child.sizes);
    bool odd = false, even = false;
    for (int row : child.rows) {
        int weight = layout.weight(row, int(child.sizes.size()) - 1);
        if (weight % 2) odd = true;
        else even = true;
        if (odd && even) break;
    }
    assert(odd == parent.equal && even == parent.opposite);
}

struct Named {
    std::vector<std::vector<int>> groups{{1, 2, 3, 4, 5, 6, 7, 8}};
    Pair roles(Pair names) const {
        int a = -1, b = -1;
        for (int i = 0; i < int(groups.size()); ++i) {
            for (int name : groups[i]) {
                if (name == names.first) a = i;
                if (name == names.second) b = i;
            }
        }
        assert(a >= 0 && b >= 0 && names.first != names.second);
        return std::minmax(a, b);
    }
    Pair choose(Pair roles, const std::vector<int>& avoid = {}) const {
        auto label = [&](int group, int omit) {
            for (int name : groups[group])
                if (name != omit && std::find(avoid.begin(), avoid.end(), name) == avoid.end())
                    return name;
            std::abort();
        };
        int a = label(roles.first, -1);
        int b = label(roles.second, a);
        return std::minmax(a, b);
    }
    void pay(Pair names) {
        for (auto& group : groups) {
            std::erase(group, names.first);
            std::erase(group, names.second);
        }
        int first = 9 + 6 * (int(groups.size()) - 1);
        groups.push_back({first, first + 1, first + 2, first + 3, first + 4, first + 5});
    }
};

void print_pair(Pair pair) { std::cout << ' ' << pair.first << ',' << pair.second; }

struct Trace {
    Integer mass = 0;
    Tape history;
    Named named;
};

void print_fraction(std::string name, Integer num, Integer den) {
    Integer a = num, b = den;
    while (b != 0) {
        Integer mod = a % b;
        a = b;
        b = mod;
    }
    std::cout << name << ' ' << num / a << '/' << den / a << '\n';
}

struct FirstDraw {
    Pair pair;
    WeightTable child;
    Menu menu;
    Integer mass;
};

struct Rivals {
    bool any = false;
    bool same = false;
    bool disjoint = false;
    bool same_disjoint = false;
    std::vector<std::pair<Pair, bool>> examples;
};

Rivals find_rivals(const WeightTable& state, const Menu& before,
                  const std::vector<FirstDraw>& firsts, Pair p, Pair q) {
    Rivals rivals;
    auto after_q = state.sizes;
    --after_q[q.first];
    --after_q[q.second];
    auto after_both = after_q;
    --after_both[p.first];
    --after_both[p.second];
    for (const auto& first : firsts) {
        auto r = first.pair;
        if (!slots(after_q, r) || !first.menu.get(q).equal) continue;
        bool same_part = r.first == q.first || before.get({r.first, q.first}).legal();
        bool disjoint = slots(after_both, r) > 0;
        rivals.any = true;
        rivals.same |= same_part;
        rivals.disjoint |= disjoint;
        rivals.same_disjoint |= same_part && disjoint;
        rivals.examples.push_back({r, disjoint});
    }
    return rivals;
}

void verify_four_old(const WeightTable& state, Pair p, Pair q, bool preserving, bool old_r) {
    auto rest = state.sizes;
    const std::array<int, 4> marked{p.first, p.second, q.first, q.second};
    for (int role : marked) --rest[role];
    Layout before(state.sizes), exterior(rest);
    std::vector<unsigned short> sections(exterior.range);
    for (int row : state.rows) {
        int shortened = 0;
        std::vector<int> weights;
        for (int role = 0; role < int(rest.size()); ++role) {
            int w = before.weight(row, role);
            weights.push_back(w);
            shortened += w * exterior.place[role];
        }
        for (int bits = 0; bits < 16; ++bits) {
            int index = shortened;
            auto remaining = weights;
            for (int k = 0; k < 4; ++k) {
                if ((bits >> k) & 1) {
                    --remaining[marked[k]];
                    index -= exterior.place[marked[k]];
                }
            }
            bool valid = true;
            for (int role : marked)
                valid &= remaining[role] >= 0 && remaining[role] <= rest[role];
            if (valid) sections[index] |= 1 << bits;
        }
    }
    std::array<int, 4> counts{};
    bool after_equal = false, after_opposite = false;
    for (unsigned short mask : sections) {
        for (int old_p = 0; old_p < 4; ++old_p) {
            int equal_q = (1 << old_p) | (1 << (old_p + 12));
            if ((mask & equal_q) == equal_q) ++counts[old_p];
        }
        if (preserving)
            for (int old_q = 0; old_q < 16; old_q += 4) {
                bool p01 = mask & (1 << (old_q + 1));
                bool p10 = mask & (1 << (old_q + 2));
                assert(p01 == p10);
            }
        // Keep every other current name fixed. Independently try each
        // fresh weight against the primitive on the two named payers.
        for (int w = 0; w <= 6; ++w) {
            std::array<bool, 4> q_missing{true, true, true, true};
            for (int q_bits = 0; q_bits < 4; ++q_bits) {
                for (int p_bits = 0; p_bits < 4; ++p_bits) {
                    int total = w + p_bits / 2 + p_bits % 2;
                    bool primitive_allows = total != 2 && total != 4 && total != 6;
                    bool state_allows = !(mask & (1 << (p_bits + 4 * q_bits)));
                    if (primitive_allows && state_allows) q_missing[q_bits] = false;
                }
            }
            after_equal |= q_missing[0] && q_missing[3];
            after_opposite |= q_missing[1] && q_missing[2];
        }
    }
    assert((std::accumulate(counts.begin(), counts.end(), 0) > 0) == old_r);
    assert(!after_equal && after_opposite);
    if (preserving) assert(counts[1] == 0 && counts[2] == 0);
    std::cout << "four-old-equal-q-exterior-counts";
    for (int count : counts) std::cout << ' ' << count;
    std::cout << "\nliteral-after-equal " << after_equal << " opposite " << after_opposite << '\n';
}

void witness(const Trace& trace, const WeightTable& state, Pair p, Pair q,
             Support before_p, const Rivals& rivals) {
    const Pair first = trace.named.choose(p);
    Named after = trace.named;
    after.pay(first);
    const Pair second = after.choose(q);
    std::cout << "witness";
    for (Pair prior : trace.history) print_pair(prior);
    std::cout << " |";
    print_pair(first);
    print_pair(second);
    std::cout << " | rivals";
    for (auto [r, disjoint] : rivals.examples) {
        std::vector<int> avoid{second.first, second.second};
        if (disjoint) {
            avoid.push_back(first.first);
            avoid.push_back(first.second);
        }
        print_pair(trace.named.choose(r, avoid));
    }
    std::cout << '\n';
    verify_four_old(state, p, q, !before_p.changes, true);
}

using Key = std::tuple<bool, int, int>;
// Kind 0 is old q, with value 2*before+after. Kinds 1 and 2 are
// mixed old/fresh and two fresh. Kind 3 is a stop after p.
struct Cut {
    std::map<Key, Integer> outcomes;
    // X, then flags for any, same-part, disjoint, and both.
    std::map<std::pair<bool, int>, Integer> loss_rivals;
    Integer first_stops = 0;
    Integer carried = 0;
    long long two_types = 0;
};

std::vector<FirstDraw> first_draws(const WeightTable& state, const Menu& menu,
                                  const Integer& den, bool check_swap = false) {
    std::vector<FirstDraw> result;
    for (Pair p : menu.legal) {
        WeightTable child = project(state, p);
        verify_issue(child, menu.get(p));
        Menu after(child, check_swap);
        auto mass = price_units(menu, p, den, slots(state.sizes, p));
        result.push_back(FirstDraw{p, std::move(child), std::move(after), mass});
    }
    return result;
}

bool census(int last_cut) {
    std::map<WeightTable, Trace> current{{seed, Trace{Integer(1), {}, {}}}};
    Integer prefix_den = 1, prefix_stops = 0;
    for (int k = 0; k <= last_cut; ++k) {
        std::cout << "cut " << k << " states " << current.size() << '\n';
        const Integer first_den = denominator(k), second_den = denominator(k + 1);
        const Integer cut_den = prefix_den * first_den * second_den;
        Cut cut;
        std::array<bool, 2> recorded_loss{};
        std::map<WeightTable, Trace> next;
        for (const auto& [state, trace] : current) {
            cut.carried += trace.mass;
            Menu before(state, true);
            verify_prices(state, before, first_den);
            if (!before.eligible) {
                cut.first_stops += trace.mass;
                continue;
            }
            auto firsts = first_draws(state, before, first_den);
            for (const auto& first : firsts) {
                const Integer carried = first.mass * trace.mass;
                const bool x = before.get(first.pair).changes;
                verify_prices(first.child, first.menu, second_den);
                if (!first.menu.eligible)
                    cut.outcomes[{x, 3, 0}] += carried * second_den;
                for (Pair q : first.menu.legal) {
                    ++cut.two_types;
                    const int latest = int(state.sizes.size());
                    const Integer mass = carried * price_units(
                        first.menu, q, second_den, slots(first.child.sizes, q));
                    if (q.second == latest) {
                        cut.outcomes[{x, q.first == latest ? 2 : 1, 0}] += mass;
                        continue;
                    }
                    const bool old_r = before.get(q).equal;
                    const auto after = first.menu.get(q);
                    cut.outcomes[{x, 0, 2 * int(old_r) + int(after.equal)}] += mass;
                    if (old_r && !after.equal) {
                        assert(after.opposite);
                        verify_issue(project(first.child, q), after);
                        auto rivals = find_rivals(state, before, firsts, first.pair, q);
                        int flags = int(rivals.any) + 2 * int(rivals.same) +
                                    4 * int(rivals.disjoint) + 8 * int(rivals.same_disjoint);
                        cut.loss_rivals[{x, flags}] += mass;
                        if (!recorded_loss[x]) {
                            witness(trace, state, first.pair, q, before.get(first.pair), rivals);
                            recorded_loss[x] = true;
                        }
                    }
                }
                auto [position, new_state] = next.try_emplace(first.child);
                auto& into = position->second;
                into.mass += carried;
                if (new_state) {
                    into.history = trace.history;
                    into.named = trace.named;
                    Pair first_names = into.named.choose(first.pair);
                    into.history.push_back(first_names);
                    into.named.pay(first_names);
                }
            }
        }
        assert(cut.carried + prefix_stops == prefix_den);
        const Integer stopped = (cut.first_stops + prefix_stops) * first_den * second_den;
        Integer sum = stopped;
        std::cout << "transition-types " << cut.two_types << '\n';
        print_fraction("reach", cut.carried, prefix_den);
        print_fraction("prior-stop", prefix_stops, prefix_den);
        print_fraction("first-stop", cut.first_stops, prefix_den);
        for (bool x : {false, true}) {
            for (int kind = 0; kind < 4; ++kind) {
                for (int value = 0; value < (kind == 0 ? 4 : 1); ++value) {
                    std::string label = "X" + std::to_string(x);
                    if (kind == 0)
                        label += "-old-R" + std::to_string(value / 2) + "to" + std::to_string(value % 2);
                    if (kind == 1) label += "-mixed";
                    if (kind == 2) label += "-two-fresh";
                    if (kind == 3) label += "-second-stop";
                    const auto& mass = cut.outcomes[{x, kind, value}];
                    print_fraction(label, mass, cut_den);
                    sum += mass;
                }
            }
        }
        for (const auto& [key, value] : cut.loss_rivals) {
            auto [x, flags] = key;
            print_fraction("X" + std::to_string(x) + "-loss-rival-mask-" + std::to_string(flags),
                           value, cut_den);
        }
        assert(sum == cut_den);
        prefix_stops = (cut.first_stops + prefix_stops) * first_den;
        prefix_den *= first_den;
        current = std::move(next);
        if (recorded_loss[0]) {
            std::cout << "preserving loss confirmed; complete through " << k << '\n';
            return true;
        }
    }
    return false;
}

void named_control(std::string title, const Tape& tape, Pair first, Pair second, bool loss) {
    Named names;
    WeightTable state = seed;
    Integer prefix_num = 1, prefix_den = 1;
    int rank = 0;
    for (Pair pair : tape) {
        Menu menu(state, false);
        Pair roles = names.roles(pair);
        Integer den = denominator(rank++);
        verify_prices(state, menu, den);
        prefix_num *= price_units(menu, roles, den, 1);
        prefix_den *= den;
        assert(menu.get(roles).legal());
        state = project(state, roles);
        verify_issue(state, menu.get(roles));
        names.pay(pair);
    }
    std::cout << "control " << title << '\n';
    print_fraction("named-prefix", prefix_num, prefix_den);
    Pair p = names.roles(first), q = names.roles(second);
    Menu before(state, true);
    const auto p_support = before.get(p);
    const Integer den = denominator(rank);
    verify_prices(state, before, den);
    auto firsts = first_draws(state, before, den);
    auto observed = std::find_if(firsts.begin(), firsts.end(),
                                 [&](const auto& draw) { return draw.pair == p; });
    assert(observed != firsts.end());
    const auto after = observed->menu.get(q);
    assert(before.get(q).equal == loss && after.opposite && !after.equal);
    verify_issue(project(observed->child, q), after);
    auto next_den = denominator(rank + 1);
    verify_prices(observed->child, observed->menu, next_den);
    std::cout << "X " << p_support.changes << " old-R " << before.get(q).equal << " after-R "
              << after.equal << " after-opposite " << after.opposite << '\n';
    print_fraction("named-first", price_units(before, p, den, 1), den);
    print_fraction("named-second", price_units(observed->menu, q, next_den, 1), next_den);
    if (loss) {
        assert(p_support.changes);
        auto rivals = find_rivals(state, before, firsts, p, q);
        assert(rivals.any && rivals.same && rivals.disjoint && rivals.same_disjoint);
        auto known = names.roles({52, 53});
        auto alternative = std::find_if(firsts.begin(), firsts.end(),
                        [&](const auto& draw) { return draw.pair == known; });
        assert(alternative != firsts.end() && alternative->menu.get(q).equal);
        std::cout << "registered-rival 52,53 retains-R\n";
    }
    verify_four_old(state, p, q, !p_support.changes, loss);
}

int main(int argc, char** argv) {
    const int last_cut = argc > 1 ? std::stoi(argv[1]) : 5;
    assert(0 <= last_cut && last_cut <= 5);
    Py_Initialize();
    census(last_cut);
    if (argc > 2 && std::string(argv[2]) == "--controls") {
        Tape tape{{1, 2}, {3, 9}, {4, 10}, {5, 11}, {6, 12}};
        named_control("inherited", tape, {7, 8}, {13, 14}, false);
        tape.insert(tape.end(), {{7, 8}, {13, 14}, {39, 40}});
        named_control("positive-at-40", tape, {41, 51}, {43, 44}, true);
    }
    Py_Finalize();
}
