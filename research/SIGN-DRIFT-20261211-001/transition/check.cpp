#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>

using Code = std::uint16_t;
using Mass = std::uint64_t;
using U128 = __uint128_t;
using I128 = __int128_t;
using Density = std::vector<Mass>;

constexpr int states = 65536;
constexpr Mass unit = Mass{1} << 62;
constexpr int score_unit = 8648640;  // lcm(4,6) times lcm(1..16)
constexpr std::array pt{
    std::array{2,0,1}, std::array{3,1,0}, std::array{4,2,3}, std::array{5,3,2},
    std::array{6,4,5}, std::array{7,5,4}, std::array{0,6,7}, std::array{1,7,6},
};
constexpr std::array held{0,1,4,5};
constexpr std::array free_names{2,3,6,7};
constexpr std::array site_mask{3,1,2};

std::string decimal(I128 n) {
    if (n < 0) return "-" + decimal(-n);
    std::string digits;
    do {
        digits += char('0' + n % 10);
        n /= 10;
    } while (n);
    std::reverse(digits.begin(), digits.end());
    return digits;
}

template<class Values, class Output>
void array_out(const Values& values, Output output) {
    std::cout << '[';
    bool first = true;
    for (const auto& v : values) {
        if (!first) std::cout << ',';
        first = false;
        output(v);
    }
    std::cout << ']';
}

template<class Values>
void numbers(const Values& values) {
    array_out(values, [](auto value) { std::cout << +value; });
}

int parity(unsigned value) { return std::popcount(value) % 2; }

struct Rule {
    std::array<Code, 8> name{};
    std::array<Code, 24> site{};
    std::array<Code, 256> translate{};
    std::array<Code, 16> interface{};
    std::array<Code, 16> hidden{};
    std::vector<std::uint8_t> grade = std::vector<std::uint8_t>(states);
    std::vector<std::uint8_t> sums = std::vector<std::uint8_t>(states);
    std::vector<std::uint32_t> eligible = std::vector<std::uint32_t>(states);

    static int row(Code q, int i) { return (q >> (2 * i)) & 3; }

    Rule() {
        for (int i = 0; i < 8; ++i) {
            for (int k = 0; k < 3; ++k) {
                site[3 * i + k] = site_mask[k] << (2 * i);
                name[pt[i][k]] ^= site[3 * i + k];
            }
        }
        for (int x = 0; x < 256; ++x)
            for (int p = 0; p < 8; ++p)
                if (x & (1 << p)) translate[x] ^= name[p];
        for (int x = 0; x < 16; ++x) {
            for (int k = 0; k < 4; ++k) {
                if (!(x & (8 >> k))) continue;
                interface[x] ^= name[held[k]];
                hidden[x] ^= name[free_names[k]];
            }
        }
        for (int q = 0; q < states; ++q) {
            int bad = 0;
            std::uint32_t sites = 0;
            for (int i = 0; i < 8; ++i) {
                if (row(q, i) != 0) continue;
                ++bad;
                sites |= 7U << (3 * i);
            }
            int ones = 0;
            for (int pair = 0; pair < 4; ++pair) {
                int odd = parity(row(q, 2 * pair) ^ row(q, 2 * pair + 1));
                sums[q] |= odd << pair;
                ones += odd;
            }
            grade[q] = bad + std::min(ones, 4 - ones);  // W / 2
            for (int pair = 0; pair < 4; ++pair) {
                int odd = (sums[q] >> pair) & 1;
                int count = odd ? ones : 4 - ones;
                if (count <= 2) sites |= (6U | (6U << 3)) << (6 * pair);
            }
            eligible[q] = sites;
        }
    }

    static bool allows(Code literal) {
        for (int i = 0; i < 8; ++i)
            if (row(literal, i) == 0) return false;
        return true;
    }

    static int observation(int x) {
        return ((x & 1) << 3) | ((x & 2) << 1) | ((x >> 3) & 2) | ((x >> 5) & 1);
    }
};

std::array<U128, 2> exp_bounds(int exponent) {
    constexpr I128 scale = I128{1} << 88;
    U128 factorial = 1;
    I128 lower = scale;
    I128 upper = scale;
    for (int i = 1; i <= 31; ++i) {
        factorial *= i;
        U128 numerator = exponent == 1 ? U128(scale) : U128(scale) << i;
        I128 floor = numerator / factorial;
        I128 ceil = floor + (numerator % factorial != 0);
        if (i % 2 == 1) {
            lower -= ceil;
            if (i == 31) break;  // negative bound on the remaining tail
            upper -= floor;
        } else {
            lower += floor;
            upper += ceil;
        }
    }
    assert(0 < lower && lower < upper && upper < scale);
    return {U128(lower), U128(upper)};
}

