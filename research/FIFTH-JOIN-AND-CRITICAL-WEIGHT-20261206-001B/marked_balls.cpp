// Rooted exact finite bond balls. The matrix is the directed distance on the full roster.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <unordered_map>
#include <vector>

using Costs = std::vector<std::vector<int>>;
using Small = std::array<int,7>;

class MarkedBalls {
    const Costs& d;
    const int n;
    std::unordered_map<uint64_t, bool> free_of_witness;
    int root = 0, order = 0, budget = 0, missing = 0;
    std::vector<int> targets;
    std::vector<int> born_at;
    Small route{};
    std::vector<bool> used;
    std::vector<std::vector<int>> first; // Candidates by current name, in increasing arc cost.
    std::vector<std::vector<int>> triples;
    std::vector<unsigned char> built;
    std::vector<Small> witness;

    bool small_walk(const Small& a, int last, unsigned left, int left_cost) const {
        if (!left) return d[last][a[0]] <= left_cost;
        for (unsigned b = left; b; b &= b-1) {
            const unsigned pos=__builtin_ctz(b);
            const int v=a[pos], cost=d[last][v];
            if (cost+d[v][a[0]]<=left_cost && small_walk(a,v,left^(1U<<pos),left_cost-cost))
                return true;
        }
        return false;
    }

    // A constrained set contains a violating cyclic subcollection; recursion tests every proper subset.
    bool is_free(const Small& a, int size) {
        if (size<3) return true;
        if (size==3) return d[a[0]][a[1]]+d[a[1]][a[2]]+d[a[2]][a[0]]>3
                         && d[a[0]][a[2]]+d[a[2]][a[1]]+d[a[1]][a[0]]>3;
        uint64_t key=0;
        for (int i=0;i<size;++i) key=key*1025+static_cast<unsigned>(a[i]+1);
        const auto old=free_of_witness.find(key);
        if (old!=free_of_witness.end()) return old->second;
        bool answer=true;
        Small shorter{};
        for (int skip=0;skip<size && answer;++skip) {
            int count=0;
            for (int i=0;i<size;++i) if (i!=skip) shorter[count++]=a[i];
            answer=is_free(shorter,size-1);
        }
        if (answer) answer=!small_walk(a,a[0],(1U<<size)-2,3*(size-2));
        if (free_of_witness.size()>800000) free_of_witness.clear();
        free_of_witness[key]=answer;
        return answer;
    }

    bool all_deletions_free(int size) {
        Small sorted=route, shorter{};
        for (int i=size;i<7;++i) sorted[i]=std::numeric_limits<int>::max();
        std::sort(sorted.begin(),sorted.end());
        for (int skip=0;skip<size;++skip) {
            int count=0;
            for (int i=0;i<size;++i) if (i!=skip) shorter[count++]=sorted[i];
            if (!is_free(shorter,size-1)) return false;
        }
        return true;
    }

    void accept() {
        for (int i=0;i<order;++i) {
            const int v=route[i];
            if (born_at[v]<0) {
                born_at[v]=order-1;
                witness[v]=route;
                --missing;
            }
        }
    }

    const std::vector<int>& possible(int length) {
        const int v=route[length-1];
        if (length==1) return first[v];
        const int u=route[length-2];
        const int k=u*n+v;
        if (!built[k]) {
            built[k]=true;
            for (int w:first[v])
                if (d[u][w]==d[u][v]+d[v][w]) triples[k].push_back(w);
        }
        return triples[k];
    }

    void search(int length, int spent, bool has_missing) {
        if (!missing) return;
        const int v=route[length-1];
        for (int w:possible(length)) {
            const int next=spent+d[v][w];
            if (next+order-length>budget) break;
            if (used[w] || next+d[w][root]>budget) continue;
            const bool adds=has_missing || born_at[w]<0;
            if (length+1==order) {
                if (!adds || next+d[w][root]!=budget
                    || d[v][root]!=d[v][w]+d[w][root]
                    || d[w][route[1]]!=d[w][root]+d[root][route[1]]) continue;
                route[length]=w;
                if (all_deletions_free(order)) accept();
                if (!missing) return;
                continue;
            }
            bool compatible=true;
            for (int i=1;i+1<length;++i)
                if (d[route[i]][w]+d[w][route[i]]>budget) {compatible=false;break;}
            if (!compatible) continue;
            used[w]=true;route[length]=w;
            search(length+1,next,adds);
            used[w]=false;
            if (!missing) return;
        }
    }

public:
    MarkedBalls(const Costs& costs):d(costs),n(costs.size()),born_at(n),used(n),first(n),
                                    triples(n*n),built(n*n),witness(n) {}

    void measure(int which,int max_order) {
        root=which;
        std::fill(born_at.begin(),born_at.end(),-1);
        for (auto& s:witness) s.fill(-1);
        born_at[root]=0;route[0]=root;used[root]=true;
        for (order=3;order<=max_order;++order) {
            budget=3*(order-2);
            targets.clear();
            for (int u=0;u<n;++u)
                if (u!=root && d[root][u]+d[u][root]<=budget) targets.push_back(u);
            missing=std::count_if(targets.begin(),targets.end(),[&](int v){return born_at[v]<0;});
            if (!missing) continue;
            std::vector<int> all=targets;
            all.push_back(root);
            for (int v:all) {
                first[v].clear();
                for (int w:targets)
                    if (v!=w && d[v][w]+d[w][v]<=budget) first[v].push_back(w);
                std::sort(first[v].begin(),first[v].end(),[&](int a,int b){
                    return d[v][a]!=d[v][b] ? d[v][a]<d[v][b] : a<b;
                });
                for (int u:all) {
                    built[u*n+v]=false;
                    triples[u*n+v].clear();
                }
            }
            search(1,0,false);
        }
        used[root]=false;
        for (int v=0;v<n;++v) if (v!=root && born_at[v]>=0) {
            std::cout<<root<<' '<<v<<' '<<born_at[v];
            for (int i=0;i<=born_at[v];++i) std::cout<<' '<<witness[v][i];
            std::cout<<'\n';
        }
    }
};

int main() {
    int n,order,root_count;
    if (!(std::cin>>n>>order>>root_count) || n<3 || n>1024 || order<3 || order>7 || root_count<1)
        return 2;
    std::vector<int> roots(root_count);
    for (int& r:roots) if (!(std::cin>>r) || r<0 || r>=n) return 2;
    Costs costs(n,std::vector<int>(n));
    for (auto& row:costs) for (int& c:row) if (!(std::cin>>c)||c<0||c>=2*n) return 2;
    MarkedBalls problem(costs);
    for (int r:roots) problem.measure(r,order);
}
