// Adapter for independently checking the tables and integer bills of two.cpp.
#include "two_under_audit.inc"
#undef main

void print_group(const Group &g) {
    std::cout << '[' << g.start << ',' << g.n << ',' << g.flag << ']';
}

void print_parts(const Parts &parts) {
    std::cout << '[';
    for (unsigned i=0;i<parts.size();++i) {
        if (i) std::cout << ',';
        const auto &piece=parts[i];
        std::cout << '[' << piece.n << ',' << piece.intact << ",[";
        for (unsigned j=0;j<piece.members.size();++j) {
            if (j) std::cout << ',';
            print_group(piece.members[j]);
        }
        std::cout << "]]";
    }
    std::cout << ']';
}

std::vector<Group> get_groups(const Tree &tree) {
    std::vector<Group> groups;
    for (int j:tree.occupied) {
        const auto &s=tree.sites[j];
        const bool full=std::find(tree.protected_sites.begin(),tree.protected_sites.end(),j)!=tree.protected_sites.end();
        groups.push_back({s.first,s.exposed,full ? 1u<<j : 0u});
    }
    return groups;
}

Parts first_parts(const Tree &tree,const std::vector<Group> &groups,int a,int b) {
    return division(groups,a,b,20,ISSUE,[&](int u,int v){return compatible(tree,a,b,u,v);});
}

void display(const Tree &tree,int a,int b) {
    auto groups=get_groups(tree);
    Parts first=first_parts(tree,groups,a,b);
    const Second context{a,b,tree};
    std::cout << "{\"first\":";
    print_parts(first);
    std::cout << ",\"transparent\":" << (first.size()>1&&transparent(tree,a,b)) << ",\"pieces\":[";
    for (unsigned i=0;i<first.size();++i) {
        if (i) std::cout << ',';
        const auto &piece=first[i];
        auto rows=all_seconds(context,piece);
        const bool even=std::all_of(rows.begin(),rows.end(),[](const auto &r){
            return std::all_of(r.p.begin(),r.p.end(),[](const auto &p){return p.n%2==0;});
        });
        std::cout << "{\"seconds\":[";
        unsigned index=0;
        orbit(piece.members,[&](int x,int y,int m,unsigned touched){
            if (index) std::cout << ',';
            const auto &r=rows.at(index++);
            assert(r.multiplicity==m && r.touched==touched);
            std::cout << '[' << x << ',' << y << ',' << m << ',' << touched << ',' << r.restored << ',';
            print_parts(r.p);
            std::cout << ']';
        });
        if (!even) {
            std::cout << "],\"estimates\":[]}";
            continue;
        }
        std::cout << "],\"estimates\":[[0,0," << next_cost(piece,rows,0,false)
                  << "],[" << ISSUE << ",1," << next_cost(piece,rows,ISSUE,true) << ']';
        for (int s:tree.protected_sites)
            std::cout << ",[" << (1u<<s) << ",0," << next_cost(piece,rows,1u<<s,false) << ']';
        std::cout << "]}";
    }
    std::cout << "]}\n";
}

void find_case(int width,bool quiet) {
    long long seen=0;
    Tree tree;
    bool found=false;
    while(tree.read(width)) {
        if (found) continue;
        const auto groups=get_groups(tree);
        orbit(groups,[&](int a,int b,int,unsigned){
            if (found) return;
            const auto parts=first_parts(tree,groups,a,b);
            if (quiet) {
                if (parts.size()>1 && transparent(tree,a,b)) {
                    std::cout << seen << ' ' << a << ' ' << b << '\n';
                    found=true;
                }
                return;
            }
            const Second context{a,b,tree};
            for (const auto &piece:parts) {
                const auto second=all_seconds(context,piece);
                if (std::any_of(second.begin(),second.end(),[](const auto &r){return r.restored;})) {
                    std::cout << seen << ' ' << a << ' ' << b << '\n';
                    found=true;
                    return;
                }
            }
        });
        ++seen;
    }
}

int main(int argc,char **argv) {
    assert(argc==3);
    int width=std::stoi(argv[1]);
    std::cin.sync_with_stdio(false);
    const std::string mode=argv[2];
    if (mode=="find" || mode=="quiet") {
        find_case(width,mode=="quiet");
        return 0;
    }
    std::ifstream file(argv[2]);
    for (std::string key;file>>key;) {
        I val;
        file>>val;
        if (key=="rho") rho=val;
        else if (key=="T") cap=val;
        else if (key!="C") prices[int(key[0])][std::stoi(key.substr(1))]=val;
    }
    assert(cap && rho);
    Tree tree;
    for (int a;(a=std::cin.get())!=EOF;) {
        int b=std::cin.get();
        assert(b!=EOF && tree.read(width));
        display(tree,a-1,b-1);
    }
}