struct Quantization {
    std::array<std::array<Mass, 3>, 49> value{};
    std::array<U128, 2> lam = exp_bounds(1);
    std::array<U128, 2> lam2 = exp_bounds(2);

    Quantization() {
        for (int d = 1; d <= 48; ++d) {
            value[d][0] = unit / d;
            for (int power = 1; power <= 2; ++power) {
                auto bounds = power == 1 ? lam : lam2;
                Mass divisor = Mass(d) << 26;
                assert(bounds[0] / divisor == bounds[1] / divisor);
                value[d][power] = bounds[0] / divisor;
            }
        }
    }
};

enum class Mode { ordinary, stays, sign };
struct Event { Code dest; Mass weight; };

struct Matrix {
    std::array<std::uint32_t, states + 1> offsets{};
    std::vector<Event> events;

    Matrix(const Rule& rule, const Quantization& quant, Mode mode) {
        events.reserve(states * 6);
        for (int q = 0; q < states; ++q) {
            offsets[q] = events.size();
            Mass travel = 0;
            auto offer = [&](Code dest, int denominator) {
                if (rule.grade[dest] > 2) return;
                int power = std::max(0, rule.grade[dest] - rule.grade[q]);
                assert(power <= 2);
                Mass value = quant.value[denominator][power];
                events.push_back({dest, value});
                travel += value;
            };
            if (mode != Mode::sign)
                for (int p : free_names) offer(q ^ rule.name[p], 8);
            if (mode != Mode::stays) {
                std::uint32_t offered = rule.eligible[q];
                int sites = std::popcount(offered);
                int denominator = mode == Mode::sign ? sites : 2 * sites;
                for (; offered; offered &= offered - 1) {
                    int index = std::countr_zero(offered);
                    offer(q ^ rule.site[index], denominator);
                }
            }
            assert(travel <= unit);
            if (travel < unit) events.push_back({Code(q), unit - travel});
        }
        offsets[states] = events.size();
    }

    void write_row(Code q) const {
        std::cout << '[';
        for (unsigned j = offsets[q]; j < offsets[q + 1]; ++j) {
            if (j != offsets[q]) std::cout << ',';
            std::cout << '[' << events[j].dest << ",\"" << events[j].weight << "\"]";
        }
        std::cout << ']';
    }
};

struct Propagator {
    std::vector<U128> accum = std::vector<U128>(states);

    void step(const Matrix& matrix, Density& mass) {
        std::fill(accum.begin(), accum.end(), U128{0});
        for (int q = 0; q < states; ++q) {
            if (!mass[q]) continue;
            for (unsigned j = matrix.offsets[q]; j < matrix.offsets[q + 1]; ++j) {
                auto event = matrix.events[j];
                accum[event.dest] += U128(mass[q]) * event.weight;
            }
        }
        for (int q = 0; q < states; ++q) mass[q] = accum[q] >> 62;
    }

    void advance(const Matrix& matrix, Density& mass, int length) {
        for (int i = 0; i < length; ++i) step(matrix, mass);
    }
};

using Counts = std::array<std::uint8_t, 16>;

struct Laws {
    std::vector<Code> hidden_rep = std::vector<Code>(states);
    std::vector<Counts> counts = std::vector<Counts>(states);
    std::map<Code, std::vector<Code>> classes;
    std::vector<Code> rest;
    std::array<std::vector<Code>, 2> target;
    std::vector<Code> positive_laws;
    std::vector<bool> rest_class_members = std::vector<bool>(states);
    Density initial = Density(states);

