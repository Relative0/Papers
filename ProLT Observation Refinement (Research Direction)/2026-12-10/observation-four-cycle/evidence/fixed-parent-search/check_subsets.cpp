// Independent all-subset Euler test. Counts alternating chains ending at each world.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
int main(){
    int n,m; if(!(cin>>n>>m)||n!=23)return 1;
    vector<int> bits(n);for(auto &b:bits)cin>>b;
    vector<vector<int>> rel(n,vector<int>(n));
    for(int i=0;i<m;i++){int a,b;cin>>a>>b;rel[a][b]=1;}
    int core[4];for(auto &c:core)cin>>c;
    for(int k=0;k<n;k++)for(int i=0;i<n;i++)for(int j=0;j<n;j++)
        rel[i][j]|=rel[i][k]&rel[k][j];
    vector<int> order,degree(n),split(n);
    int nsplit=0;
    for(int i=0;i<n;i++){
        if(rel[i][i])return 2;
        if(bits[i]==3)split[i]=1<<nsplit++;
        for(int j=0;j<n;j++)degree[i]+=rel[j][i];
        order.push_back(i);
    }
    if(nsplit!=19)return 3;
    sort(order.begin(),order.end(),[&](int a,int b){return degree[a]<degree[b];});
    vector<int> worlds,needed;
    for(int v:order)for(int b=0;b<2;b++)if(bits[v]&(1<<b)){
        worlds.push_back(2*v+b);needed.push_back(split[v]);
    }
    auto less=[&](int x,int y){return x!=y&&(x%2<=y%2)&&(x/2==y/2||rel[x/2][y/2]);};
    int nw=worlds.size();vector<uint64_t> predecessors(nw);
    for(int i=0;i<nw;i++)for(int j=0;j<i;j++)
        if(less(worlds[j],worlds[i]))predecessors[i]|=uint64_t(1)<<j;
    // Only four tests suffice. Compute them directly without subset transforms.
    vector<int> core_masks={0,15,5,9},target={1,0,1,2},survive(4);
    vector<uint64_t> link(4);
    for(int t=0;t<4;t++)for(int i=0;i<nw;i++){
        bool ok=true;
        for(int k=0;k<4;k++)if(core_masks[t]&(1<<k)){
            int c=2*core[k]+(k>=2);
            ok=ok&&(less(c,worlds[i])||less(worlds[i],c));
        }
        if(ok)link[t]|=uint64_t(1)<<i;
    }
    int last=-1;
    for(int s=0;s<(1<<nsplit);s++){
        uint64_t mask=0;
        for(int i=0;i<nw;i++)if(!needed[i]||(needed[i]&s))mask|=uint64_t(1)<<i;
        for(int t=0;t<4;t++){
            auto active=mask&link[t];auto todo=active;int chi=0;int weights[64]={};
            while(todo){
                int i=__builtin_ctzll(todo);todo&=todo-1;int value=1;
                auto pred=active&predecessors[i];
                while(pred){value-=weights[__builtin_ctzll(pred)];pred&=pred-1;}
                weights[i]=value;chi+=value;
            }
            if(chi!=target[t])break;
            survive[t]++;
            if(t==3)last=s;
        }
    }
    for(int x:survive)cout<<x<<" ";
    cout<<last<<"\n";
}
