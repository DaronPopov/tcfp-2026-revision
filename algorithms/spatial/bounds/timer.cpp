#include <chrono>
#include <iostream>
#include <algorithm>
int main(){
    using C=std::chrono::steady_clock;
    long long t[10001];
    for(auto& v:t){
        auto a=C::now();
        v=std::chrono::duration_cast<std::chrono::nanoseconds>(C::now()-a).count();
    }
    std::sort(t,t+10001);
    std::cout<<"steady_clock consecutive reads min/median ns "<<t[0]<<" "<<t[5000]<<"\n";
}
