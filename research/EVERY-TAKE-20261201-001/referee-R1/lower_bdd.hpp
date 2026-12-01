// Reduced ordered Boolean diagrams. A raw assignment is allowed exactly when
// its traversal ends at 1. Flags of a second diagram ask which zero values a
// completion must respect.
struct BKey {
    int v, l, h;
    bool operator == (const BKey&) const = default;
};
struct BH {
    size_t operator()(BKey k) const {
        return (size_t(k.v)*10139+size_t(k.l)*90425963)^size_t(k.h)*474350749;
    }
};
struct Boolean {
    struct Node {
        int v, l, h;
    };
    std::vector<Node> nodes = {{255, 0, 0}, {255, 1, 1}};
    std::unordered_map<BKey, int, BH> unique;
    std::unordered_map<U, int> conj;
    int make(int v, int l, int h) {
        if (l == h) return l;
        BKey k{v, l, h};
        auto it = unique.find(k);
        if (it != unique.end()) return it->second;
        if (nodes.size() > diagram_budget || conj.size() > 3 * diagram_budget) throw std::length_error("diagram budget");
        int id = nodes.size();
        nodes.push_back({v, l, h});
        unique.emplace(k, id);
        return id;
    }
    int both(int a, int b) {
        if (a>b) std::swap(a, b);
        if (a == 0 || a == b) return a;
        if (a == 1) return b;
        U key = (U(a)<<32)|U(b);
        auto it = conj.find(key);
        if (it != conj.end()) return it->second;
        auto x = nodes[a], y = nodes[b];
        int v = std::min(x.v, y.v);
        int l = both(x.v == v?x.l:a, y.v == v?y.l:b), h = both(x.v == v?x.h:a, y.v == v?y.h:b);
        int id = make(v, l, h);
        conj[key] = id;
        return id;
    }
    bool eval(int node, M mask) const {
        while (node>1) {
            auto nd = nodes[node];
            node = (mask&one(nd.v))?nd.h:nd.l;
        }
        return node;
    }
    int law(M names) {
        int pos = 0, neg = 0;
        while (names) {
            int v = U(names>>64)?127-std::countl_zero(U(names>>64)):63-std::countl_zero(U(names));
            pos = make(v, pos, 1);
            neg = make(v, 1, neg);
            names ^= one(v);
        }
        return both(pos, neg);
    }
};
struct BProjection {
    Boolean raw, ban;
    std::array<std::unordered_map<int, int>, 7> cache;
    std::array<std::unordered_map<U, int>, 7> conjunction;
    int intersect(int aa, int bb, int k) {
        if (aa>bb) std::swap(aa, bb);
        if (aa == 0 || aa == bb) return aa;
        if (aa == 1) return bb;
        if (!k) return ban.eval(aa, 0) && ban.eval(bb, 0);
        U key = (U(aa)<<32)|U(bb);
        auto i = conjunction[k].find(key);
        if (i != conjunction[k].end()) return i->second;
        auto a = ban.nodes[aa], b = ban.nodes[bb];
        int v = std::min(a.v, b.v);
        int lo = intersect(a.v == v?a.l:aa, b.v == v?b.l:bb, k);
        int hi = intersect(a.v == v?a.h:aa, b.v == v?b.h:bb, k-1);
        if (conjunction[k].size() > diagram_budget + 50000) throw std::length_error("zero-prescription diagram budget");
        int out = ban.make(v, lo, hi);
        conjunction[k].emplace(key, out);
        return out;
    }
    int impossible(int node, int k) {
        if (node<2) return 1-node;
        if (!k) return 0;
        auto it = cache[k].find(node);
        if (it != cache[k].end()) return it->second;
        auto nd = raw.nodes[node];
        int lo = impossible(nd.l, k), hi = impossible(nd.h, k);
        int out = ban.make(nd.v, intersect(lo, hi, k), impossible(nd.l, k-1));
        cache[k][node] = out;
        return out;
    }
    std::vector<int> law_bdd;
    int all_ban;
    std::vector<unsigned char> min_add;
    std::vector<M> minima;
    const std::vector<M> &laws;
    std::vector<M> wide_laws;
    std::vector<int> order;
    bool test(M raw_zero) const {
        int id = all_ban;
        while (id>1) {
            auto d = ban.nodes[id];
            id = (raw_zero&one(order[d.v]))?d.h:d.l;
        }
        return id;
    }
    void choose() {
        M mask = 0;
        for (M k : laws) mask |= k;
        int n = bits(mask);
        std::vector<M> adj(n);
        for (M k : laws) for (M names = k;names;names -= low(names)) adj[first(names)] |= k;
        std::vector<int> orig(n);
        for (int j = 0;j<n;++j) orig[j] = j;
        long double best = 1e200;
        auto score = [&](const std::vector<int>&p) {
            long double cost = 0;
            M used = 0;
            for (int x : p) {
                used |= one(x);
                M a = 0, b = 0;
                int c = 0;
                for (M k : laws) if ((k&used) && (k&~used)) {
                    a |= k&used;
                    b |= k&~used;
                    ++c;
                }
                int limit = std::min(bits(a)*2, 3*c);
                cost += std::exp2((double) limit/2.0);
            }
            if (cost<best) {
                best = cost;
                order = p;
            }
        };
        score(orig);
        std::reverse(orig.begin(), orig.end());
        score(orig);
        for (int seed = 0;seed<n;++seed) {
            std::vector<int> bfs;
            std::deque<int> queue;
            M seen = one(seed);
            queue.push_back(seed);
            while (bfs.size()<static_cast<size_t>(n)) {
                if (queue.empty()) {
                    int r = first(mask^seen);
                    seen |= one(r);
                    queue.push_back(r);
                }
                int v = queue.front();
                queue.pop_front();
                bfs.push_back(v);
                M next = adj[v]&~seen;
                seen |= next;
                std::vector<int> names;
                for (M t = next;t;t -= low(t)) names.push_back(first(t));
                std::sort(names.begin(), names.end(), [&](int a, int b) {
                    return bits(adj[a]) != bits(adj[b])?bits(adj[a])<bits(adj[b]):a<b;
                });
                for (int x : names) queue.push_back(x);
            }
            score(bfs);
            std::reverse(bfs.begin(), bfs.end());
            score(bfs);
        }
    }
    BProjection(const std::vector<M>& ls, int order_mode) : laws(ls) {
        for (M k : laws) if (bits(k)>3) wide_laws.push_back(k);
        choose();
        if (order_mode == 1) std::reverse(order.begin(), order.end());
        if (order_mode >= 2) {
            std::iota(order.begin(), order.end(), 0);
            if (order_mode == 3) std::reverse(order.begin(), order.end());
        }
        std::vector<int> rank(order.size());
        for (size_t i = 0;i<order.size();++i) rank[order[i]] = i;
        for (M k : laws) {
            M remapped = 0;
            for (M s = k;s;s -= low(s)) remapped |= one(rank[first(s)]);
            law_bdd.push_back(raw.law(remapped));
        }
        // Conjoin in intervals and free transient conjunction cache.
        std::vector<int> built = law_bdd;
        while (built.size()>1) {
            std::vector<int> next;
            for (size_t i = 0;i<built.size();i += 2)
            next.push_back(i+1<built.size()?raw.both(built[i], built[i+1]):built[i]);
            built.swap(next);
        }
        all_ban = impossible(built.empty()?1:built[0], 6);
        min_add.resize(ban.nodes.size());
        min_add[0] = 127;
        min_add[1] = 0;
        for (size_t i = 2;i<ban.nodes.size();++i) {
            auto s = ban.nodes[i];
            min_add[i] = std::min(int(min_add[s.l]), 1+int(min_add[s.h]));
        }
        scan(all_ban, 0, 0);
        // Traversal needs only the reachable final flag diagram.
        std::vector<int> remap(ban.nodes.size(), -1);
        remap[0] = 0;
        remap[1] = 1;
        std::vector<Boolean::Node> packed = {ban.nodes[0], ban.nodes[1]};
        auto visit = [&](auto && self, int at)->int {
        if (remap[at] >= 0) return remap[at];
        auto old = ban.nodes[at];
        int l = self(self, old.l), h = self(self, old.h), id = packed.size();
        packed.push_back({old.v, l, h});
        remap[at] = id;
        return id;
        };
        all_ban = visit(visit, all_ban);
        ban = Boolean();
        ban.nodes.swap(packed);
        raw = Boolean();
        for (auto& table : cache) table = {};
        for (auto& table : conjunction) table = {};
        min_add.clear();
    }
    bool fit(M m) const {
        if (bits(m)<4) return true;
        for (M k : wide_laws) if (bits(k&m)>3) return false;
        return true;
    }
    void scan(int node, M chosen, int size) {
        if (min_add[node]+size>6) return;
        if (node == 1) {
            for (M s = chosen;s;s -= low(s)) if (test(chosen^low(s))) return;
            minima.push_back(chosen);
            return;
        }
        auto nd = ban.nodes[node];
        scan(nd.l, chosen, size);
        M more = chosen|one(order[nd.v]);
        if (size<6 && fit(more)) scan(nd.h, more, size+1);
    }
};
