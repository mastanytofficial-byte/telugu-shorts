#include "mill.hpp"
#include "float.hpp"
#include "siphon.hpp"
// stdin: shot index, local fraction absolute seconds, mouth aperture. stdout: RGB24.
int main(int argc,char**argv){
 if(argc!=3)return 2;
 const string id=argv[1]; int width=std::stoi(argv[2]);
 if(width<180||width>1440||width%9)return 2;
 Mill mill(width,width/9*16);
 Tank tank(width,width/9*16);
 Siphon siphon(width,width/9*16);
 int i;float u,t,mouth;
 float activity=0;
 while(std::cin>>i>>u>>t>>mouth){
    if(mouth<0||mouth>1)return 2;
    mill.talk=tank.talk=siphon.talk=mouth;
    if(i<0||i>=35||u<0||u>1||t<0)return 2;
    const vector<unsigned char>* data;
    if(id=="float"){tank.show(i,u,t);data=&tank.image;activity=tank.activity;}
    else if(id=="mill"){mill.show(i,u,t);data=&mill.image;activity=mill.activity;}
    else if(id=="siphon"){siphon.show(i,u,t);data=&siphon.image;activity=siphon.activity;}
    else return 2;
    std::cout.write((const char*)&activity,sizeof(float));
    std::cout.write((const char*)data->data(),data->size());
 }
 return 0;
}
