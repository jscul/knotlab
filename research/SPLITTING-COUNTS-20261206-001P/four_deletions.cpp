// Independent exhaustive ordinary lower bound. Flood every surviving component after four deletions.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using U=__uint128_t;
int low(U x){auto y=(uint64_t)x;return y?__builtin_ctzll(y):64+__builtin_ctzll((uint64_t)(x>>64));}
int count(U x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
int main(){int n,m;std::cin>>n>>m;assert(n>4&&n<128);std::vector<U> adj(n);for(int i=0;i<m;i++){int a,b;std::cin>>a>>b;adj[a]|=U(1)<<b;adj[b]|=U(1)<<a;} const U all=(U(1)<<n)-1;const int cap=2*n/3;long long cases=0;
for(int a=0;a<n;a++)for(int b=0;b<a;b++)for(int c=0;c<b;c++)for(int d=0;d<c;d++){
 U remaining=all^((U(1)<<a)|(U(1)<<b)|(U(1)<<c)|(U(1)<<d));bool too_large=false;
 while(remaining&&!too_large){U contact=remaining&-remaining, seen=contact;while(contact){U newset=0;for(U active=contact;active;active&=active-1)newset|=adj[low(active)];contact=newset&remaining&~seen;seen|=contact;if(count(seen)>cap){too_large=true;break;}}remaining&=~seen;}
 assert(too_large);++cases;}
 std::cout<<cases<<'\n';}
