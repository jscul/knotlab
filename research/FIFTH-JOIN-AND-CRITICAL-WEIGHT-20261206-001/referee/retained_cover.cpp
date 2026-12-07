// Intersect possible missing target NAMES over full physical assignments.
// State vectors are packed across original names. A zero return certifies every required word.
#include <algorithm>
#include <cstdint>
#include <vector>

extern "C" int gaps(int names, int models, int laws, const int *rows,
                    const std::uint64_t *states, int capacity, int *out) {
    const int blocks=(names+63)/64;
    std::vector<std::vector<int>> written(names*names);
    for (int i=0;i<laws;i++) written[rows[3*i]*names+rows[3*i+1]].push_back(rows[3*i+2]);
    std::vector<std::vector<std::uint64_t>> normalized(models,std::vector<std::uint64_t>(blocks));
    std::vector<int> cohorts[2];
    int found=0;
    for (int a=0;a+2<names;a++) {
        for (int m=0;m<models;m++) {
            const auto *s=states+m*blocks;
            auto adjust=std::uint64_t(0)-((s[a/64]>>(a%64))&1);
            for (int k=0;k<blocks;k++) normalized[m][k]=s[k]^adjust;
        }
        for (int b=a+1;b+1<names;b++) {
            cohorts[0].clear();cohorts[1].clear();
            for (int m=0;m<models;m++) cohorts[(normalized[m][b/64]>>(b%64))&1].push_back(m);
            for (int k=(b+1)/64;k<blocks;k++) {
                std::uint64_t targets=~std::uint64_t(0);
                if (k==(b+1)/64) targets&=~std::uint64_t(0)<<((b+1)%64);
                if (k==blocks-1 && names%64) targets&=(std::uint64_t(1)<<(names%64))-1;
                for (int p=0;p<=1;p++) {
                    auto zero=targets,one=targets;
                    if (!p) for(int c:written[a*names+b]) if(c/64==k) zero&=~(std::uint64_t(1)<<(c%64));
                    for (int m:cohorts[p]) {
                        auto coded=normalized[m][k];
                        zero&=coded;
                        one&=~coded;
                        if (!(zero|one)) break;
                    }
                    for (int last=0;last<=1;last++) {
                        auto missing=last?one:zero;
                        while(missing && found<capacity) {
                            auto local=__builtin_ctzll(missing);
                            int *q=out+4*found++;
                            q[0]=a;q[1]=b;q[2]=64*k+local;q[3]=2*p+last;
                            missing&=missing-1;
                        }
                        if(found==capacity) return found;
                    }
                }
            }
        }
    }
    return found;
}
