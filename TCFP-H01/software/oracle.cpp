#include <tcfp/model.hpp>
#include <iostream>
using namespace tcfp;
int main(){
 int n,flags,tag,reps,count;
 while(std::cin>>n>>flags>>tag>>reps>>count){
  Config cfg; cfg.nonlinear=flags;cfg.tag=tag;
  for(auto &w:cfg.weights)std::cin>>w;
  Grid x(n*n);
  for(auto &t:x)for(auto &q:t)std::cin>>q;
  std::vector<unsigned> program(count);
  for(auto &o:program)std::cin>>o;
  if(!std::cin)return 1;
  for(int j=0;j<reps;j++)for(auto o:program){
   cfg.decode(o);auto y=step(x,n,cfg);x=y.x;
   std::cout<<y.clocks+1;
   for(auto t:x)for(auto q:t)std::cout<<" "<<q;
   std::cout<<"\n";
  }
 }
}
