// Integer version of TWO-RETURNS-20261215-001/finite/pool.py's independent
// category menu. The third private L service now advances to a continuing state.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

using Value = std::int64_t;
constexpr Value scale = 10000000000LL;
enum Role { L, G1, G2, C, U, Other, roles };
using State = std::array<int,4>;  // L stage, original C count, retained group sizes
using Row = std::vector<Value>;

class Menus {
    std::vector<State> states_;
    std::map<State,int> indices_;
    std::vector<std::array<std::array<int,roles>,roles>> update_;

    State updated(State s, int a, int z) const {
        if (a == L) {
            s[0] = std::min(3,s[0]+1);
            return s;
        }
        int c = s[1];
        std::vector<int> kept;
        for (int role : {G1,G2}) {
            int size = s[1+role];
            int hits = (a==role) + (z==role);
            if (hits == 0 && size>0) kept.push_back(size);
            if (hits == 1 && size>3) kept.push_back(size-1);
        }
        if (a==C && z==C) c = 2-c;
        else if (a==C || z==C) c = c==3 ? -2 : c-1;
        else c += (a==U) + (z==U);
        bool tracks_group = (a==G1 || a==G2 || a==C || z==G1 || z==G2 || z==C);
        if (a!=z && tracks_group) kept.push_back(6);
        std::sort(kept.rbegin(),kept.rend());
        kept.resize(2,0);
        return {s[0],c,kept[0],kept[1]};
    }

public:
    Menus() {
        for (int stage=0; stage<=3; ++stage)
            for (int c : {-4,-3,-2,-1,0,3,4,5,6})
                for (int x : {0,3,4,5,6})
                    for (int y : {0,3,4,5,6}) {
                        if (y>x) continue;
                        State s{stage,c,x,y};
                        indices_[s] = int(states_.size());
                        states_.push_back(s);
                    }
        update_.resize(states_.size());
        for (int i=0; i<int(states_.size()); ++i) {
            auto s = states_[i];
            int cap[roles] = {13,s[2],s[3],std::max(s[1],0),std::max(-s[1],0),100};
            for (int a=0; a<roles; ++a)
                for (int z=a; z<roles; ++z) {
                    if (!cap[a] || cap[z] <= (a==z) || (a==L && z!=L)) continue;
                    update_[i][a][z] = indices_.at(updated(s,a,z));
                }
        }
    }

    std::vector<Value> solve(int horizon, int common_stop, bool interiors) const {
        const bool single = common_stop>=0;
        const int columns = single ? 1 : horizon+1;
        std::vector<Row> next(states_.size(), Row(columns)), here=next;
        for (auto &v : next) v.back()=scale;

        for (int rank=horizon-1; rank>=0; --rank) {
            int total = 16+4*rank;
            for (int i=0; i<int(states_.size()); ++i) {
                auto [stage,c,g1,g2] = states_[i];
                Row &value = here[i];
                std::fill(value.begin(),value.end(),0);
                if (single && rank>=common_stop && c==0) {
                    value[0]=scale;
                    continue;
                }
                if (!single && c==0) value[rank]=scale;
                int first = single ? 0 : rank+1;
                int m = std::max(-c,0);
                int tracked = g1+g2+std::max(c,0);
                int b0 = stage==3 ? 1 : 5+4*stage;
                int top_b = interiors && stage==3 ? total-3 : b0;
                for (int b=b0; b<=top_b; b+=2) {
                    for (int u=0; u<=m; ++u) {
                        int d=m-u;
                        int low=std::max(2,tracked+u+(tracked+u)%2);
                        int high=total-b-1-d-d%2;
                        for (int h=low; h<=high; h+=2) {
                            if (!interiors && h!=low && h!=high) continue;
                            int counts[roles]={b,g1,g2,std::max(c,0),u,h-tracked-u};
                            std::map<int,int> local;
                            for (int a=0; a<roles; ++a)
                                for (int z=a; z<roles; ++z) {
                                    if (a==L && z!=L) continue;
                                    int rate = counts[a]*(counts[z]-(a==z))*(a==z ? 1 : 2);
                                    if (rate) local[update_[i][a][z]] += rate;
                                }
                            int e_max=d<2 ? 0 : d;
                            for (int e : {0,e_max}) {
                                auto menu = local;
                                menu[i]+=(total-b-1-h-2*d+e)*(b+h);
                                if (d>0) menu[indices_.at({stage,c+1,g1,g2})]+=(2*d-2*e)*(b+h);
                                if (e>0) menu[indices_.at({stage,c+2,g1,g2})]+=e*(b+h);
                                Row sum(columns,0);
                                for (auto [k,rate] : menu) {
                                    if (!rate) continue;
                                    for (int j=first; j<columns; ++j)
                                        sum[j]+=rate*next[k][j];
                                }
                                Value divisor=(3*total-10)*(b+h);
                                for (int j=first; j<columns; ++j) {
                                    if (sum[j]<=0) continue;
                                    Value upper=(3*sum[j]+divisor-1)/divisor;
                                    value[j]=std::max(value[j],std::min(scale,upper));
                                }
                                if (!e_max) break;
                            }
                        }
                    }
                }
            }
            here.swap(next);
        }
        return next[indices_.at({0,6,4,0})];
    }
};

int main(int argc,char **argv) {
    if (argc<2 || argc>4) throw std::invalid_argument("horizon [first full-spending stop | all]");
    int n=std::stoi(argv[1]);
    if (n<1 || n>384) throw std::invalid_argument("registered horizon is 1..384");
    int stop=-1;
    bool interiors=false;
    for (int i=2; i<argc; ++i) {
        std::string arg(argv[i]);
        if (arg=="all") interiors=true;
        else stop=std::stoi(arg);
    }
    if (stop>n || (interiors && n>12)) throw std::invalid_argument("invalid cutoff");
    auto values=Menus().solve(n,stop,interiors);
    std::cout << "scale " << scale << " horizon " << n << " stop " << stop << '\n';
    if (stop<0) {
        auto largest=std::max_element(values.begin(),values.end()-1);
        std::cout << "largest spent " << *largest << " at " << largest-values.begin() << '\n';
    }
    std::cout << "tail " << values.back() << '\n' << "values";
    for (auto score:values) std::cout << ' ' << score;
    std::cout << '\n';
}