    explicit Laws(const Rule& rule) {
        for (int q = 0; q < states; ++q) {
            hidden_rep[q] = q;
            for (Code g : rule.hidden)
                hidden_rep[q] = std::min(hidden_rep[q], Code(q ^ g));
        }
        for (int q = 0; q < states; ++q) {
            if (hidden_rep[q] != q) continue;
            Code least = q;
            for (Code g : rule.interface) least = std::min(least, hidden_rep[q ^ g]);
            classes[least].push_back(q);
            for (int x = 0; x < 256; ++x)
                if (Rule::allows(q ^ rule.translate[x])) ++counts[q][Rule::observation(x)];
        }
        assert(classes.size() == 512);
        for (const auto& [rep, orbit] : classes) {
            assert(orbit.size() == 8);
            if (rule.sums[rep] != 0 && rule.sums[rep] != 15) continue;
            int total = 0;
            for (int n : counts[rep]) total += n;
            if (total == 0) continue;
            rest.push_back(rep);
            for (Code g : rule.translate) rest_class_members[rep ^ g] = true;
            // Every post-clamp weight uses a fresh uniform held-name gauge. The
            // original allowed word supplies only its free part here.
            Mass sector = unit / (64 * 16 * total);
            for (int word = 0; word < 256; ++word) {
                if (!Rule::allows(rep ^ rule.translate[word])) continue;
                Code base = rep;
                for (int p : free_names)
                    if (word & (1 << p)) base ^= rule.name[p];
                for (Code g : rule.interface) initial[base ^ g] += sector;
            }
        }
        assert(rest.size() == 64);
        assert(std::count(rest_class_members.begin(), rest_class_members.end(), true) == 8192);
        for (int q = 0; q < states; ++q) {
            Code rep = hidden_rep[q];
            if (rule.sums[q] != 0 && rule.sums[q] != 15) continue;
            for (int e = 0; e < 2; ++e) {
                bool all_match = true;
                for (int x = 0; x < 8; ++x) {
                    int y = parity(x) ^ e;
                    all_match &= counts[rep][2 * x + y] > 0 && counts[rep][2 * x + 1 - y] == 0;
                }
                if (!all_match) continue;
                target[e].push_back(q);
                if (e == 0 && rep == q) positive_laws.push_back(q);
            }
        }
        assert(target[0].size() == 256 && target[1].size() == 256);
        assert(positive_laws.size() == 16);
    }

    const Counts& marks(Code q) const { return counts[hidden_rep[q]]; }
};

std::vector<std::uint8_t> distances(const Rule& rule, std::vector<Code> seeds) {
    std::vector<std::uint8_t> d(states, 255);
    for (Code q : seeds) d[q] = 0;
    seeds.reserve(states);
    for (size_t i = 0; i < seeds.size(); ++i) {
        Code q = seeds[i];
        for (Code mask : rule.site) {
            Code dest = q ^ mask;
            if (d[dest] != 255) continue;
            d[dest] = d[q] + 1;
            seeds.push_back(dest);
        }
    }
    assert(seeds.size() == states);
    return d;
}

std::vector<std::int8_t> difference(
    const Rule& rule, const std::vector<Code>& positive, const std::vector<Code>& negative
) {
    auto first = distances(rule, positive);
    auto second = distances(rule, negative);
    std::vector<std::int8_t> diff(states);
    for (int q = 0; q < states; ++q) diff[q] = int(second[q]) - int(first[q]);
    return diff;
}

using Metric = std::array<std::int32_t, 6>;
using Totals = std::array<I128, 6>;

struct Scores {
    std::vector<Metric> metric = std::vector<Metric>(states);
    std::array<int,4> variable_laws{};

    Scores(int diff, const Laws& laws, const std::vector<std::int8_t>& distance) {
        for (const auto& [name, orbit] : laws.classes) {
            (void)name;
            for (Code q : orbit) {
                const auto& c = laws.marks(q);
                int feasibility = 0;
                for (int x = 0; x < 8; ++x) {
                    if (x == 0 || x == 7 || (diff && (x == diff || x == (7 ^ diff)))) continue;
                    int y = parity(x);
                    feasibility += int(c[2 * x + y] != 0) - int(c[2 * x + 1 - y] != 0);
                }
                metric[q][0] = distance[q] * score_unit;
                metric[q][1] = feasibility * (score_unit / (diff ? 4 : 6));
            }
            for (int mask = 0; mask < 2; ++mask) {
                auto signature = [&](Code q) {
                    const auto& c = laws.marks(q);
                    int code = 0;
                    for (int x : std::array{0, diff}) {
                        for (int y : std::array{0, 1}) {
                            int n = mask ? c[2 * x + y] != 0 : c[2 * x + y];
                            code = 32 * code + n;
                        }
                        if (!diff) break;
                    }
                    return code;
                };
                std::map<int, std::vector<Code>> groups;
                for (Code q : orbit) groups[signature(q)].push_back(q);
                for (const auto& [sig, members] : groups) {
                    (void)sig;
                    for (int k = 0; k < 2; ++k) {
                        int total = 0;
                        for (Code q : members) total += metric[q][k];
                        int n = members.size();
                        assert(total % n == 0);
                        for (Code q : members) {
                            int r = metric[q][k] - total / n;
                            metric[q][2 + 2 * mask + k] = r;
                            variable_laws[2 * mask + k] += (r != 0);
                        }
                    }
                }
            }
        }
        for (int q = 0; q < states; ++q) metric[q] = metric[laws.hidden_rep[q]];
    }
};

