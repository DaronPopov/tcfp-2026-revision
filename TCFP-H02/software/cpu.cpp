#include <tcfp/model.hpp>
#include <chrono>
#include <iostream>
using namespace tcfp;
int main(){
 int id,h,t,r,n;
 while(std::cin>>id>>h>>t>>r>>n){
  Config cfg;cfg.nonlinear=h;cfg.tag=t;
  for(auto &v:cfg.weights)std::cin>>v;
  Grid init(4),expected(4);
  for(auto &site:init)for(auto &v:site)std::cin>>v;
  std::vector<unsigned> ops(n);
  for(auto &v:ops)std::cin>>v;
  for(auto &site:expected)for(auto &v:site)std::cin>>v;
  if(!std::cin)return 1;
  for(int rep=0;rep<=100;rep++){
   auto start=std::chrono::steady_clock::now();
   Config state=cfg;
   auto x=init;
   for(int i=0;i<r;i++)for(auto op:ops){
    state.decode(op);
    x=step(x,2,state).x;
   }
   if(x!=expected)return 2;
   auto end=std::chrono::steady_clock::now();
   if(rep)std::cout<<id<<","<<rep<<","<<std::chrono::duration_cast<std::chrono::nanoseconds>(end-start).count()<<"\n";
  }
 }
}
