#include "light.hpp"
#include "village.hpp"
#include "land.hpp"
#include "action.hpp"
#include "lens.hpp"
#include <chrono>
int main(int argc,char **argv){
    if(argc!=5&&argc!=6)return 3;
    init();
    int w=atoi(argv[1]);
    Scene sc(w,atoi(argv[2]));
    if(argc==5){
      sc.render(atof(argv[3]),atof(argv[4]));
      cout<<"P6\n"<<w<<" "<<sc.h<<"\n255\n";
      fwrite(sc.out.data(),1,sc.out.size(),stdout);return 0;
    }
    vector<pair<int,int>> spans;int a,b;
    ifstream f(argv[3]);while(f>>a>>b)spans.emplace_back(a,b);
    if(spans.size()!=41)return 2;
    for(int i=atoi(argv[4]);i<atoi(argv[5]);i++){
      int j=0;while(j<int(spans.size())&&i>=spans[j].second)j++;
      if(j==41)return 4;
      float q=j+float(i-spans[j].first)/(spans[j].second-spans[j].first);
      sc.render(q,i/30.f);
      if(fwrite(sc.out.data(),1,sc.out.size(),stdout)!=sc.out.size())return 5;
    }
}
