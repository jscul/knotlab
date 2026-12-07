#include <algorithm>
#include <cstdint>
#include <vector>

// Each bit is a physically satisfying full assignment. Complement symmetry
// makes the two differences against the first name a four-word projection.
extern "C" int uncovered(int n,int blocks,const uint64_t* names,int knots,const int* triples,
                        uint64_t last_mask,int cap,int* output) {
    std::vector<std::vector<int>> last(size_t(n)*n);
    for(int i=0;i<knots;++i) last[triples[3*i]*n+triples[3*i+1]].push_back(triples[3*i+2]);
    int total=0;
    std::vector<uint64_t> ab(blocks);
    std::vector<unsigned char> written(n);
    for(int a=0;a<n-2;++a) {
        const uint64_t* aa=names+size_t(a)*blocks;
        for(int b=a+1;b<n-1;++b) {
            const auto& tail=last[a*n+b];
            for(int c:tail) written[c]=1;
            const uint64_t* bb=names+size_t(b)*blocks;
            for(int k=0;k<blocks;++k) ab[k]=aa[k]^bb[k];
            for(int c=b+1;c<n;++c) {
                int seen=written[c]; // 000 and 111 are excluded exactly on a written knot.
                const uint64_t* cc=names+size_t(c)*blocks;
                for(int k=0;k<blocks && seen!=15;++k) {
                    const uint64_t ac=aa[k]^cc[k],s=ab[k],mask=k==blocks-1?last_mask:UINT64_MAX;
                    seen|=int((~(s|ac)&mask)!=0) | (int((~s&ac&mask)!=0)<<1)
                          | (int((s&~ac&mask)!=0)<<2) | (int((s&ac&mask)!=0)<<3);
                }
                for(int w=0;w<4;++w) if(!(seen&(1<<w))) {
                    if(total==cap) return -total;
                    int* dest=output+4*total++;
                    dest[0]=a;dest[1]=b;dest[2]=c;dest[3]=w;
                }
            }
            for(int c:tail) written[c]=0;
        }
    }
    return total;
}
