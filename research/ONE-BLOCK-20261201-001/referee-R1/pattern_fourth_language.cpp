// Search the isolated two-distinction-per-level raw pattern over all finite words.
// The standalone Python reconstruction and pattern_fourth.md document the allowance test.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <unordered_set>
#include <unordered_map>
#include <string>
#include <stdexcept>
#include <chrono>
using Mask = uint16_t;
using Reg = std::array<Mask, 8>;
struct State { Reg r; uint8_t c; bool operator==(const State&) const = default; };
struct Hash { size_t operator()(const State& a) const { uint64_t y=1; for (Mask m:a.r) y=(y^m)*0x9e3779b97f4a7c15ULL; return y^a.c; } };
using Lists = std::array<std::vector<State>,64>;
using States=std::unordered_set<State,Hash>;
static Mask move_mask[2][65536], by_pair[4], initial;
static int consume[16][4];
static int add[64][16];
void initialise() {
 for(int i=0;i<16;i++) {
  const int p=i/4, q=i%4;
  if ((p==1&&q==2)||(p==2&&q==1)) continue;
  initial|=1<<i; by_pair[q]|=1<<i;
  for(int k=0;k<4;k++) {
   int x=k&1,y=k>>1;
   if((x==(q>>1)&&x==(p>>1)) || (y==(q&1)&&y==(p&1)))continue;
   move_mask[0][1<<i]|=1<<(4*q+k);
   move_mask[1][1<<(4*q+k)]|=1<<i;
  }
 }
 for (int rev=0;rev<2;rev++)for(int i=1;i<65536;i++) if(std::popcount((unsigned)i)>1)move_mask[rev][i]=move_mask[rev][i&(i-1)]|move_mask[rev][i&-i];
 for(int k=0;k<16;k++)for(int pair=0;pair<4;pair++){
  int h=0,l=k&3,r=k>>2;if ((pair&1)&&l)h=1<<(l-1);
  if ((pair&2)&&r) {int b=1<<(r-1);if(h==b)h=8;else h|=b;}
  consume[k][pair]=h;
 }
 for (int c=0;c<64;c++)for(int k=0;k<16;k++){
  int z=c;for(int h:{k&3,k>>2})if(h){int sh=2*(h-1); if(((z>>sh)&3)==3 || z<0){z=-1;break;} z+=1<<sh;}
  add[c][k]=z;
 }
}
State next(State s,int k,int rev){
 Reg out={};
 if(!rev)for(auto& m:s.r)m=move_mask[0][m];
 for(int a=0;a<8;a++)for(int pair=0;pair<4;pair++){
  int h=consume[k][pair]; if ((h&a)!=h)continue;
  Mask seen=s.r[a^h]&by_pair[pair];out[a]|=rev?move_mask[1][seen]:seen;
 }
 for(int j=0;j<3;j++)if(((add[s.c][k]>>(2*j))&3)==3)for(int a=0;a<8;a++)if(!(a&(1<<j)))out[a]=out[a|(1<<j)];
 return {out,(uint8_t)add[s.c][k]};
}
void closure(States& states,State s,int rev){
 for(;;){if(!states.insert(s).second)break;s=next(s,0,rev);}
}
int marks(int c){return (c&3)+((c>>2)&3)+((c>>4)&3);}
int mass(const State& s){int t=0;for(auto m:s.r)t+=std::popcount(m);return t;}
bool included(const State& a,const State& b){for(int i=0;i<8;i++)if(a.r[i]&~b.r[i])return false;return true;}
// Entries are the componentwise smallest attainable backward allowance sets.
// A larger entry cannot rescue a prefix that pastes even to the smaller entry.
Lists minimal_suffix(int limit){
 Lists min; State initial_state={}; initial_state.r.fill(initial);min[0].push_back(initial_state);
 for(int n=1;n<=limit;n++){
  int total=0,maximum=0;
  for(int c=1;c<64;c++){
   if(marks(c)!=n)continue;States found;
   for(int prev=0;prev<64;prev++)for(int k=1;k<16;k++)if(add[prev][k]==c){
    for(auto state:min[prev])closure(found,next(state,k,1),1);
   }
   std::vector<State> sorted(found.begin(),found.end());
   std::sort(sorted.begin(),sorted.end(),[](const auto& a,const auto& b){return std::pair(mass(a),a.r)<std::pair(mass(b),b.r);});
   for(const State& u:sorted)if(std::none_of(min[c].begin(),min[c].end(),[&](const auto& v){return included(v,u);}))min[c].push_back(u);
   total+=min[c].size();maximum=std::max(maximum,(int)min[c].size());
  }
  printf("minimal_suffix %d %d %d\n",n,total,maximum);fflush(stdout);
 }
 return min;
}

