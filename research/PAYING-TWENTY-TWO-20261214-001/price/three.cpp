// Three compatible services, including single-omission controls.
// Extends OFFERED-RETURNS/sizes/support.cpp and AFTER-TWENTY/estimate/two.cpp.
// Original coordinates are 0..21. The successive sixes start at 22, 28, 34.
// A bit marking an intact site is separate from every physical coordinate.
#ifdef NDEBUG
#error Assertions must be enabled for this certificate
#endif
// Exact parity supports for a paid pair and one proposed surviving pair.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

namespace {
constexpr int max_width = 22;
constexpr int max_sites = max_width;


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
            assert(std::popcount(s.complement)!=2);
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

int pairs(int n){return n*(n-1)/2;}
}
template<bool TwoPrior>
struct History {
    int a,b;
    const Tree& tree;
    int u=-1,v=-1;


    unsigned port(const Site& s,int x) const {
        // Each of the first fresh six represents the same restored input.
        if constexpr(TwoPrior) if(x>=28)x=u;
        return s.port[x>=22?a:x];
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
                std::array<unsigned,32> holes{};
                int count=1;
                // Translate the two old holes by the payment and watch orientations.
                const std::array<unsigned,5> shifts{site.complement,site.port[a]^site.port[b],
                                               (TwoPrior ? port(site,u)^port(site,v) : 0u),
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



using Second=History<false>;
using Third=History<true>;
using I=std::int64_t;
I prices[128][40]{},cap,rho;
I up(I n,I d){assert(n>=0&&d>0);return (n+d-1)/d;}
I account(int size,bool protected_here,bool extra){
    if(protected_here&&size<=8)return 0;
    assert(size>=2&&!(size%2)&&size<=34);
    I val=prices[int(protected_here?'V':'U')][size];
    assert(val>0);
    if(extra){
        I better=prices[int(protected_here?'R':'F')][size];
        if(better){assert(better<=val);return better;}
    }
    return val;
}

struct Group {int start,n; unsigned flag;};
struct Piece{
    int rep,n;
    unsigned intact;
    std::vector<Group> members;
};
using Parts=std::vector<Piece>;
constexpr unsigned ISSUE=1u<<22, NEXT=1u<<23;
constexpr int END=28;
long long n_second=0,n_pay=0;

template<class Test>
Parts division(const std::vector<Group>& groups,int a,int b,int fresh,unsigned tag,Test fits){
    Parts parts{{a,6,tag,{{fresh,6,tag}}}};
    for(auto g:groups){
        int count=(g.start==a)+(g.start==b)+(b==a+1&&g.start==a&&g.n>=2);
        if(count){
            g.start+=count;
            g.n-=count;
            g.flag=0;
            if(!g.n)continue;
        }
        unsigned k=0;
        while(k<parts.size()&&!fits(g.start,parts[k].rep))k++;
        if(k==parts.size())parts.push_back({g.start,0,0,{}});
        auto &r=parts[k];
        r.members.push_back(g);r.n+=g.n;r.intact|=g.flag;
    }
    return parts;
}
template<class Do>
void orbit(const std::vector<Group>& groups,Do pay) {
    for(unsigned i=0;i<groups.size();++i) for(unsigned j=i;j<groups.size();++j){
        auto &p=groups[i],&q=groups[j];
        if(i==j&&p.n==1)continue;
        pay(p.start,q.start+(i==j),i==j?pairs(p.n):p.n*q.n,p.flag|q.flag);
    }
}

bool splits(const Parts &p,unsigned excluded,unsigned newest) {
    int k=0;
    for(const auto &r:p) k+=r.n>6*((bool)(r.intact&excluded)+(bool)(r.intact&newest));
    return k>=2;
}
I bill(const Parts &p,unsigned protected_tag,bool initial,const std::vector<I> *detail=nullptr,bool waive=false,const Tree* t=nullptr,int x=0,int y=0) {
    int c=0;
    for(const auto &r:p)if(r.intact&protected_tag)c=r.n;
    if(c==6)return 0;
    assert(!initial||c>=8);
    I sum=0;
    for(unsigned i=0;i<p.size();i++){
        const auto &r=p[i];
        const bool w=r.intact&protected_tag;
        if(w&&waive)continue;
        // Only the original tree is used to identify sterile weight-two arms.
        if(t&&!w) {
            bool inert=false;
            for(int j=0;j<t->length;++j) {
                const auto &v=t->sites[j];
                if(v.kind || v.arity!=4 || v.complement!=15)continue;
                const unsigned along=v.port[x]^v.port[y];
                if(along && !(along&v.port[r.rep])){inert=true;break;}
            }
            if(inert)continue;
        }
        I z=account(r.n,w,r.intact&~protected_tag);
        if(detail)z=std::min(z,detail->at(i));
        // The extra killing rate on a separated arm, used only at issue.
        if(initial&&!w&&c>8)z-=z*(6*c-48)/((c-1)*(r.n+c));
        sum+=z;
    }
    return initial?std::max<I>(1,up(1000*sum,rho)):sum;
}

struct Record {
    int multiplicity;
    unsigned touched;
    Parts p;
    bool restored;
    int x,y;
    bool quiet;
};

// For two original inputs the later payment may be moved before the
// earlier local services. Its internal account can then be known sterile.
bool transparent(const Tree&,int,int);
std::vector<Record> all_seconds(const Second& context,const Piece& part){
    std::vector<Record> out;
    orbit(part.members,[&](int x,int y,int m,unsigned touched){
        ++n_second;
        Parts children=division(part.members,x,y,END,NEXT,[&](int a,int b){return context.supports(x,y,a,b);});
        // Omission of the first birth. A restored watch cannot contain a missing input.
        bool found=false;
        if(!(touched&ISSUE)&&splits(children,ISSUE,NEXT)){
            for(unsigned i=0;i<children.size()&&!found;i++)for(unsigned j=i+1;j<children.size()&&!found;j++)
              for(const auto &u:children[i].members)for(const auto &v:children[j].members){
                if(u.start<22&&v.start<22&&compatible(context.tree,x,y,u.start,v.start))found=true;
              }
        }
        out.push_back({m,touched,std::move(children),found,x,y,x<22&&y<22&&transparent(context.tree,x,y)});
    });
    return out;
}

bool listed(int s,int whole) {return (s==26&&(whole==253||whole==105||whole==121))||(s==24&&(whole==210||whole==153||whole==110||whole==136||whole==96||whole==60))||
        (s==28&&(whole==150||whole==126||whole==98||whole==152||whole==166||whole==206||
                  whole==160||whole==231||whole==300));}

I next_cost(const Piece &part,const std::vector<Record> &entries,unsigned mark,bool fresh){
    const int s=part.n;
    bool here=part.intact&mark;
    if(here&&s<=8)return 0;
    int total=0,whole=0;
    for(const auto &g:entries)if(g.p.size()==1)whole+=g.multiplicity;
    const bool large=listed(s,whole);
    I sum=0;
    for(const auto &g:entries){
        if(g.touched&mark)continue;
        total+=g.multiplicity;
        I val=bill(g.p,mark,false);
        if((fresh?g.restored:splits(g.p,mark,NEXT))){
            if(s<=22)val+=std::min(cap,bill(g.p,NEXT,true,nullptr,g.quiet));
            if(large)val+=cap;
        }
        sum+=val*g.multiplicity;
    }
    assert(total==pairs(s-(here?6:0)));
    return up(sum,here?pairs(s):(s+8)*(s-1)/2);
}

// One more compatible service. 'prior' is the service that produced the
// second six, 'ctx' the original first service. Both are fixed throughout.
constexpr unsigned LAST=1u<<24;
long long n_third=0,n_refined=0;

I further(const Second& ctx,const Record& prior,const Piece& part,unsigned mark,bool fresh) {
    bool here=(part.intact&mark)!=0;
    const int s=part.n;
    if(here&&s<=8)return 0;
    I sum=0,maybe=0;
    int whole=0,count=0;
    Third context{ctx.a,ctx.b,ctx.tree,prior.x,prior.y};
    orbit(part.members,[&](int x,int y,int m,unsigned touched){
        ++n_third;
        Parts children=division(part.members,x,y,34,LAST,[&](int z,int w){return context.supports(x,y,z,w);});
        if(children.size()==1)whole+=m;
        if(touched&mark)return;
        count+=m;
        sum+=m*bill(children,mark,false);
        if(!splits(children,mark,LAST)||s>28)return;
        if(!fresh && mark==ISSUE) {
            // First payment absent, second service retained on original
            // inputs and its six renamed to the checker's first new slots.
            assert(prior.x<22&&prior.y<22);
            auto map=[](int a){assert(a<22||(a>=28&&a<34));return (a>=28?a-6:a);};
            Second alone{prior.x,prior.y,ctx.tree};
            bool found=false;
            for(unsigned i=0;i<children.size()&&!found;i++)for(unsigned j=i+1;j<children.size()&&!found;j++)
             for(const auto &u:children[i].members)for(const auto &v:children[j].members)
              if((u.start<22||(u.start>=28&&u.start<34))&&(v.start<22||(v.start>=28&&v.start<34))
                &&alone.supports(map(x),map(y),map(u.start),map(v.start)))found=true;
            if(!found)return;
        }
        if(fresh){
            // Omit only the second payment. Keep this third on its same pair.
            assert(mark==NEXT&&x<28&&y<28);
            bool found=false;
            for(unsigned i=0;i<children.size()&&!found;i++)for(unsigned j=i+1;j<children.size()&&!found;j++)
             for(const auto &u:children[i].members)for(const auto &v:children[j].members)
              if(u.start<28&&v.start<28&&ctx.supports(x,y,u.start,v.start))found=true;
            if(!found)return;
        }
        maybe+=m*(s<=22?std::min(cap,bill(children,LAST,true,nullptr,x<22&&y<22&&transparent(ctx.tree,x,y))):cap);
    });
    assert(count==pairs(s-(here?6:0)));
    if(s<=22||listed(s,whole))sum+=maybe;
    return up(sum,here?pairs(s):(s+8)*(s-1)/2);
}

I refine(const Second& ctx,const Piece& part,const std::vector<Record>& entries,unsigned mark,bool fresh){
    bool here=(part.intact&mark)!=0;
    const int s=part.n;
    if(here&&s<=8)return 0;
    int whole=0;
    for(const auto &g:entries)if(g.p.size()==1)whole+=g.multiplicity;
    // Distinguish the full distributions at the two ambiguous signatures.
    bool candidate=listed(s,whole);
    if(s==24&&(whole==60||whole==96)){
        int three=0,six=0,twelve=0;
        for(const auto &g:entries){
            std::vector<int> sizes;
            for(const auto &p:g.p)sizes.push_back(p.n);
            std::sort(sizes.begin(),sizes.end());
            if(sizes==std::vector<int>{6,6,16})three+=g.multiplicity;
            if(sizes==std::vector<int>{6,22})six+=g.multiplicity;
            if(sizes==std::vector<int>{12,16})twelve+=g.multiplicity;
        }
        candidate=whole==60 ? three==216 : (six==144&&twelve==36);
    }
    I sum=0;
    for(const auto &g:entries) {
        if(g.touched&mark)continue;
        bool hit=fresh?g.restored:splits(g.p,mark,NEXT);
        std::vector<I> cont,issue;
        for(const auto &p:g.p){
            cont.push_back(further(ctx,g,p,mark,false));
            if(hit&&s<=22)issue.push_back(further(ctx,g,p,NEXT,true));
        }
        I v=bill(g.p,mark,false,&cont);
        if(hit){
            if(s<=22)v+=std::min(cap,bill(g.p,NEXT,true,&issue,g.quiet));
            if(candidate)v+=cap;
        }
        sum+=g.multiplicity*v;
    }
    return up(sum,here?pairs(s):(s+8)*(s-1)/2);
}

struct First {
    int a,b,m;
    unsigned touched;
    Parts children;
    bool silent;
    std::vector<std::vector<Record>> future;
};

// No new restriction on surviving names in the part with the new six if
// each restrictive site on the route transmits through parity, a single
// zero, or exactly two ones. See the proof before using this classification.
bool transparent(const Tree &tree,int a,int b) {
    for(int j=0;j<tree.length;j++) {
        const auto &s=tree.sites[j];
        if(s.kind) continue;
        unsigned z=s.port[a]^s.port[b];
        if(!z) continue;
        if(s.arity==3) continue;
        int k=std::popcount(s.complement);
        if(s.arity==4 && k==4) continue;
        return false;
    }
    return true;
}


long long checks=0,rerun=0,failed=0,shapes=0;
double largest=0;
void check(const Tree &tree,int trace) {
    const int s=tree.width;
    std::vector<Group> groups;
    for(int i:tree.occupied){
        auto const &r=tree.sites[i];
        bool full=std::find(tree.protected_sites.begin(),tree.protected_sites.end(),i)!=tree.protected_sites.end();
        groups.push_back({r.first,r.exposed,full?1u<<i:0});
    }
    std::vector<First> rows;
    orbit(groups,[&](int a,int b,int mult,unsigned touched){
        ++n_pay;
        auto p=division(groups,a,b,22,ISSUE,[&](int u,int v){return compatible(tree,a,b,u,v);});
        bool quiet=p.size()>1 && transparent(tree,a,b);
        rows.push_back({a,b,mult,touched,std::move(p),quiet,{}});
    });
    // 0 returns to the base estimates, 1 or 2 follow that many extra services.
    auto total=[&](unsigned mark,int improve) {
        int count=0;
        I sum=0;
        for(auto &r:rows) {
            if(mark&r.touched)continue;
            count+=r.m;
            auto &p=r.children;
            bool lost=splits(p,mark,ISSUE);
            std::vector<I> before,after;
            if(improve) {
                if(r.future.empty()){
                    Second ctx{r.a,r.b,tree};
                    for(const auto &piece:p)r.future.push_back(all_seconds(ctx,piece));
                }
                for(unsigned j=0;j<p.size();j++){
                    Second ctx{r.a,r.b,tree};
                    before.push_back(improve==2?refine(ctx,p[j],r.future[j],mark,false):next_cost(p[j],r.future[j],mark,false));
                    if(lost)after.push_back(improve==2?refine(ctx,p[j],r.future[j],ISSUE,true):next_cost(p[j],r.future[j],ISSUE,true));
                }
            }
            I continuing=bill(p,mark,false,improve?&before:nullptr);
            I acquired=lost?bill(p,ISSUE,true,improve?&after:nullptr,r.silent,&tree,r.a,r.b):0;
            if(acquired>cap) {
                std::cerr<<"cap violated "<<acquired<<' '<<cap<<' '<<shapes<<'\n';std::exit(7);
            }
            sum+=r.m*(continuing+acquired);
        }
        assert(count==pairs(s-(mark?6:0)));
        return sum;
    };
    for(int idx=-1;idx<int(tree.protected_sites.size());idx++){
        unsigned mark=idx<0?0:1u<<tree.protected_sites[idx];
        if(mark&&s<=8)continue; // At a whole eight the first service ends the comparison.
        bool helper=tree.protected_sites.size()>unsigned(idx>=0);
        ++checks;
        I allowance=account(s,mark,helper)*(mark?pairs(s):(s+8)*(s-1)/2);
        I raw=total(mark,0);
        if(raw<=allowance)continue;
        ++rerun;
        I adjusted=total(mark,1);
        if(adjusted<=allowance)continue;
        ++n_refined;
        adjusted=total(mark,2);
        if(adjusted<=allowance)continue;
        ++failed;
        bool record=adjusted/(double)allowance>largest;
        largest=std::max(largest,adjusted/(double)allowance);
        if(trace||record)std::cout<<s<<" "<<shapes<<" "<<idx<<" "<<helper<<" "<<allowance<<" "<<raw<<" "<<adjusted<<'\n';
    }
}

int main(int argc,char**argv){
    assert(argc==3||argc==4);
    int s=std::stoi(argv[1]);assert(s>=6&&s<=22&&s%2==0);
    std::ifstream f(argv[2]);std::string key;I value;
    while(f>>key>>value) {
        if(key=="rho")rho=value;
        else if(key=="T")cap=value;
        else if(key!="C")prices[int(key[0])][std::stoi(key.substr(1))]=value;
        assert(value>0&&value<1000000000LL);
    }
    assert(rho>900&&rho<1000&&cap>0);
    std::cin.sync_with_stdio(false);
    Tree t;
    while(t.read(s)){check(t,argc>3);shapes++;}
    std::cerr<<s<<" descriptions "<<shapes<<" tests "<<checks<<" first "<<n_pay<<" refinements "<<rerun<<" second "<<n_second<<" deeper "<<n_refined<<" third "<<n_third<<" failed "<<failed<<" max "<<largest<<"\n";
    std::cout<<"[]\n";
    return failed ? 2 : 0;
}