std::array<Mass, 11> grades(const Rule& rule, const Density& mass) {
    std::array<Mass, 11> result{};
    for (int q = 0; q < states; ++q) result[rule.grade[q]] += mass[q];
    return result;
}

struct Read {
    Totals total{};
    std::array<I128, 16> individual{};
    std::array<Mass, 4> variation_mass{};
};

Read read(const Density& probability, const Scores& scores,
          Code unforce, const std::vector<std::vector<std::int8_t>>& individual) {
    Read have;
    for (int q = 0; q < states; ++q) {
        if (!probability[q]) continue;
        Code law = q ^ unforce;
        for (int j = 0; j < 6; ++j)
            have.total[j] += I128(probability[q]) * scores.metric[law][j];
        for (int j = 0; j < 4; ++j)
            if (scores.metric[law][j + 2] != 0) have.variation_mass[j] += probability[q];
        for (std::size_t i = 0; i < individual.size(); ++i)
            have.individual[i] += I128(probability[q]) * individual[i][law];
    }
    return have;
}

void big_array(const auto& values) {
    array_out(values, [](auto value) { std::cout << '"' << decimal(value) << '"'; });
}

void emit_case(const Rule& rule, Propagator& op, const Matrix& sign,
    const Density& end, const Scores& scores, const std::string& mode,
    int length, int diff, int e1, int e2,
    const std::vector<std::vector<std::int8_t>>& individual
) {
    int clamp = diff ? 2 * diff + (parity(diff) ^ e2) : e1;
    Code physical = rule.interface[clamp];
    Density after = end;
    op.step(sign, after);
    Read a = read(end, scores, physical, individual);
    Read b = read(after, scores, physical, individual);
    std::cout << "{\"mode\":\"" << mode << "\",\"length\":" << length
              << ",\"difference\":" << diff << ",\"e1\":" << e1 << ",\"e2\":" << e2
              << ",\"endpoint\":";
    big_array(a.total);
    std::cout << ",\"next\":";
    big_array(b.total);
    std::cout << ",\"probe_mass\":\"" << std::accumulate(after.begin(), after.end(), Mass{0}) << '"';
    std::cout << ",\"grade_mass\":";
    big_array(grades(rule, end));
    std::cout << ",\"variation_mass\":";
    big_array(a.variation_mass);
    if (!individual.empty()) {
        std::cout << ",\"individual_endpoint\":";
        big_array(a.individual);
        std::cout << ",\"individual_next\":";
        big_array(b.individual);
    }
    std::cout << "}\n";
}

void emit_filter(const Laws& laws, const Scores& scores) {
    // Uniform rest class and orientation, reweighted using only feasibility
    // at the taught input. No transition or search contributes to this arm.
    for (bool exclusive : {false, true}) {
        for (int eta = 0; eta <= 3; ++eta) {
            Totals totals{};
            int scale = 0;
            for (Code rep : laws.rest) {
                for (Code q : laws.classes.at(rep)) {
                    const auto& counts = laws.marks(q);
                    int weight = 1 + eta * (counts[0] > 0 && (!exclusive || counts[1] == 0));
                    scale += weight;
                    for (int j = 0; j < 6; ++j) totals[j] += weight * I128(scores.metric[q][j]);
                }
            }
            std::cout << "{\"filter\":\"" << (exclusive ? "only_correct_feasible" : "correct_feasible")
                      << "\",\"filter_strength\":" << eta << ",\"weight\":" << scale
                      << ",\"totals\":";
            big_array(totals);
            std::cout << "}\n";
        }
    }
}

void emit_rest_support(int diff, const Scores& scores, const Rule& rule,
                       const Laws& laws, const Matrix& sign) {
    std::array<int, 4> endpoint{}, successor{};
    for (int e = 0; e < 2; ++e) {
        Code unforce = rule.interface[2 * diff + (parity(diff) ^ e)];
        for (int q = 0; q < states; ++q) {
            if (!laws.rest_class_members[q]) continue;
            for (int j = 0; j < 4; ++j)
                endpoint[j] += (scores.metric[q ^ unforce][j + 2] != 0);
            for (unsigned i = sign.offsets[q]; i < sign.offsets[q + 1]; ++i) {
                Code dest = sign.events[i].dest ^ unforce;
                for (int j = 0; j < 4; ++j)
                    successor[j] += (scores.metric[dest][j + 2] != 0);
            }
        }
    }
    std::cout << "{\"rest_support_difference\":" << diff << ",\"endpoint_nonzero\":";
    numbers(endpoint);
    std::cout << ",\"after_sign_nonzero\":";
    numbers(successor);
    std::cout << "}\n";
}

