// Exact arithmetic on an undirected list of co-knotted pairs.
#include <algorithm>
#include <cstdint>
#include <functional>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>

using std::vector;
using Count = std::int64_t;

struct OneMore {
    const vector<vector<int>>& adj;
    int cap;
    vector<int> blocked, visit, low, subtree, separate, largest, member;
    int clock{};

    OneMore(const vector<vector<int>>& graph, int limit)
        : adj(graph), cap(limit), blocked(graph.size()), visit(graph.size()),
          low(graph.size()), subtree(graph.size()), separate(graph.size()), largest(graph.size()) {}

    void dfs(int u, int parent) {
        member.push_back(u);
        visit[u] = low[u] = ++clock;
        subtree[u] = 1;
        separate[u] = largest[u] = 0;
        for (int v : adj[u]) {
            if (blocked[v] || v == parent) continue;
            if (visit[v] > 0) {
                low[u] = std::min(low[u], visit[v]);
                continue;
            }
            dfs(v, u);
            subtree[u] += subtree[v];
            low[u] = std::min(low[u],low[v]);
            if (low[v] >= visit[u]) {
                separate[u] += subtree[v];
                largest[u] = std::max(largest[u], subtree[v]);
            }
        }
    }

    // -1: the fixed removals suffice; -2: no one further removal suffices.
    int find() {
        std::fill(visit.begin(), visit.end(), 0);
        clock = 0;
        for (int root = 0; root < (int)adj.size(); root++) {
            if (blocked[root] || visit[root]) continue;
            member.clear();
            dfs(root,-1);
            int size = member.size();
            if (size <= cap) continue;
            for (int u : member) {
                if (std::max(largest[u], size-1-separate[u]) <= cap) return u;
            }
            return -2;  // Two components larger than cap cannot fit.
        }
        return -1;
    }
};

int main() {
    int n, m, exhaustive, source_count;
    if (!(std::cin >> n >> m >> exhaustive >> source_count) || n < 1) return 2;
    vector<vector<int>> adj(n);
    for (int j=0;j<m;j++) {
        int a,b;
        std::cin >> a >> b;
        adj.at(a).push_back(b);
        adj.at(b).push_back(a);
    }
    for (auto& row : adj) std::sort(row.begin(),row.end());
    int cap=2*n/3, lower=1;
    OneMore search(adj,cap);
    vector<int> witness;
    Count trials=0;
    auto check = [&](vector<int> initial) {
        ++trials;
        int v = search.find();
        if (v == -2) return false;
        witness=initial;
        if (v >= 0) witness.push_back(v);
        return true;
    };
    if (exhaustive>=1 && !check({})) {
        lower=2;
        if (exhaustive>=2) {
            for (int a=0;a<n && witness.empty();a++) {
                search.blocked[a]=1;
                check({a});
                search.blocked[a]=0;
            }
            if (witness.empty()) lower=3;
        }
        if (exhaustive>=3 && witness.empty()) {
            for (int a=0;a<n && witness.empty();a++) {
                search.blocked[a]=1;
                for (int b=a+1;b<n && witness.empty();b++) {
                    search.blocked[b]=1;
                    check({a,b});
                    search.blocked[b]=0;
                }
                search.blocked[a]=0;
            }
            if (witness.empty()) lower=4;
        }
        // The separately identified post-registration check permits a third fixed removal.
        if (exhaustive>=4 && witness.empty()) {
            for (int a=0;a<n && witness.empty();a++) {
                search.blocked[a]=1;
                for (int b=a+1;b<n && witness.empty();b++) {
                    search.blocked[b]=1;
                    for (int c=b+1;c<n && witness.empty();c++) {
                        search.blocked[c]=1;
                        check({a,b,c});
                        search.blocked[c]=0;
                    }
                    search.blocked[b]=0;
                }
                search.blocked[a]=0;
            }
            if (witness.empty()) lower=5;
        }
    }
    int route_lower=0, p=0;
    vector<Count> top;
    if (witness.empty() && source_count>0) {
        vector<Count> traffic(n);
        vector<int> predecessor(n),pending(n),sub(n);
        p=std::min(source_count,n);
        for (int j=0;j<p;j++) {
            int start=(Count(j)*n)/p;
            std::fill(predecessor.begin(),predecessor.end(),-1);
            std::fill(sub.begin(),sub.end(),1);
            predecessor[start]=start;
            pending[0]=start;
            int head=0, tail=1;
            while (head<tail) {
                int u=pending[head++];
                for (int v : adj[u]) {
                    if (predecessor[v]>=0) continue;
                    predecessor[v]=u;
                    pending[tail++]=v;
                }
            }
            if (tail!=n) throw std::invalid_argument("input component disconnected");
            for (int t=n-1;t>=0;t--) {
                int u=pending[t];
                traffic[u]+=sub[u];
                if (u!=start) sub[predecessor[u]]+=sub[u];
            }
        }
        std::sort(traffic.begin(),traffic.end(),std::greater<Count>());
        Count through=0;
        for (int d=0;d<=n;d++) {
            Count forced=Count(p)*(n-cap);
            if (p==n) {
                Count kept=n-d;
                Count max_inside=(kept>=cap)? Count(cap)*cap+(kept-cap)*(kept-cap):kept*kept;
                forced=Count(n)*n-max_inside;
            }
            if (through>=forced) {route_lower=d; break;}
            if (d<n) {top.push_back(traffic[d]); through+=traffic[d];}
        }
    }
    std::cout<<"{\"single_search_lower\":"<<lower<<",\"trials\":"<<trials<<",\"exhaustive_through\":"<<exhaustive
             <<",\"route_lower\":"<<route_lower<<",\"route_sources\":"<<p<<",\"top_route_counts\":[";
    for (unsigned j=0;j<top.size();j++) std::cout<<(j?",":"")<<top[j];
    std::cout<<"],\"witness\":[";
    for (unsigned j=0;j<witness.size();j++) std::cout<<(j?",":"")<<witness[j];
    std::cout<<"]}\n";
}
