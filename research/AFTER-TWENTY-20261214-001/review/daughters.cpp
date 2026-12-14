// Audit the two projections on the literal old missing table.
#define main older_size_main
#include "../../OFFERED-RETURNS-20261214-001/sizes/support.cpp"
#undef main

namespace {
using Bits = std::uint64_t;
constexpr int width = 20;
constexpr int words = 1 << (width-6);
using Table = std::array<Bits,words>;
const std::array<Bits,6> high = {0xaaaaaaaaaaaaaaaaULL,0xccccccccccccccccULL,
    0xf0f0f0f0f0f0f0f0ULL,0xff00ff00ff00ff00ULL,0xffff0000ffff0000ULL,
    0xffffffff00000000ULL};

Bits permute(Bits w, int mask) {
    for (int k=0; mask; mask>>=1, ++k) if (mask&1) {
        w = ((w&~high[k])<<(1<<k)) | ((w&high[k])>>(1<<k));
    }
    return w;
}

Bits field(int name, int word) {
    if (name < 6) return high[name];
    return (word & (1<<(name-6))) ? ~Bits(0) : Bits(0);
}

void covers(const Table& before, const Table& two, int kept, bool& answer) {
    Table expanded(two);
    for (int k=0; k<width; ++k) if (!(kept & (1<<k))) {
        if (k<6) {
            for (Bits& w : expanded) w |= permute(w,1<<k);
        } else {
            const int step = 1<<(k-6);
            for (int start=0; start<words; start+=2*step) for (int d=0; d<step; ++d) {
                Bits& u=expanded[start+d];
                Bits& v=expanded[start+d+step];
                u = v = (u|v);
            }
        }
    }
    answer = true;
    for (int i=0; i<words; ++i) if (before[i]&~expanded[i]) { answer=false; break; }
}

int classify_pair(const Table& before, const Table& two, int left, int right) {
    const int flip=(1<<left)|(1<<right);
    bool both=false;
    for (int i=0; i<words; ++i) {
        const Bits equal=~(field(left,i)^field(right,i));
        assert((two[i]&equal)==0);  // the new physical factor is the opposite pair
        if (!both) both=(before[i]&equal&permute(before[i^(flip>>6)],flip&63))!=0;
    }
    return int(both);
}

bool relaxed(const Tree& tree,int site,int sign,int a,int b,int c,int d) {
    std::array<int,max_sites> upwards{};
    for (int i=tree.length-1;i>=0;--i) {
        const auto& s=tree.sites[i];
        unsigned pinned=0, ones=0;
        const bool parent=i>0;
        int port=parent;
        for (int child:s.children) {
            if (upwards[child]!=3) {
                pinned |= 1u<<port;
                if (upwards[child]==2) ones |= 1u<<port;
            }
            ++port;
        }
        int value;
        if (s.kind==1 || i==site) {
            const int target=(s.kind==1 ? (s.degree+1)%2 : 0)^(int(i==site)*sign);
            value=parity_support(pinned,ones,s.arity-std::popcount(pinned)-parent,parent,target);
        } else {
            value=restricted_support(s,pinned,ones,parent,s.port[a]^s.port[b],s.port[c]^s.port[d]);
        }
        if (!value) return false;
        if (parent && s.kind==0 && tree.sites[s.parent].kind==0) value=((value&1)<<1)|(value>>1);
        upwards[i]=value;
    }
    return true;
}

void one(const Tree& tree, const Table& before, int old, bool ingress) {
    Table two;
    for (int v:tree.occupied) for (int w:tree.occupied) {
        if (v>w || (v==w && tree.sites[v].exposed<2)) continue;
        const auto& first=tree.sites[v];
        const auto& second=tree.sites[w];
        const int a=first.first, b=second.first+(v==w);
        if (a==old || second.first==old) continue;
        const int mult=v==w ? pairs(first.exposed) : first.exposed*second.exposed;
        std::vector<std::vector<int>> part(1);
        std::vector<int> representing{a};
        for (int u:tree.occupied) {
            const auto& group=tree.sites[u];
            const int start=group.first+(u==v)+(u==w), stop=group.first+group.exposed;
            if (start==stop) continue;
            int j=0;
            while (j<int(part.size()) && !compatible(tree,a,b,start,representing[j])) ++j;
            if (j==int(part.size())) {part.emplace_back();representing.push_back(start);}
            for (int slot=start; slot<stop; ++slot) part[j].push_back(slot);
        }
        if (part.size()==1) continue;
        const int flip=(1<<a)|(1<<b);
        for (int k=0; k<words; ++k) two[k]=before[k]&permute(before[k^(flip>>6)],flip&63);
        int kept=0, active_pairs=0, pairs_seen=0;
        for (int c:part.front()) kept |= 1<<c;
        bool contained;
        covers(before,two,kept,contained);
        std::vector<int> sizes;
        for (int j=1; j<int(part.size()); ++j) {
            sizes.push_back(int(part[j].size()));
            if (part[j].size()==2) {
                ++pairs_seen;
                active_pairs += classify_pair(before,two,part[j][0],part[j][1]);
            }
        }
        std::sort(sizes.begin(),sizes.end());
        std::cout<<' '<<mult<<'/'<<part.front().size()+6<<'/'<<int(contained)
                 <<'/'<<active_pairs<<'/'<<pairs_seen;
        for (int s:sizes) std::cout<<'/'<<s;
        if (ingress) {
            unsigned possible=0;
            for (int site=0;site<tree.length;++site) {
                bool found=false;
                for (int i=0;!found && i<int(part.size());++i)
                    for (int j=0;!found && j<i;++j)
                        for (int c:part[i]) {
                            if (found) break;
                            for (int d:part[j]) if (relaxed(tree,site,0,a,b,c,d) ||
                                                    relaxed(tree,site,1,a,b,c,d)) {
                                found=true;
                                break;
                            }
                        }
                if (found) possible |= 1u<<site;
            }
            std::cout<<':'<<a<<'/'<<b<<'/'<<possible;
        }
    }
    std::cout<<'\n';
}
}

int main(int argc,char** argv) {
    static_assert(std::endian::native==std::endian::little);
    std::ios::sync_with_stdio(false);
    Table before;
    Tree tree;
    for (int old; (old=std::cin.get())!=EOF; ) {
        const bool ok=tree.read(width);
        assert(ok);
        std::cin.read(reinterpret_cast<char*>(before.data()),sizeof(before));
        assert(std::cin.gcount()==sizeof(before));
        one(tree,before,old-1,argc==2 && std::string(argv[1])=="ingress");
    }
}
