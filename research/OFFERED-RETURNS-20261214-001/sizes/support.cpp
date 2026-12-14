// Exact parity supports for a paid pair and one proposed surviving pair.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

namespace {
constexpr int max_width = 20;
constexpr int max_sites = max_width;
constexpr int max_literal = 12;

struct Site {
    int parent, kind, exposed, first, mass;
    int degree, arity;
    unsigned complement;
    std::vector<int> children;
    std::array<unsigned, max_width> port;
};

struct Tree {
    int width, length;
    std::array<Site, max_sites> sites;
    std::vector<int> occupied;
    std::vector<int> protected_sites;

    bool read(int n) {
        const int count = std::cin.get();
        if (count == EOF) return false;
        width = n;
        length = count;
        assert(0 < length && length <= max_sites);
        occupied.clear();
        protected_sites.clear();
        std::array<unsigned char, 3*max_sites> buffer{};
        std::cin.read(reinterpret_cast<char*>(buffer.data()), 3*length);
        assert(std::cin.gcount() == 3*length);
        int first = 0;
        for (int i = 0; i < length; ++i) {
            Site& s = sites[i];
            s.children.clear();
            s.parent = int(buffer[3*i])-1;
            s.kind = buffer[3*i+1];
            s.exposed = buffer[3*i+2];
            s.first = first;
            s.mass = s.exposed;
            assert((i == 0 && s.parent == -1) || (i > 0 && 0 <= s.parent && s.parent < i));
            if (i > 0) sites[s.parent].children.push_back(i);
            if (s.exposed) occupied.push_back(i);
            first += s.exposed;
        }
        assert(first == width);
        for (int i = length-1; i > 0; --i) sites[sites[i].parent].mass += sites[i].mass;
        for (int i = 0; i < length; ++i) {
            Site& s = sites[i];
            const bool has_parent = (i > 0);
            s.degree = int(s.children.size())+has_parent;
            s.arity = s.exposed+s.degree;
            assert(s.arity >= 3);
            if (s.exposed == 6 && s.kind == 0 && s.degree == 1) protected_sites.push_back(i);
            if (s.kind == 1) continue;
            assert(s.arity <= 8);
            std::fill_n(s.port.begin(), width, 1);
            s.complement = has_parent ? (s.mass%2) : 0;
            int port = has_parent;
            for (int j : s.children) {
                const Site& child = sites[j];
                std::fill_n(s.port.begin()+child.first, child.mass, 1u<<port);
                s.complement |= unsigned(child.mass%2)<<port;
                ++port;
            }
            for (int k = 0; k < s.exposed; ++k) {
                s.port[s.first+k] = 1u<<port;
                s.complement |= 1u<<port;
                ++port;
            }
            assert(port == s.arity && std::popcount(s.complement)%2 == 0);
            assert(s.arity != 3 || s.complement == 0);
        }
        return true;
    }
};

// Bits 0 and 1 say which values the parent port can take. At the root,
// only bit 0 is used, to report that some compatible local word exists.
int parity_support(unsigned required, unsigned value, int free, bool has_parent, int parity) {
    if (free > 0) return has_parent ? 3 : 1;
    const int need = parity ^ (std::popcount(required & value)%2);
    if (has_parent) return 1<<need;
    return need == 0;
}

int restricted_support(const Site& site, unsigned required, unsigned value, bool has_parent,
                       unsigned paid_flip, unsigned meeting_flip) {
    const int free = site.arity-std::popcount(required)-has_parent;
    const int words = free ? 1<<(free-1) : 1;
    if (words > 8) return has_parent ? 3 : 1;
    std::array<unsigned,4> span{0};
    int size = 1;
    if (paid_flip) span[size++] = paid_flip;
    if (meeting_flip && meeting_flip != paid_flip) {
        span[size++] = meeting_flip;
        if (paid_flip) span[size++] = paid_flip ^ meeting_flip;
    }
    const unsigned change = site.complement;
    const bool one_coset = std::find(span.begin(), span.begin()+size, change) != span.begin()+size;
    if (words > size*(one_coset ? 1 : 2)) return has_parent ? 3 : 1;

    int bad[2]{};
    for (int i = 0; i < size; ++i) {
        const unsigned word = span[i];
        if ((word & required) == value) ++bad[has_parent ? word&1u : 0u];
        const unsigned other = word ^ change;
        if (!one_coset && (other & required) == value) ++bad[has_parent ? other&1u : 0u];
    }
    int possible = parity_support(required, value, free, has_parent, 0);
    if (bad[0] >= words) possible &= ~1;
    if (bad[1] >= words) possible &= ~2;
    return possible;
}

bool compatible(const Tree& tree, int a, int b, int c = -1, int d = -1) {
    std::array<int, max_sites> supports{};
    for (int v = tree.length-1; v >= 0; --v) {
        const Site& s = tree.sites[v];
        unsigned required = 0, value = 0;
        const bool has_parent = v > 0;
        int port = has_parent;
        for (int i : s.children) {
            const int message = supports[i];
            assert(message);
            if (message != 3) {
                required |= 1u<<port;
                if (message == 2) value |= 1u<<port;
            }
            ++port;
        }
        int support;
        if (s.kind == 1) {
            support = parity_support(required, value, s.arity-std::popcount(required)-has_parent,
                                     has_parent, (s.degree+1)%2);
        } else {
            unsigned u = s.port[a]^s.port[b];
            unsigned w = c < 0 ? 0 : s.port[c]^s.port[d];
            support = restricted_support(s, required, value, has_parent, u, w);
        }
        if (support == 0) return false;
        if (has_parent && s.kind == 0 && tree.sites[s.parent].kind == 0)
            support = ((support&1)<<1)|(support>>1);
        supports[v] = support;
    }
    return true;
}

struct Literal {
    std::array<unsigned char, 1<<(max_literal-3)> bits;
    std::vector<int> missing_words;
    long long probes = 0;

