// Exhaust normalized integer alternating 2-cocycles on seven vertices, L1 <= 10.
// Coefficient bound |f(abc)|<=2 follows from L1>=5|f(abc)|.
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
int edge[7][7],a[15];
struct Tri {int x,y,z,last;};
vector<Tri> triangles;
vector<int> completed[15];
uint64_t powers[16],covered=0,nodes=0,counts[11]={0};
bool stopped=false;
chrono::steady_clock::time_point start;
ofstream catalog;
void dfs(int depth,int cost){
 if(stopped)return;
 if((++nodes&4095)==0 && chrono::duration<double>(chrono::steady_clock::now()-start).count()>20){stopped=true;return;}
 if(depth==15){
  ++covered;++counts[cost];catalog<<cost<<' ';
  for(int x:a)catalog<<char('2'+x);
  catalog<<'\n';return;
 }
 for(int value=-2;value<=2;++value){
  a[depth]=value;int next=cost+abs(value);bool allowed=true;
  for(int j:completed[depth]){
   auto t=triangles[j];int f=a[t.z]-a[t.y]+a[t.x];next+=abs(f);allowed=allowed && abs(f)<=2;
  }
  if(!allowed || next>10){covered+=powers[14-depth];continue;}
  dfs(depth+1,next);
  if(stopped)return;
 }
}
int main(int argc,char**argv){
 if(argc!=2)return 2;
 int n=0;for(int j=2;j<=6;++j)for(int i=1;i<j;++i)edge[i][j]=n++;
 for(int i=1;i<=6;++i)for(int j=i+1;j<=6;++j)for(int k=j+1;k<=6;++k){
  Tri t{edge[i][j],edge[i][k],edge[j][k],edge[j][k]};
  completed[t.last].push_back(triangles.size());triangles.push_back(t);
 }
 powers[0]=1;for(int i=1;i<=15;++i)powers[i]=5*powers[i-1];
 catalog.open(argv[1]);start=chrono::steady_clock::now();dfs(0,0);catalog.close();
 cout<<"{\"complete\":"<<(stopped?"false":"true")<<",\"nodes\":"<<nodes<<",\"covered_assignments\":"<<covered<<",\"total_assignments\":"<<powers[15]<<",\"remaining_assignments\":"<<powers[15]-covered<<",\"norm_counts\":{";
 for(int i=0;i<=10;++i){if(i)cout<<',';cout<<'"'<<i<<"\":"<<counts[i];}
 cout<<"},\"seconds_cap\":20}\n";
 return 0;
}
