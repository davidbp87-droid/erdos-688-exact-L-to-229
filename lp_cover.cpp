// Exact decision cover(n,q): branch-and-bound with LP-dual pruning certificates.
// C++ version of lp_cover.py (same JSON certificate format, checked by verify.py).
// Requires HiGHS (https://highs.dev). Build:
//   g++ -O2 -std=c++17 lp_cover.cpp -I<HiGHS>/highs -I<build> -L<build>/lib -lhighs -o lp_cover
// Usage: lp_cover n q out.json [node_limit]
#include <bits/stdc++.h>
#include "Highs.h"
using namespace std;
int N,Q; long long nodes=0,lp_leaves=0,union_leaves=0; int max_depth=0; long long node_limit=1000000;
vector<int> primes_upto(int n){vector<bool>s(n+1,true);if(n>=0)s[0]=false;if(n>=1)s[1]=false;
 for(int i=2;i*i<=n;i++)if(s[i])for(int j=i*i;j<=n;j+=i)s[j]=false;
 vector<int>r;for(int i=2;i<=n;i++)if(s[i])r.push_back(i);return r;}
// LP dual: min sum t_p - sum w, sum w=1, w>=0, t_p >= class sums. Returns {opt,w}.
pair<double,vector<double>> lp_dual(const vector<int>&U,const vector<int>&rem){
 int m=U.size(),r=rem.size();
 unordered_map<int,int>pos;for(int i=0;i<m;i++)pos[U[i]]=i;
 vector<vector<pair<int,double>>> col(m+r);
 vector<double> rl,ru; int ri=0;
 for(int pi=0;pi<r;pi++){int p=rem[pi]; map<int,vector<int>> classes;
  for(int x:U)classes[x%p].push_back(pos[x]);
  // keep only maximal classes (a class contained in another of same p is redundant)
  vector<vector<int>> cls; for(auto&kv:classes)cls.push_back(kv.second);
  for(size_t ci=0;ci<cls.size();ci++){
   bool dominated=false;
   for(size_t cj=0;cj<cls.size()&&!dominated;cj++){
     if(ci==cj||cls[cj].size()<=cls[ci].size())continue;
     // is cls[ci] subset of cls[cj]? both sorted by U order? indices increasing
     size_t i1=0,i2=0; while(i1<cls[ci].size()&&i2<cls[cj].size()){
       if(cls[ci][i1]==cls[cj][i2]){i1++;i2++;} else if(cls[ci][i1]>cls[cj][i2])i2++; else break;}
     if(i1==cls[ci].size())dominated=true;
   }
   if(dominated)continue;
   for(int j:cls[ci])col[j].push_back({ri,1.0});
   col[m+pi].push_back({ri,-1.0}); rl.push_back(-kHighsInf);ru.push_back(0.0);ri++;}}
 for(int j=0;j<m;j++)col[j].push_back({ri,1.0});
 rl.push_back(1.0);ru.push_back(1.0);ri++;
 Highs h; h.setOptionValue("output_flag",false); h.setOptionValue("solver","ipm"); h.setOptionValue("run_crossover","off");
 h.addRows(ri,rl.data(),ru.data(),0,nullptr,nullptr,nullptr);
 vector<int> starts;vector<int> idx;vector<double> val;
 for(int j=0;j<m+r;j++){starts.push_back((int)idx.size());
  for(auto&e:col[j]){idx.push_back(e.first);val.push_back(e.second);}}
 vector<double> cost(m+r),lo(m+r,0.0),up(m+r,kHighsInf);
 for(int j=0;j<m;j++)cost[j]=-1.0; for(int j=m;j<m+r;j++)cost[j]=1.0;
 h.addCols(m+r,cost.data(),lo.data(),up.data(),(int)idx.size(),starts.data(),idx.data(),val.data());
 h.run();
 if(h.getModelStatus()!=HighsModelStatus::kOptimal)throw runtime_error("LP not optimal");
 auto sol=h.getSolution();
 return {h.getObjectiveValue(),vector<double>(sol.col_value.begin(),sol.col_value.begin()+m)};
}
// scale w to integers, verify exact strict inequality; return weights or empty
vector<pair<int,long long>> scale_cert(const vector<int>&U,const vector<int>&rem,const vector<double>&w){
 for(long long D:{1000000LL,10000000LL,100000000LL,1000000000LL,10000000000LL}){
  vector<long long>W(U.size()); long long total=0; bool neg=false;
  for(size_t i=0;i<U.size();i++){W[i]=llround(w[i]*(double)D);if(W[i]<0)neg=true;total+=W[i];}
  if(neg||total<=0)continue;
  __int128 s=0;
  for(int p:rem){map<int,long long>cs;for(size_t i=0;i<U.size();i++)cs[U[i]%p]+=W[i];
   long long mx=0;for(auto&kv:cs)mx=max(mx,kv.second);s+=mx;if(s>=total)break;}
  if(s<total){vector<pair<int,long long>>out;
   for(size_t i=0;i<U.size();i++)if(W[i]>0)out.push_back({U[i],W[i]});return out;}
 }
 return {};
}
string solve(const vector<int>&U,const vector<int>&rem,int depth,bool&has_cover){
 nodes++; max_depth=max(max_depth,depth);
 if(nodes>node_limit)throw runtime_error("node limit");
 if(U.empty()){has_cover=true;return "{\"leaf\":\"cover\"}";}
 if(rem.empty())return "{\"leaf\":\"nocover\"}";
 long long caps=0; vector<int>cap_of;
 for(int p:rem){vector<int>c(p,0);for(int x:U)c[x%p]++;int cp=*max_element(c.begin(),c.end());caps+=cp;cap_of.push_back(cp);}
 if(caps<(long long)U.size()){union_leaves++;return "{\"leaf\":\"union\"}";}
 auto [opt,w]=lp_dual(U,rem);
 if(opt<-1e-9){auto cert=scale_cert(U,rem,w);
  if(!cert.empty()){lp_leaves++;string s="{\"leaf\":\"lp\",\"weights\":[";
   for(size_t i=0;i<cert.size();i++){if(i)s+=",";s+="["+to_string(cert[i].first)+","+to_string(cert[i].second)+"]";}
   return s+"]}";}}
 int p=rem[0];
 vector<pair<int,int>>gains;
 for(int a=0;a<p;a++){int g=0;for(int x:U)if(x%p==a)g++;gains.push_back({g,a});}
 sort(gains.begin(),gains.end(),greater<>());
 vector<int>rem2(rem.begin()+1,rem.end());
 string s="{\"branch\":"+to_string(p)+",\"root_reflection\":"+(depth==0?"true":"false")+",\"children\":[";
 bool first=true;
 for(auto&ga:gains){int a=ga.second;
  if(depth==0){int ar=((N+1-a)%p+p)%p;if(a>ar)continue;}
  vector<int>U2;for(int x:U)if(x%p!=a)U2.push_back(x);
  string child;
  if(ga.first < cap_of[0]-(caps-(long long)U.size()) && !U2.empty()){
    // union bound at child: caps_child <= caps-cap_of[0] < |U2|
    nodes++; union_leaves++; max_depth=max(max_depth,depth+1);
    child="{\"leaf\":\"union\"}";
  } else child=solve(U2,rem2,depth+1,has_cover);
  if(!first)s+=",";first=false;
  s+="["+to_string(a)+","+child+"]";}
 return s+"]}";
}
int main(int argc,char**argv){
 N=atoi(argv[1]);Q=atoi(argv[2]);string out=argv[3];
 if(argc>4)node_limit=atoll(argv[4]);
 string prefix=(argc>5?argv[5]:"");
 vector<int>ps;for(int p:primes_upto(N))if(p>=Q)ps.push_back(p);
 vector<int>U;for(int x=1;x<=N;x++)U.push_back(x);
 int depth=0;
 if(!prefix.empty()){
   stringstream ss(prefix); string tok;
   while(getline(ss,tok,',')){
     int p=stoi(tok.substr(0,tok.find(':'))); int a=stoi(tok.substr(tok.find(':')+1));
     vector<int>U2;for(int x:U)if(x%p!=a)U2.push_back(x);U=U2;
     ps.erase(remove(ps.begin(),ps.end(),p),ps.end());depth++;
   }
 }
 auto t0=chrono::steady_clock::now(); bool has_cover=false;
 string tree=solve(U,ps,depth,has_cover);
 double sec=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
 ofstream f(out);
 f<<"{\"n\":"<<N<<",\"q\":"<<Q<<",\"cover\":"<<(has_cover?"true":"false")
  <<",\"nodes\":"<<nodes<<",\"lp_leaves\":"<<lp_leaves<<",\"union_leaves\":"<<union_leaves
  <<",\"max_depth\":"<<max_depth<<",\"seconds\":"<<fixed<<setprecision(3)<<sec
  <<",\"backend\":\"highs-cpp\",\"prefix\":\""<<prefix<<"\",\"tree\":"<<tree<<"}\n";
 cout<<"RESULT n="<<N<<" q="<<Q<<" cover="<<(has_cover?"YES":"NO")<<" nodes="<<nodes
     <<" lp_leaves="<<lp_leaves<<" union_leaves="<<union_leaves<<" max_depth="<<max_depth
     <<" seconds="<<fixed<<setprecision(2)<<sec<<" backend=highs-cpp\n";
 return 0;
}
