// Second-service support by at most eight orientations on the original sites.
#define main previous_support_main
#include "../../OFFERED-RETURNS-20261214-001/sizes/support.cpp"
#undef main

struct Slots {
    std::vector<int> letters;
    int mark;
};
struct Second {
    int a,b; // The first payment on the original twenty.
    const Tree& tree;

    unsigned port(const Site& s,int x) const {
        // Each of the first fresh six represents the same restored input.
        return s.port[x>=20?a:x];
    }

    bool supports(int x,int y,int z,int w) const {
        std::array<int,max_sites> messages{};
        for(int loc=tree.length-1;loc>=0;--loc) {
            const auto& site=tree.sites[loc];
            const bool parent=loc>0;
            unsigned fixed=0,ones=0;
            int pos=parent;
            for(int ch:site.children) {
                if(messages[ch]!=3) {
                    fixed|=1u<<pos;
                    if(messages[ch]==2) ones|=1u<<pos;
                }
                ++pos;
            }
            const int free=site.arity-std::popcount(fixed)-parent;
            int allowed=parity_support(fixed,ones,free,parent,site.kind==0?0:(site.degree+1)%2);
            if(site.kind==0) {
                std::array<unsigned,16> holes{};
                int count=1;
                // Translate the two old holes by the three orientation changes.
                const std::array<unsigned,4> shifts{site.complement,site.port[a]^site.port[b],
                                               port(site,x)^port(site,y),port(site,z)^port(site,w)};
                for(unsigned mask:shifts) {
                    if(std::find(holes.begin(),holes.begin()+count,mask)!=holes.begin()+count) continue;
                    for(int j=0;j<count;++j) holes[count+j]=holes[j]^mask;
                    count*=2;
                }
                const int choices=free?1<<(free-1):1;
                if(choices<=count) {
                    int bad[2]{};
                    for(int i=0;i<count;++i) if((holes[i]&fixed)==ones)
                        ++bad[parent ? holes[i]&1u : 0u];
                    if(bad[0]>=choices) allowed &= ~1;
                    if(bad[1]>=choices) allowed &= ~2;
                }
            }
            if(!allowed) return false;
            if(parent && site.kind==0 && tree.sites[site.parent].kind==0)
                allowed=((allowed&1)<<1)|(allowed>>1);
            messages[loc]=allowed;
        }
        return true;
    }
};

#ifndef ONLY_SUPPORT
Slots remain(const Slots& group,int x,int y) {
    Slots result=group;
    std::erase_if(result.letters,[&](int v){return v==x||v==y;});
    if(result.letters.size()!=group.letters.size()) result.mark=0;
    return result;
}

using Layout=std::vector<std::pair<int,int>>;

void figure(int id,const Tree& tree,int previous,int extra) {
    std::vector<Slots> before;
    for(int u:tree.occupied) {
        const auto& site=tree.sites[u];
        Slots group{{},(site.first==previous?1:0)|(site.first==extra?4:0)};
        for(int k=0;k<site.exposed;++k) group.letters.push_back(site.first+k);
        before.push_back(group);
    }
    for(int i=0;i<int(before.size());++i) for(int j=i;j<int(before.size());++j) {
        const int r=before[i].letters.size(), s=before[j].letters.size();
        if(i==j && r<2) continue;
        if((before[i].mark|before[j].mark)&1) continue;
        const int a=before[i].letters[0], b=before[j].letters[i==j];
        const int count=i==j ? pairs(r) : r*s;
        std::vector<Slots> large{{{20,21,22,23,24,25},2}};
        int size=6;
        for(const auto& group:before) {
            auto left=remain(group,a,b);
            if(left.letters.empty() || !compatible(tree,a,b,a,left.letters[0])) continue;
            size+=left.letters.size();
            large.push_back(std::move(left));
        }
        if(size!=22 && size!=24) continue;
        int initial=0;
        for(const auto& g:large) initial|=g.mark;
        const Second next{a,b,tree};
        std::map<Layout,int> counts;
        for(int u=0;u<int(large.size());++u) for(int v=u;v<int(large.size());++v) {
            const int l=large[u].letters.size(), k=large[v].letters.size();
            if(u==v && l<2) continue;
            const int x=large[u].letters[0], y=large[v].letters[u==v];
            assert(next.supports(x,y,x,y));
            std::vector<int> representatives{x};
            Layout parts{{6,8}};
            for(const auto& g:large) {
                auto left=remain(g,x,y);
                if(left.letters.empty()) continue;
                const int e=left.letters[0];
                int index=0;
                while(index<int(parts.size()) && !next.supports(x,y,e,representatives[index])) ++index;
                if(index==int(parts.size())) {parts.emplace_back(0,0);representatives.push_back(e);}
                parts[index].first+=left.letters.size();
                parts[index].second|=left.mark;
            }
            std::sort(parts.begin(),parts.end());
            counts[parts]+=u==v ? pairs(l) : l*k;
        }
        std::cout << '[' << id << ',' << a << ',' << b << ',' << count << ',' << size << ',' << initial << ",[";
        int total=0;
        for(const auto& [layout,multiplicity]:counts) {
            if(total) std::cout << ',';
            total+=multiplicity;
            std::cout << '[' << multiplicity << ",[";
            bool start=true;
            for(auto [q,mask]:layout) {
                if(!std::exchange(start,false)) std::cout << ',';
                std::cout << '[' << q << ',' << mask << ']';
            }
            std::cout << "]]";
        }
        assert(total==pairs(size));
        std::cout << "]]\n";
    }
}

int main() {
    std::cin.sync_with_stdio(false);
    Tree tree;
    int id=0;
    for(;;++id) {
        const int old=std::cin.get();
        if(old==EOF) break;
        const int extra=std::cin.get();
        assert(extra!=EOF && tree.read(20));
        figure(id,tree,old-1,extra-1);
    }
}
#endif  // ONLY_SUPPORT
