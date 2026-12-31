#include "scheduler.hpp"
#include <cassert>
#include <cstdio>
using namespace lab;
int main(){
 assert(recommendedWorkers(1,8)==1&&recommendedWorkers(4,8)==1&&recommendedWorkers(8,8)==2&&recommendedWorkers(16,8)==2&&recommendedWorkers(32,1)==1);
 puts("PASS load-aware candidate and single-CPU fallback");
 for(int n:{1,2,4,8,16,32})for(int w:{1,2,4,8})if(w<=n){
  for(int mode=0;mode<3;mode++){
   Plan p(n,w,mode);int seen[32]={};int total=0;
   for(int i=0;i<w;i++){for(int k=0;k<p.lanes[i].count;k++){int track=p.lanes[i].ids[k];assert(track>=0&&track<n);seen[track]++;total++;}
    assert(p.lanes[i].count==n/w);}
   for(int i=0;i<n;i++)assert(seen[i]==1);
   assert(total==n&&p.participates==(mode!=0&&w>1));
  }
 }
 puts("PASS all 18 compatible matrices each profile: stable ownership and exact partition");
 CpuTopology cpu=CpuTopology::detect();assert(cpu.count>=1);
 printf("PASS OS affinity allowed CPUs=%d low-mask=%llx\n",cpu.count,(unsigned long long)cpu.lowMask);
 Metric m;for(int i=1;i<=100;i++)m.add(i*100000);assert(m.meanUs()==5050&&m.maxUs()==10000&&m.p99Us()>=9900);
 puts("PASS histogram bounds, mean, max");
}
