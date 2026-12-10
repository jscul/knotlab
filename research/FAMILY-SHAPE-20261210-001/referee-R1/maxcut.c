// Referee R1: exact max cut of a graph on k <= 30 vertices by Gray-code enumeration (vertex 0 fixed on side 0).
// Input on stdin: k e, then e lines "a b". Output: maxcut.
#include <stdio.h>
#include <stdint.h>
int main(void){
  int k,e; if(scanf("%d %d",&k,&e)!=2) return 1;
  static int adj[32][32]; static int deg[32];
  for(int i=0;i<e;i++){int a,b; scanf("%d %d",&a,&b); adj[a][deg[a]++]=b; adj[b][deg[b]++]=a;}
  int side[32]={0}; long cut=0, best=0;
  // gray code over vertices 1..k-1
  uint64_t N = 1ULL<<(k-1);
  for(uint64_t i=1;i<N;i++){
    int v = __builtin_ctzll(i)+1;
    // flip v: edges to same side become cut, to other side become uncut
    long d=0; for(int j=0;j<deg[v];j++){int u=adj[v][j]; d += (side[u]==side[v]) ? 1 : -1;}
    side[v]^=1; cut+=d; if(cut>best) best=cut;
  }
  printf("%ld\n",best); return 0;
}
