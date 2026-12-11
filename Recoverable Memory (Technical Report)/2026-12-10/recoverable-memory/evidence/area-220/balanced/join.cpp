// Exact integer capacity join. Six-row slices come from the hash-checked JS catalogue.
#include <array>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;
using Slice=array<int,6>;
static vector<vector<Slice>> lists;
static array<vector<int>,2187> cells;
static array<int,343> cap;
static array<bool,2187> used;
static vector<int> choice;
bool join(size_t step,int count,int loss){
    if(step==choice.size())return true;
    for(auto &slice:lists.at(choice[step])){
        int n=0,addloss=0;array<int,6> added{};
        bool ok=true;
        for(int r:slice){
            if(used[r])continue;
            const auto &c=cells[r];
            addloss+=12-static_cast<int>(c.size());
            if(count+n+1>20||loss+addloss>20||any_of(c.begin(),c.end(),[](int i){return cap[i]==0;})){ok=false;break;}
            used[r]=true;added[n++]=r;
            for(int i:c)--cap[i];
        }
        bool hit=ok&&join(step+1,count+n,loss+addloss);
        while(n){int r=added[--n];used[r]=false;for(int i:cells[r])++cap[i];}
        if(hit)return true;
    }
    return false;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(int r=0;r<2187;r++){
        int code=r;array<int,7> v{};
        for(int i=6;i>=0;i--){v[i]=code%3;code/=3;}
        for(int i=0;i<7;i++)if(v[i]==0)for(int j=0;j<7;j++)if(v[j]==1)for(int k=0;k<7;k++)if(v[k]==2)cells[r].push_back(49*i+7*j+k);
    }
    string cmd;
    string geom;int classes=0,pass=0,star=0; bool last=false;vector<int> survivors,weak;
    while(cin>>cmd){
        if(cmd=="G"){cin>>geom;classes=pass=star=0;survivors.clear();weak.clear();}
        else if(cmd=="L"){
            int index,n;cin>>index>>n;if(index!=(int)lists.size())throw runtime_error("list id");
            auto &list=lists.emplace_back(n);
            for(auto &slice:list){for(int &r:slice){cin>>r;if(r<0||r>=2187||cells[r].empty())throw runtime_error("row");}
                auto copy=slice;sort(copy.begin(),copy.end());if(adjacent_find(copy.begin(),copy.end())!=copy.end())throw runtime_error("duplicate");}
        }else if(cmd=="T"||cmd=="S"||cmd=="A"){
            cap.fill(1);for(int i=0;i<10;i++){int w;cin>>w;++cap.at(w);}
            int n;cin>>n;choice.resize(n);for(int &i:choice)cin>>i;
            bool hit=(cmd!="A"||last)&&join(0,0,0);
            if(cmd=="T"){++classes;pass+=hit;last=hit;if(hit)weak.push_back(classes-1);}else if(cmd=="S")star+=hit;else if(hit)survivors.push_back(classes-1);
        }else if(cmd=="E"){cout<<geom<<" "<<classes<<" "<<pass<<" "<<star;for(int i:survivors)cout<<" "<<i;cout<<" |";for(int i:weak)cout<<" "<<i;cout<<endl;}
        else throw runtime_error("unknown record");
    }
}
