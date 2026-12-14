// First and second bills on a single prepayment relation. Integer ceilings.
// Retain both earlier and newly issued sixes through the local service.
#define ONLY_SUPPORT
#include "../compatible/next.cpp"
#include <fstream>
#include <cstdint>

using I=std::int64_t;
I prices[128][40]{},cap,rho;
I up(I n,I d){assert(n>=0&&d>0);return (n+d-1)/d;}
I account(int size,bool protected_here,bool extra){
    if(protected_here&&size<=8)return 0;
    assert(size>=2&&!(size%2)&&size<=28);
    I val=prices[protected_here?'V':'U'][size];
    assert(val>0);
    if(extra){
        I better=prices[protected_here?'R':'F'][size];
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
constexpr unsigned ISSUE=1u<<20, NEXT=1u<<21;
constexpr int END=26;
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
I bill(const Parts &p,unsigned protected_tag,bool initial,const std::vector<I> *detail=nullptr,bool waive=false) {
    int c=0;
    for(const auto &r:p)if(r.intact&protected_tag)c=r.n;
    if(c==6)return 0;
    assert(!initial||c>=8);
    I sum=0;
    for(unsigned i=0;i<p.size();i++){
        const auto &r=p[i];
        const bool w=r.intact&protected_tag;
        if(w&&waive)continue;
        I z=account(r.n,w,r.intact&~protected_tag);
        if(detail)z=std::min(z,detail->at(i));
        if(initial&&!w&&c>8)z-=z*(4*c-34)/((c-1)*(r.n+c));
        sum+=z;
    }
    return initial?up(1000*sum,rho):sum;
}

struct Record {
    int multiplicity;
    unsigned touched;
    Parts p;
    bool restored;
};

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
                if(u.start<20&&v.start<20&&compatible(context.tree,x,y,u.start,v.start))found=true;
              }
        }
        out.push_back({m,touched,std::move(children),found});
    });
    return out;
}

I next_cost(const Piece &part,const std::vector<Record> &entries,unsigned mark,bool fresh){
    const int s=part.n;
    bool here=part.intact&mark;
    if(here&&s<=8)return 0;
    int total=0,whole=0;
    for(const auto &g:entries)if(g.p.size()==1)whole+=g.multiplicity;
    const bool large=(s==22&&(whole==171||whole==75))||(s==24&&(whole==210||whole==153||whole==110||whole==136||whole==96||whole==60));
    I sum=0;
    for(const auto &g:entries){
        if(g.touched&mark)continue;
        total+=g.multiplicity;
        I val=bill(g.p,mark,false);
        if((fresh?g.restored:splits(g.p,mark,NEXT))){
            if(s<=20)val+=std::min(cap,bill(g.p,NEXT,true));
            if(large)val+=cap;
        }
        sum+=val*g.multiplicity;
    }
    assert(total==pairs(s-(here?6:0)));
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
        if(s.arity==4 && (k==4||k==2)) continue;
        if(k==2 && z==s.complement) continue;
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
        auto p=division(groups,a,b,20,ISSUE,[&](int u,int v){return compatible(tree,a,b,u,v);});
        bool quiet=p.size()>1 && transparent(tree,a,b);
        rows.push_back({a,b,mult,touched,std::move(p),quiet,{}});
    });
    auto total=[&](unsigned mark,bool improve) {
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
                    before.push_back(next_cost(p[j],r.future[j],mark,false));
                    if(lost)after.push_back(next_cost(p[j],r.future[j],ISSUE,true));
                }
            }
            I continuing=bill(p,mark,false,improve?&before:nullptr);
            I acquired=lost?bill(p,ISSUE,true,improve?&after:nullptr,r.silent):0;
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
        I raw=total(mark,false);
        if(raw<=allowance)continue;
        ++rerun;
        I adjusted=total(mark,true);
        if(adjusted<=allowance)continue;
        ++failed;
        bool record=adjusted/(double)allowance>largest;
        largest=std::max(largest,adjusted/(double)allowance);
        if(trace||record)std::cout<<s<<" "<<shapes<<" "<<idx<<" "<<helper<<" "<<allowance<<" "<<raw<<" "<<adjusted<<'\n';
    }
}

int main(int argc,char**argv){
    assert(argc==3||argc==4);
    int s=std::stoi(argv[1]);assert(s>=6&&s<=20&&s%2==0);
    std::ifstream f(argv[2]);std::string key;I value;
    while(f>>key>>value) {
        if(key=="rho")rho=value;
        else if(key=="T")cap=value;
        else if(key!="C")prices[int(key[0])][std::stoi(key.substr(1))]=value;
        assert(value>0&&value<1000000000000LL);
    }
    assert(rho>900&&rho<1000&&cap>0);
    std::cin.sync_with_stdio(false);
    Tree t;
    while(t.read(s)){check(t,argc>3);shapes++;}
    std::cerr<<s<<" descriptions "<<shapes<<" tests "<<checks<<" first "<<n_pay<<" refinements "<<rerun<<" second "<<n_second<<" failed "<<failed<<" max "<<largest<<"\n";
    std::cout<<"[]\n";
    return failed ? 2 : 0;
}
