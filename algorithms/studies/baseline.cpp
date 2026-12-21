#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
using Grid=std::array<int32_t,49>;
struct Case { Grid phase,bias,expected; };
int32_t add(int32_t a,int32_t b){
 return std::clamp<int64_t>(int64_t(a)+b,INT32_MIN,INT32_MAX);
}
Grid direct(const Case& c){
 Grid y=c.bias;
 for(int i=7;i<49;i++)y[i]=add(y[i],y[i-7]);
 return y;
}
Grid recurrent(const Case& c){
 Grid x=c.phase;
 for(int k=0;k<7;k++){
  for(int i=48;i>=7;i--)x[i]=add(x[i-7],c.bias[i]);
  std::copy_n(c.bias.begin(),7,x.begin());
 }
 return x;
}
Grid doubling(const Case& c){
 std::array<int64_t,49> v;
 std::copy(c.bias.begin(),c.bias.end(),v.begin());
 for(int d=7;d<49;d*=2)for(int i=48;i>=d;i--)v[i]+=v[i-d];
 Grid y;
 std::copy(v.begin(),v.end(),y.begin());
 return y;
}
template<Grid(*op)(const Case&)>
void time_set(const char* name,const std::vector<Case>& cases){
 std::vector<Grid> result(cases.size());
 for(int block=0;block<31;block++){
  auto t=std::chrono::steady_clock::now();
  for(int n=0;n<100;n++){
   for(size_t i=0;i<cases.size();i++)result[i]=op(cases[i]);
   asm volatile(""::"r"(result.data()):"memory");
  }
  auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-t).count();
  for(size_t i=0;i<cases.size();i++)if(result[i]!=cases[i].expected)std::abort();
  std::cout<<name<<","<<cases.size()<<","<<block<<","<<ns<<"\n";
 }
}
int main(){
 std::vector<Case> all,safe;
 for(int k=0;k<1052;k++){
  Case c;
  for(auto& v:c.phase)std::cin>>v;
  for(auto& v:c.bias)std::cin>>v;
  if(!std::cin)return 1;
  if(k<52)continue;
  c.expected=direct(c);all.push_back(c);
  bool ok=true;
  for(int i=7;i<49;i++)ok&=int64_t(c.expected[i-7])+c.bias[i]==c.expected[i];
  if(ok)safe.push_back(c);
 }
 std::cout<<"kernel,grids,block,ns_per_100_batches\n";
 time_set<direct>("direct",all);
 time_set<recurrent>("recurrence",all);
 time_set<direct>("directSafe",safe);
 time_set<doubling>("doublingSafe",safe);
}
