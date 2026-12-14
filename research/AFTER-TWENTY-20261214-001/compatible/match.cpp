// Exact inverse lookup for four stored schedules. Reuse the frozen local
// parity-support test rather than materializing every size-twenty relation.
#define main previous_support_main
#include "../../OFFERED-RETURNS-20261214-001/sizes/support.cpp"
#undef main

#include <fstream>

struct Target {
    std::string tag;
    Counts counts;
};

struct Candidate {
    const Target* target;
    int mark;
    Counts left;
};

struct Payment {
    int i, j, multiplicity;
};

void emit_shape(const Tree& tree, int i) {
    const auto& site = tree.sites[i];
    std::cout << '[' << site.mass << ',' << site.kind << ',' << site.exposed << ",[";
    bool first = true;
    for (int next : site.children) {
        if (!std::exchange(first,false)) std::cout << ',';
        emit_shape(tree,next);
    }
    std::cout << "]]";
}

void match(const Tree& tree, const std::vector<Target>& targets) {
    std::vector<Candidate> live;
    for (const auto& target : targets) {
        if (target.tag == "V" || target.tag == "R") {
            for (int loc : tree.protected_sites) live.push_back({&target,loc,target.counts});
        } else {
            live.push_back({&target,-1,target.counts});
        }
    }
    std::vector<Payment> payments;
    for (int i : tree.occupied) for (int j : tree.occupied) {
        const int x = tree.sites[i].exposed, y = tree.sites[j].exposed;
        if (i < j || (i == j && x >= 2))
            payments.push_back({i,j,i==j ? pairs(x) : x*y});
    }
    std::sort(payments.begin(), payments.end(), [](const Payment& x, const Payment& y){
        return x.multiplicity > y.multiplicity;
    });
    std::vector<int> belongs(tree.length);
    std::vector<Part> parts;
    for (const auto& [i,j,n] : payments) {
        if (live.empty()) return;
        const int a = tree.sites[i].first, b = tree.sites[j].first + (i==j);
        parts.clear();
        parts.push_back({a,6,0});
        for (int u : tree.occupied) {
            const auto& site = tree.sites[u];
            const int used=(u==i)+(u==j), old=site.exposed-used;
            if (!old) continue;
            const int representative=site.first+used;
            int group=0;
            while (group<int(parts.size()) && !compatible(tree,a,b,representative,parts[group].representative))
                ++group;
            if (group==int(parts.size())) parts.push_back({representative,0,0});
            parts[group].size+=old;
            parts[group].old+=old;
            belongs[u]=group;
        }
        std::erase_if(live,[&](Candidate& x) {
            if (x.mark==i || x.mark==j) return false;
            const int marked=x.mark<0 ? -1 : belongs[x.mark];
            std::vector<int> rest;
            int positives=0;
            for (int g=0;g<int(parts.size());++g) {
                if (parts[g].old>6*(g==marked)) ++positives;
                if (g!=0 && g!=marked) rest.push_back(parts[g].size);
            }
            std::sort(rest.begin(),rest.end());
            const Outcome key{positives>=2,marked<0?0:parts[marked].size,
                              marked==0?0:parts[0].size,std::move(rest)};
            auto h=x.left.find(key);
            if (h==x.left.end() || h->second<n) return true;
            h->second-=n;
            return false;
        });
    }
    for (const auto& x : live) {
        for (const auto& [key,count] : x.left) assert(count==0);
        std::cout << "[\"" << x.target->tag << "\"," << (x.mark<0?-1:tree.sites[x.mark].first)
                  << ',' << tree.protected_sites.size() << ',';
        emit_shape(tree,0);
        std::cout << "]\n";
    }
}

int main(int argc,char** argv) {
    assert(argc==2);
    std::ifstream definitions(argv[1]);
    std::vector<Target> targets;
    std::string tag;
    int k;
    while (definitions >> tag >> k) {
        Target target{tag,{}};
        for (int i=0;i<k;++i) {
            int loss,old,fresh,count,num;
            definitions >> loss >> old >> fresh >> count >> num;
            std::vector<int> rest(num);
            for (int& r: rest) definitions >> r;
            target.counts[{loss,old,fresh,rest}]=count;
        }
        targets.push_back(std::move(target));
    }
    assert(targets.size()==4);
    std::cin.sync_with_stdio(false);
    Tree tree;
    int descriptions=0;
    while (tree.read(20)) { match(tree,targets); ++descriptions; }
    std::cerr << descriptions << " descriptions scanned\n";
}