    bool missing(int word) const { return (bits[word/8]>>(word%8))&1; }

    void read(int width) {
        assert(width <= max_literal);
        const int bytes = 1<<(width-3);
        std::cin.read(reinterpret_cast<char*>(bits.data()), bytes);
        assert(std::cin.gcount() == bytes);
        missing_words.clear();
        for (int word = 0; word < 1<<width; ++word)
            if (missing(word)) missing_words.push_back(word);
    }

    bool four_words(int a, int b, int c, int d) {
        ++probes;
        const int x = (1<<a)^(1<<b);
        const int y = c < 0 ? 0 : (1<<c)^(1<<d);
        return std::any_of(missing_words.begin(), missing_words.end(), [&](int word) {
            return missing(word^x) && missing(word^y) && missing(word^x^y);
        });
    }
};

struct Part {
    int representative, size, old;
};

using Outcome = std::tuple<int,int,int,std::vector<int>>;
using Counts = std::map<Outcome,int>;
using Row = std::vector<std::pair<Outcome,int>>;
using Rows = std::set<Row>;

int pairs(int n) { return n*(n-1)/2; }

void add_payments(const Tree& tree, Rows& ordinary, Rows& protected_rows, bool audit, Literal* literal,
                  bool require_intact, long long& payments) {
    const auto fits = [&](int a, int b, int c = -1, int d = -1) {
        const bool answer = compatible(tree,a,b,c,d);
        if (literal) assert(answer == literal->four_words(a,b,c,d));
        return answer;
    };
    std::vector<Counts> counts(1+tree.protected_sites.size());
    std::vector<int> belongs(tree.length);
    std::vector<int> old_sizes(tree.length);
    std::vector<Part> parts;
    for (int i : tree.occupied) for (int j : tree.occupied) {
        if (j < i || (j == i && tree.sites[i].exposed < 2)) continue;
        const int a = tree.sites[i].first;
        const int b = tree.sites[j].first + (i == j);
        assert(fits(a,b));
        ++payments;
        parts.clear();
        parts.push_back({a,6,0});
        for (int v : tree.occupied) {
            const Site& s = tree.sites[v];
            const int used = (v == i)+(v == j);
            const int old = s.exposed-used;
            old_sizes[v] = old;
            if (!old) continue;
            const int found = s.first+used;
            int index = 0;
            while (index < int(parts.size()) && !fits(a,b,found,parts[index].representative))
                ++index;
            if (index == int(parts.size())) parts.push_back({found,0,0});
            parts[index].size += old;
            parts[index].old += old;
            belongs[v] = index;
        }
        if (audit) {
            for (int u : tree.occupied) if (old_sizes[u]) {
                int x = tree.sites[u].first+(u==i)+(u==j);
                assert(fits(a,b,a,x) == (belongs[u] == 0));
                for (int v : tree.occupied) if (u < v && old_sizes[v]) {
                    int y = tree.sites[v].first+(v==i)+(v==j);
                    assert(fits(a,b,x,y) == (belongs[u] == belongs[v]));
                }
                if (old_sizes[u] > 1) assert(fits(a,b,x,x+1));
            }
        }
        for (const auto& part : parts) assert(part.size%2 == 0);

        const int multiplicity = i==j ? pairs(tree.sites[i].exposed) : tree.sites[i].exposed*tree.sites[j].exposed;
        for (int mark = -1; mark < int(tree.protected_sites.size()); ++mark) {
            int place = -1;
            if (mark >= 0) {
                const int v = tree.protected_sites[mark];
                if (v == i || v == j) continue;
                place = belongs[v];
            }
            int positive = 0;
            std::vector<int> other;
            for (int k = 0; k < int(parts.size()); ++k) {
                if (parts[k].old > (k == place ? 6 : 0)) ++positive;
                if (k > 0 && k != place) other.push_back(parts[k].size);
            }
            std::sort(other.begin(),other.end());
            auto& bucket = counts[mark+1];
            bucket[Outcome{positive >= 2, place < 0 ? 0 : parts[place].size,
                           place == 0 ? 0 : parts.front().size, std::move(other)}] += multiplicity;
        }
    }
    for (int k = 0; k < int(counts.size()); ++k) {
        int total = 0;
        for (const auto& [outcome,count] : counts[k]) total += count;
        assert(total == pairs(tree.width-(k > 0 ? 6 : 0)));
        const auto needed = (k == 0 ? 1u : 2u);
        if (!require_intact || tree.protected_sites.size() >= needed)
            (k == 0 ? ordinary : protected_rows).insert(Row(counts[k].begin(),counts[k].end()));
    }
}

void write(const Rows& rows) {
    std::cout << '[';
    bool first_row = true;
    for (const auto& row : rows) {
        if (!std::exchange(first_row, false)) std::cout << ',';
        std::cout << '[';
        bool first_pair = true;
        for (const auto& [outcome,count] : row) {
            if (!std::exchange(first_pair, false)) std::cout << ',';
            const auto& [loss,old,fresh,rest] = outcome;
            std::cout << "[[" << loss << ',' << old << ',' << fresh << ",[";
            for (int i = 0; i < int(rest.size()); ++i) {
                if (i) std::cout << ',';
                std::cout << rest[i];
            }
            std::cout << "]]," << count << ']';
        }
        std::cout << ']';
    }
    std::cout << ']';
}
} // namespace

