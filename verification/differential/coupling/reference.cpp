#include <iostream>
#include <tcfp/model.hpp>
int main(){
  tcfp::Tile p,w;
  int mode;
  while(std::cin>>mode){
    for(auto &x:p) std::cin>>x;
    for(auto &x:w) std::cin>>x;
    std::cout<<tcfp::couple(p,w,false,mode)<<'\n';
  }
}