int main(int argc, char** argv) {
    std::string arg = argc > 1 ? argv[1] : "";
    bool pilot = arg == "--pilot";
    bool one_only = arg == "--one-only";
    Rule rule;
    Quantization quant;
    Laws laws(rule);
    auto distance = difference(rule, laws.target[0], laws.target[1]);
    Scores single(0, laws, distance);
    Matrix ordinary(rule, quant, Mode::ordinary);
    Matrix stays(rule, quant, Mode::stays);
    Matrix sign(rule, quant, Mode::sign);
    if (arg == "--row" && argc == 3) {
        int raw = std::stoi(argv[2]);
        assert(raw >= 0 && raw < states);
        Code q = raw;
        std::cout << "{\"q\":" << q << ",\"half_grade\":" << +rule.grade[q]
                  << ",\"eligible_mask\":" << rule.eligible[q] << ",\"initial_mass\":\""
                  << laws.initial[q] << "\",\"ordinary\":";
        ordinary.write_row(q);
        std::cout << ",\"stays\":";
        stays.write_row(q);
        std::cout << ",\"sign\":";
        sign.write_row(q);
        std::cout << ",\"marks_correct\":";
        numbers(laws.marks(q));
        std::cout << ",\"metric_correct\":";
        numbers(single.metric[q]);
        std::cout << ",\"metric_incorrect\":";
        numbers(single.metric[q ^ rule.interface[1]]);
        std::cout << "}\n";
        return 0;
    }

    std::vector<std::vector<std::int8_t>> individuals;
    for (Code law : laws.positive_laws) {
        std::vector<Code> a, b;
        for (Code gauge : rule.hidden) {
            a.push_back(law ^ gauge);
            b.push_back(law ^ gauge ^ rule.interface[1]);
        }
        auto score = difference(rule, a, b);
        auto& combined = individuals.emplace_back(states);
        for (int q = 0; q < states; ++q)
            for (int x = 0; x < 8; ++x)
                // Translate the first input but keep the individual goal fixed.
                combined[q] += score[q ^ rule.interface[2 * x + parity(x)]];
    }
    std::vector<Scores> comparisons;
    comparisons.reserve(6);
    for (int d = 1; d <= (pilot ? 1 : 6); ++d)
        if (!one_only) comparisons.emplace_back(d, laws, distance);

    std::array<int, 11> grade_counts{};
    for (int h : rule.grade) ++grade_counts[h];
    assert(grade_counts[0] == 881 && grade_counts[1] == 5304 && grade_counts[2] == 13788);
    std::cout << "{\"mass_unit\":\"" << unit << "\",\"score_unit\":" << score_unit
              << ",\"nnz\":[" << ordinary.events.size() << ',' << stays.events.size()
              << ',' << sign.events.size() << "],\"grade_counts\":";
    numbers(grade_counts);
    std::cout << ",\"initial_grade_mass\":";
    big_array(grades(rule, laws.initial));
    std::cout << ",\"target_classes\":";
    numbers(laws.positive_laws);
    std::cout << ",\"interface_masks\":";
    numbers(rule.interface);
    std::cout << ",\"centering_variation\":[";
    numbers(single.variable_laws);
    for (const auto& c : comparisons) {
        std::cout << ',';
        numbers(c.variable_laws);
    }
    std::cout << "]}\n";
    emit_filter(laws, single);
    emit_rest_support(0, single, rule, laws, sign);
    for (int d = 1; d <= int(comparisons.size()); ++d)
        emit_rest_support(d, comparisons[d - 1], rule, laws, sign);

    std::vector<int> lengths = pilot ? std::vector{0,1,5} : std::vector{0,5,50,200};
    Propagator op;
    for (auto [mode, matrix] : std::array{std::pair{"C", &ordinary}, std::pair{"stay", &stays}}) {
        Density first = laws.initial;
        int pre = 0;
        for (int h : lengths) {
            op.advance(*matrix, first, h - pre);
            pre = h;
            for (int e = 0; e < 2; ++e)
                emit_case(rule, op, sign, first, single, mode, h, 0, e, 0, individuals);
            for (int d = 1; d <= int(comparisons.size()); ++d) {
                for (int exor = 0; exor < 2; ++exor) {
                    Density second(states);
                    Code change = rule.interface[2 * d + (parity(d) ^ exor)];
                    for (int q = 0; q < states; ++q) second[q ^ change] = first[q];
                    op.advance(*matrix, second, h);
                    for (int e1 = 0; e1 < 2; ++e1)
                        emit_case(rule, op, sign, second, comparisons[d - 1], mode, h,
                                  d, e1, e1 ^ exor, individuals);
                }
            }
        }
    }
}