int main(int argc, char** argv) {
    assert(2 <= argc && argc <= 5);
    const int width = std::stoi(argv[1]);
    assert(width >= 6 && width <= max_width && width%2 == 0);
    bool audit = false, word_audit = false, require_intact = false;
    for (int i = 2; i < argc; ++i) {
        const std::string mode = argv[i];
        assert(mode == "audit" || mode == "literal" || mode == "intact");
        audit |= mode == "audit";
        word_audit |= mode == "literal";
        require_intact |= mode == "intact";
    }
    std::cin.sync_with_stdio(false);
    Tree tree;
    Literal literal;
    Rows ordinary, protected_rows;
    long long cases = 0, marks = 0, payments = 0, one_or_more = 0, two_or_more = 0;
    while (tree.read(width)) {
        ++cases;
        marks += tree.protected_sites.size();
        if (word_audit) literal.read(width);
        one_or_more += !tree.protected_sites.empty();
        two_or_more += tree.protected_sites.size() >= 2;
        if (require_intact && tree.protected_sites.empty()) continue;
        add_payments(tree,ordinary,protected_rows,audit,word_audit ? &literal : nullptr,require_intact,payments);
    }
    std::cout << "[[" << width << ",0,";
    write(ordinary);
    std::cout << ']';
    if (width > 8) {
        std::cout << ",[" << width << ",1,";
        write(protected_rows);
        std::cout << ']';
    }
    std::cout << "]\n";
    std::cerr << width << ": " << cases << " descriptions, " << marks
              << " protected choices, " << payments << " paid representatives, "
              << ordinary.size() << '/' << protected_rows.size() << " rows";
    if (require_intact) std::cerr << ", " << one_or_more << '/' << two_or_more << " descriptions with enough sixes";
    if (word_audit) std::cerr << ", " << literal.probes << " direct four-word tests";
    std::cerr << '\n';
}
