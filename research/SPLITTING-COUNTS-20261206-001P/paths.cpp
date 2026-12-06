// Verify named cuts and lower bounds by routes on original names, one cell per process.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <queue>
#include <set>
#include <vector>
using namespace std;

struct Arc {int end, capacity, reverse, original;};
struct Routes {
    vector<vector<Arc>> arc;
    vector<int> predecessor, which;
    Routes(int n): arc(n), predecessor(n), which(n) {}
    void connect(int a, int b) {
        Arc forward{b,1,(int)arc[b].size(),1}, backward{a,0,(int)arc[a].size(),0};
        arc[a].push_back(forward); arc[b].push_back(backward);
    }
    bool walk(int s, int t, bool decompose) {
        fill(predecessor.begin(),predecessor.end(),-1); predecessor[s]=s;
        vector<int> queue{s};
        for(size_t pos=0; pos<queue.size() && predecessor[t]<0; ++pos) {
            int v=queue[pos];
            for(size_t j=0;j<arc[v].size();++j) {
                const auto &a=arc[v][j];
                if(predecessor[a.end]>=0 || (decompose ? !(a.original && a.capacity==0) : a.capacity==0)) continue;
                predecessor[a.end]=v; which[a.end]=(int)j; queue.push_back(a.end);
                if(a.end==t) break;
            }
        }
        if(predecessor[t]<0) return false;
        for(int v=t;v!=s;v=predecessor[v]) {
            auto &a=arc[predecessor[v]][which[v]]; auto &back=arc[v][a.reverse];
            if(decompose) {++a.capacity; --back.capacity;} else {--a.capacity; ++back.capacity;}
        }
        return true;
    }
};
vector<int> list_in() {int k;cin>>k;vector<int> a(k);for(int &x:a) cin>>x;return a;}

int main() {
    ios_base::sync_with_stdio(false); cin.tie(nullptr);
    int n,m,records;cin>>n>>m>>records;
    vector<vector<int>> written(m), adj(n); vector<bool> present(n);
    for(auto &row:written) {row=list_in();for(int a:row) {present[a]=true;for(int b:row) if(a!=b) adj[a].push_back(b);}}
    for(auto &a:adj){sort(a.begin(),a.end());a.erase(unique(a.begin(),a.end()),a.end());}
    for(int i=0;i<records;++i) {
        auto left=list_in(), right=list_in(), cut=list_in(), direct_claim=list_in(); int save;cin>>save;
        vector<int> tag(n); for(int a:left) tag[a]=1; for(int a:right) tag[a]+=2;
        assert(count(tag.begin(),tag.end(),3)==1);
        vector<bool> starts(n),ends(n),removed(n),seen(n); vector<int> queue, direct;
        for(int j=0;j<m;++j) {bool l=false,r=false; for(int x:written[j]){l|=tag[x]==1;r|=tag[x]==2;}
            if(l&&r) direct.push_back(j);
            for(int x:written[j]) if(tag[x]==0) {starts[x]=starts[x]||l;ends[x]=ends[x]||r;}
        }
        assert(direct==direct_claim);
        for(int x:cut) {assert(present[x]&&tag[x]==0&&!removed[x]);removed[x]=true;}
        for(int v=0;v<n;++v) if(starts[v]&&!removed[v]) {seen[v]=true;queue.push_back(v);}
        for(size_t j=0;j<queue.size();++j){int v=queue[j];assert(!ends[v]);for(int w:adj[v]) if(tag[w]==0 && !seen[w] && !removed[w]){seen[w]=true;queue.push_back(w);}}
        const int S=2*n,T=S+1;Routes network(T+1); vector<vector<int>> paths;
        vector<bool> remaining(n); int mandatory=0;
        for(int v=0;v<n;++v) if(present[v] && !tag[v]) {
            if(starts[v]&&ends[v]) {assert(removed[v]);paths.push_back({v});++mandatory;}
            else {remaining[v]=true; network.connect(2*v,2*v+1); if(starts[v]) network.connect(S,2*v);if(ends[v])network.connect(2*v+1,T);}
        }
        for(int v=0;v<n;++v)if(remaining[v]) for(int w:adj[v])if(remaining[w]) network.connect(2*v+1,2*w);
        int flow=0;while(network.walk(S,T,false))++flow;
        assert((int)cut.size()==flow+mandatory);
        vector<bool> used(n);for(auto &p:paths) used[p[0]]=true;
        for(int k=0;k<flow;++k) {
            assert(network.walk(S,T,true)); vector<int> path;
            for(int v=network.predecessor[T];v!=S;v=network.predecessor[v])if(v%2==0){int x=v/2;assert(!used[x]&&remaining[x]);used[x]=true;path.push_back(x);}
            reverse(path.begin(),path.end()); assert(starts[path.front()] && ends[path.back()]);
            for(size_t j=1;j<path.size();++j) assert(binary_search(adj[path[j]].begin(),adj[path[j]].end(),path[j-1]));
            paths.push_back(path);
        }
        cout<<flow+mandatory<<' '<<mandatory<<' '<<(!direct.empty());
        if(save) for(auto &path:paths){cout<<' '<<path.size();for(int x:path)cout<<' '<<x;}
        cout<<'\n';
    }
    assert(cin.good());
}
