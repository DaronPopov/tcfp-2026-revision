// GCC x86-64. Each input is the complete signed frame. No event trace enters run.
#include <array>
#include <cassert>
#include <bit>
#include <chrono>
#include <cstdint>
#include <immintrin.h>
#include <iostream>
#include <string>
#include <algorithm>
using U=uint64_t;
using Clock=std::chrono::steady_clock;
struct Pair{U map,trip;bool operator==(const Pair&) const=default;};
using Results=std::array<Pair,33>;
struct alignas(64) Input{int8_t raw[32][64];};
template<int N> constexpr U gates(){
 U v=0;
 for(int i=0;i<N*N;i++)if((i/N+i%N)%N<N-1)v|=U(1)<<i;
 return v;
}
template<int N,bool Cache> __attribute__((noinline))
void run(const Input& in,Results& out,bool ring){
 constexpr int M=N*N;
 constexpr U all=~U(0)>>(64-M),row=(1u<<N)-1,left=all/row,mask=gates<N>();
 U prior=0,x=0,trip=0;
 out[0]={0,0};
 for(int t=0;t<32;t++){
  U b=0;
  for(int j=0;j<M;j+=32){
   auto v=_mm256_loadu_si256(reinterpret_cast<const __m256i*>(in.raw[t]+j));
   auto on=_mm256_cmpgt_epi8(v,_mm256_set1_epi8(9));
   b|=U(unsigned(_mm256_movemask_epi8(on)))<<j;
  }
  b&=all;
  if(!Cache || b!=prior){
   if(ring){
    U c=0;
    for(int i=0;i<N;i++)c|=b>>(N*i);
    trip=c&row;x=trip*left;
   }else{
    if(Cache && !((b^prior)&mask)){
     // Terminal source replacement. Inbound state has not changed.
     U z=x&mask;
     x=b|(((z<<N)&all)|(z>>(M-N)))|((z<<1)&all&~left)|((z>>(N-1))&left);
    }else{
     x=b;
     for(int i=1;i<N;i++){
      U z=x&mask;
      U y=b|(((z<<N)&all)|(z>>(M-N)))|((z<<1)&all&~left)|((z>>(N-1))&left);
      if(Cache && y==x)break;
      x=y;
     }
    }
    trip=row;
    for(int i=0;i<N;i++)trip&=x>>(i*N);
   }
   prior=b;
  }
  out[t+1]={x,trip};
 }
}
template<int N> void measure(){
 Input in{}; Results expected{},out{};
 int k=0;
 for(int j=0;j<44;j++){
   int ring=0;
   for(int i=0;i<=32;i++){
    int t,h,r;std::string hex,y,tmp;
    std::cin>>ring>>t>>hex>>y>>h>>r>>tmp;
    assert(std::cin && t==i);
    for(int z=0;z<h;z++)std::cin>>tmp>>tmp>>tmp;
    hex=std::string(2*N*N-hex.size(),'0')+hex;
    if(i)for(int q=0;q<N*N;q++)in.raw[i-1][q]=int8_t(std::stoi(hex.substr(hex.size()-2-2*q,2),nullptr,16));
    U x=std::stoull(y,nullptr,16),trip=0;
    for(int c=0;c<N;c++){
     bool ok=true;
     for(int u=0;u<N;u++)ok&=bool(x>>(u*N+c)&1);
     trip|=U(ok)<<c;
    }
    expected[i]={x,trip};
   }
   for(int method=0;method<2;method++){
    auto call=method?run<N,true>:run<N,false>;
    call(in,out,ring);assert(out==expected);
    for(int cold=0;cold<=1;cold++){
     int reps=cold?1:512;
     for(int b=-6;b<31;b++){
      if(cold){
       for(auto &v:in.raw)_mm_clflush(v);
       _mm_mfence();
      }
      auto t0=Clock::now();
      for(int q=0;q<reps;q++){
       call(in,out,ring);
       asm volatile(""::"m"(out):"memory");
      }
      auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-t0).count();
      assert(out==expected);
      if(b>=0)std::cout<<N<<','<<k<<','<<method<<','<<cold<<','<<b<<','<<ns<<','<<reps<<'\n';
     }
    }
   }
   k++;
 }
}
int main(){measure<2>();measure<7>();measure<8>();}
