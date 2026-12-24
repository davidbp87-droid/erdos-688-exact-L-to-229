// Heuristic search (NOT a proof): minimise uncovered points, primes >= q covering [1,n].
// Simulated annealing + min-conflicts moves. Usage: sa688 n q seconds seed
#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
 int n=atoi(argv[1]); int q=atoi(argv[2]); double secs=atof(argv[3]); uint64_t seed=strtoull(argv[4],0,10);
 vector<int> ps;
 for(int i=max(q,2);i<=n;i++){bool pr=true;for(int d=2;d*d<=i;d++)if(i%d==0)pr=false;if(pr)ps.push_back(i);}
 int P=ps.size();
 vector<vector<vector<int>>> cls(P);
 for(int i=0;i<P;i++){int p=ps[i];cls[i].assign(p,{});for(int x=1;x<=n;x++)cls[i][x%p].push_back(x);}
 mt19937_64 rng(seed);
 auto t0=chrono::steady_clock::now();
 int bestU=1e9; vector<int> bestA; long long restarts=0,iters=0;
 while(chrono::duration<double>(chrono::steady_clock::now()-t0).count()<secs){
  restarts++;
  vector<int> A(P,0),cov(n+1,0);
  for(int i=0;i<P;i++){A[i]=(rng()%10<7)?0:(int)(rng()%ps[i]);for(int x:cls[i][A[i]])cov[x]++;}
  int U=0;for(int x=1;x<=n;x++)if(!cov[x])U++;
  long long budget=200000;
  vector<int> tabu(P,0);
  for(long long it=0;it<budget&&U>0;it++){
   iters++;
   if((it&0x3FFF)==0&&chrono::duration<double>(chrono::steady_clock::now()-t0).count()>=secs)break;
   double frac=(double)it/budget; double T=2.0*pow(0.02,frac);
   int i,na,delta;
   if(rng()%100<5){
     // min-conflicts: pick uncovered x, best prime move covering x
     int x;int tries=0;do{x=1+rng()%n;tries++;}while(cov[x]&&tries<100);
     if(cov[x]) continue;
     int bestd=1e9; vector<pair<int,int>> cand;
     for(int j=0;j<P;j++){
       int a=x%ps[j]; if(a==A[j])continue;
       int d=0; for(int y:cls[j][A[j]])if(cov[y]==1)d++;
       for(int y:cls[j][a])if(cov[y]==0)d--;
       if(d<bestd){bestd=d;cand={{j,a}};} else if(d==bestd)cand.push_back({j,a});
     }
     auto pr=cand[rng()%cand.size()]; i=pr.first;na=pr.second;delta=bestd;
     if(delta>0&&uniform_real_distribution<double>(0,1)(rng)>=exp(-delta/T)) continue;
   } else {
     i=rng()%P;int p=ps[i];
     if(rng()%10<8){int x;int tries=0;do{x=1+rng()%n;tries++;}while(cov[x]&&tries<50);na=x%p;}
     else na=rng()%p;
     if(na==A[i])continue;
     delta=0;for(int y:cls[i][A[i]])if(cov[y]==1)delta++;
     for(int y:cls[i][na])if(cov[y]==0)delta--;
     if(delta>0&&uniform_real_distribution<double>(0,1)(rng)>=exp(-delta/T))continue;
   }
   for(int y:cls[i][A[i]])cov[y]--;
   for(int y:cls[i][na])cov[y]++;
   A[i]=na;U+=delta;
   if(U<bestU){bestU=U;bestA=A;cerr<<"n="<<n<<" q="<<q<<" new best U="<<U<<" restart="<<restarts<<" it="<<it<<"\n";if(U==0)goto done;}
  }
 }
 done:
 cout<<"RESULT n="<<n<<" q="<<q<<" best_uncovered="<<bestU<<" restarts="<<restarts<<" iters="<<iters<<"\n";
 if(bestU<1000000000){cout<<"ASSIGNMENT";for(int i=0;i<P;i++)cout<<" "<<ps[i]<<":"<<bestA[i];cout<<"\n";}
 return bestU==0?0:1;
}