static Lists suffix;
struct Node { State state; std::array<int,16> step; };
static std::vector<Node> nodes;
static std::unordered_map<State,int,Hash> memo;
bool live(const State& prefix) {
 for(const auto& end:suffix[63-prefix.c]){
  bool overlap=false;
  for(int allow=0;allow<8;allow++)if(prefix.r[allow]&end.r[7^allow]){overlap=true;break;}
  if(!overlap)return true;
 }
 return false;
}
int intern(State s){
 auto [it,fresh]=memo.emplace(s,-1);if(!fresh)return it->second;
 if(!live(s))return -1;
 it->second=nodes.size();Node x={s,{}};x.step.fill(-2); nodes.push_back(x);return it->second;
}
int advance(int id,int label){
 if(id<0)return -1;int cached=nodes[id].step[label];if(cached!=-2)return cached;
 State s=nodes[id].state;
 int result=add[s.c][label]<0?-1:intern(next(s,label,0));
 nodes[id].step[label]=result;return result;
}
using Head=std::array<int,7>;
const std::array<std::array<int,3>,4> head_laws={{{0,1,2},{1,3,4},{0,3,6},{0,4,5}}};
bool legal_three(int x,int y,int z){return !(x&&(x==y||x==z)) && !(y&&y==z);}
bool legal_head(const Head& h){for(auto row:head_laws)if(!legal_three(h[row[0]],h[row[1]],h[row[2]]))return false;return true;}
int compute_head(Head h){
 State s={};
 for(int v:h){if(v){int c=add[s.c][v];if(c<0)return -1;s.c=c;}}
 for(int raw=0;raw<128;raw++){
  bool legal=true;auto bit=[&](int i){return (raw>>i)&1;};
  for(auto row:head_laws)if(bit(row[0])==bit(row[1])&&bit(row[1])==bit(row[2]))legal=false;
  if(!legal)continue;int charges=0;
  for(int i=0;i<7;i++)if(bit(i)&&h[i]){int mask=1<<(h[i]-1);if(mask&charges){legal=false;break;}charges|=mask;}
  if(!legal)continue;
  int end=4*(bit(3)+2*bit(4))+bit(5)+2*bit(6);
  for(int allowance=0;allowance<8;allowance++)if((charges&allowance)==charges)s.r[allowance]|=1<<end;
 }
 for(int j=0;j<3;j++)if(((s.c>>(2*j))&3)==3)for(int allow=0;allow<8;allow++)if(!(allow&(1<<j)))s.r[allow]=s.r[allow|(1<<j)];
 return intern(s);
}
int at_head(const Head& h){
 static std::array<int,16384> table=[](){std::array<int,16384> t;t.fill(-2);return t;}();
 int key=0;for(int k:h)key=4*key+k;
 if(table[key]==-2)table[key]=compute_head(h);
 return table[key];
}
bool accepts(int id){return id>=0&&nodes[id].state.c==63&&nodes[id].state.r[7]==0;}
// The code of a coloured pair is x+5*y. Zero leaves a distinction uncoloured.
bool legal_step(int p,int q,int r) {
 return legal_three(r%5,q/5,p/5)&&legal_three(r/5,q%5,p%5);
}
int local(int global,int which){return global<=2?global:global==3+which?3:0;}
int local_pair(int k,int which){return local(k%5,which)+4*local(k/5,which);}
int local_head(Head h,int which){for(auto& k:h)k=local(k,which);return at_head(h);}
struct PairState {int first,second;uint8_t prev,current;bool operator==(const PairState&) const=default;};
struct PairHash {size_t operator()(PairState s)const{return (uint64_t(s.first)*0x9e3779b97f4a7c15ULL ^uint64_t(s.second)*0xc76ab429fdd71729ULL) + s.prev*25+s.current;}};
void two_shared(int max_level){
 std::unordered_set<PairState,PairHash> seen;
 std::vector<PairState> frontier;
 auto save=[&](std::vector<PairState>& dest,PairState s){if(s.first>=0&&s.second>=0&&seen.insert(s).second)dest.push_back(s);};
 for(int a=0;a<=4;a++)for(int b=0;b<=4;b++)for(int x=0;x<=4;x++)for(int y=0;y<=4;y++){
  Head h={a,b,0,x,y,0,0};if(!legal_head(h))continue;
  int f=local_head(h,0),s=local_head(h,1);
  for(int t=2;t<=5;t++){f=advance(f,0);s=advance(s,0);}
  save(frontier,{f,s,0,0});
 }
 for(int t=5;!frontier.empty();t++){
  printf("two_shared %d %zu %zu %zu\n",t,frontier.size(),seen.size(),nodes.size());fflush(stdout);
  for(const auto& u:frontier)if(accepts(u.first)&&accepts(u.second)){printf("FOUND_two_shared %d\n",t);return;}
  if(t==max_level){puts("prefix_only");return;}
  std::vector<PairState> extensions;
  for(const auto& u:frontier)for(int k=0;k<25;k++){
   if(!legal_step(u.prev,u.current,k))continue;
   const int f=advance(u.first,local_pair(k,0));if(f<0)continue;
   int s=advance(u.second,local_pair(k,1));save(extensions,{f,s,u.current,(uint8_t)k});
  }
  frontier=std::move(extensions);
 }
 puts("no_two_shared_at_any_length");
}
struct Single {int node;uint8_t prev,current,filled,phase;bool operator==(const Single&)const=default;};
struct SingleHash{size_t operator()(Single s)const{return ((uint64_t(s.node)*25+s.prev)*25+s.current)*32+s.filled*4+s.phase;}};
struct Choice {int label,flag;};
void with_seed(int selected,int max_level){
 std::unordered_set<Single,SingleHash> seen;
 std::vector<Single> frontier;
 auto save=[&](std::vector<Single>& dest,Single st){if(st.node>=0&&seen.insert(st).second)dest.push_back(st);};
 std::array<int,6> mapping={};int n=0;
 for(int col=1;col<=5;col++)if(selected&(1<<(col-1)))mapping[col]=++n;
 std::vector<int> loose={0};for(int i=n+1;i<=3;i++)loose.push_back(i);
 int A=mapping[1];
 for(int a:loose)for(int b:loose)for(int x:loose)for(int y:loose){
  Head h={a,b,A,x,y,A,A};if(!legal_head(h))continue;
  int node=at_head(h),p=x+5*y,q=6*A;
  for(int t=2;t<=5;t++){
   int color=mapping[t];int pair=6*color;
   if(!legal_step(p,q,pair)){node=-1;break;}
   node=advance(node,5*color);p=q;q=pair;
  }
  save(frontier,{node,(uint8_t)p,(uint8_t)q,0,0});
 }
 for(int t=5;!frontier.empty();t++){
  for(struct Single u:frontier)if(u.phase==2&&u.filled==7&&accepts(u.node)){
   printf("FOUND_with_seed %d %d\n",selected,t);return;
  }
  if(t==max_level){printf("with_seed_prefix %d %d %zu\n",selected,t,seen.size());return;}
  std::vector<Single> extensions;
  for(auto u:frontier){
   std::vector<Choice> xs,ys;
   for(int v:loose){if(u.phase)xs.push_back({v,0});ys.push_back({v,0});}
   if(!u.phase)xs.push_back({mapping[3],0});
   if(u.phase&&!(u.filled&2))xs.push_back({mapping[4],2});
   if(!(u.filled&1))ys.push_back({mapping[2],1});
   if(u.phase==2&&!(u.filled&4))ys.push_back({mapping[5],4});
   for(auto x:xs)for(auto y:ys){int k=x.label+5*y.label;if(!legal_step(u.prev,u.current,k))continue;
    int node=advance(u.node,x.label+4*y.label);
    save(extensions,{node,u.current,(uint8_t)k,(uint8_t)(u.filled|x.flag|y.flag),(uint8_t)std::min(2,u.phase+1)});
   }
  }
  frontier=std::move(extensions);
 }
 printf("no_new_triple_meeting_seed %d %zu\n",selected,seen.size());fflush(stdout);
}
int companion(int a){return a==2?3:a==3?2:a==4?5:4;}
struct Pattern {int a,d,side;};
int pack(Pattern w){return w.a?((w.a*6+w.d)*3+w.side):0;}
Pattern unpack(int w){return {w/18,w/3%6,w%3};}
int template_head(const Head& h){
 int a=h[2];return a>=2&&!h[0]&&!h[1]&&!h[3]&&!h[4]&&h[5]==a&&h[6]==a?pack({a,0,0}):0;
}
int template_next(int code,int x,int y,int level){
 if(!code)return 0;auto v=unpack(code);int b=companion(v.a);
 if(level==2)return x==b&&y==b?code:0;
 if(level==3)return x==1&&y==1?code:0;
 if(level==4){if(x!=y||x<2||x==v.a||x==b)return 0;v.d=x;return pack(v);}
 if(level==5)return x==companion(v.d)&&y==x?code:0;
 if(level==6){if(x==1&&(y==0||y==b))v.side=1;else if(y==1&&(x==0||x==b))v.side=2;else return 0;return pack(v);}
 int first=v.side==1?x:y,second=v.side==1?y:x;
 return (first==0||first==v.d)&&(second==0||second==b||(level>=8&&second==companion(v.d)))?code:0;
}
struct Global{int first,second;uint8_t prev,current,templ,phase;bool operator==(const Global&)const=default;};
struct GHash{size_t operator()(Global u)const{return (uint64_t(u.first)*0x9e3779b97f4a7c15ULL^uint64_t(u.second)*0xc76ab429fdd71729ULL)+(((uint64_t(u.prev)*36+u.current)*128+u.templ)*9+u.phase);}};
// One freely marked head and a finite product of two reading states cover all
// compatible pairs. A surviving common-block template is tested only at acceptance.
void unrestricted(bool one,int max_level){
 int last=one?5:4,base=last+1;
 auto label=[&](int k,int which){if(!one)return local(k,which);if(k<=1)return k;if(which)return k>=4?k-2:0;return k<=3?k:0;};
 std::unordered_set<Global,GHash> seen;std::vector<Global> frontier;
 auto save=[&](std::vector<Global>& out,Global w){if(w.first>=0&&w.second>=0&&seen.insert(w).second)out.push_back(w);};
 int full=1;for(int i=0;i<7;i++)full*=base;
 for(int word=0;word<full;word++){
  Head h;int t=word;for(auto& k:h){k=t%base;t/=base;}if(!legal_head(h))continue;
  Head a=h,b=h;for(auto& v:a)v=label(v,0);for(auto& v:b)v=label(v,1);
  int f=at_head(a);if(f<0)continue;int s=at_head(b);
  save(frontier,{f,s,(uint8_t)(h[3]+base*h[4]),(uint8_t)(h[5]+base*h[6]),(uint8_t)(one?template_head(h):0),(uint8_t)(one?1:0)});
 }
 size_t canonical_accepts=0;
 for(int level=1;!frontier.empty();level++){
  printf("unrestricted_%d %d %zu %zu %zu\n",one?1:2,level,frontier.size(),seen.size(),nodes.size());fflush(stdout);
  for(auto u:frontier)if(accepts(u.first)&&accepts(u.second)){
   if(one&&u.templ&&u.phase>=8)++canonical_accepts;
   else {printf("FOUND_unrestricted_%d %d\n",one?1:2,level);return;}
  }
  if(level==max_level){puts("prefix_only");return;}
  std::vector<Global> more;
  for(auto u:frontier)for(int x=0;x<base;x++)for(int y=0;y<base;y++){
   if(!legal_three(x,u.current/base,u.prev/base)||!legal_three(y,u.current%base,u.prev%base))continue;
   int f=advance(u.first,label(x,0)+4*label(y,0));if(f<0)continue;
   int s=advance(u.second,label(x,1)+4*label(y,1));
   int phase=one?std::min((int)u.phase+1,8):0;
   int code=one?template_next(u.templ,x,y,phase):0;
   save(more,{f,s,u.current,(uint8_t)(x+base*y),(uint8_t)code,(uint8_t)phase});
  }
  frontier=std::move(more);
 }
 printf("all_unrestricted_%d_accounted canonical_accepting_states %zu\n",one?1:2,canonical_accepts);
}
int main(int argc,char** argv){
 auto tic=std::chrono::steady_clock::now();initialise();suffix=minimal_suffix(9);
 std::string mode=argc>1?argv[1]:"all";int max_level=argc>2?atoi(argv[2]):-1;
 if(mode=="global")unrestricted(false,max_level);
 if(mode=="globalsign")unrestricted(true,max_level);
 if(mode=="control")for(int s:{7,28,0})with_seed(s,max_level);
 if(mode=="pair"||mode=="all")two_shared(max_level);
 if(mode=="seed"||mode=="all")for(int s=1;s<32;s++)if(std::popcount((unsigned)s)<=3&&s!=7&&s!=28)with_seed(s,max_level);
 printf("single_states %zu excluded_single_states %zu elapsed_seconds %.3f\n",nodes.size(),memo.size()-nodes.size(),std::chrono::duration<double>(std::chrono::steady_clock::now()-tic).count());
 return 0;
}
