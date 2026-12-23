// Resident legal-frame CPU comparator. Each history begins at init.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <immintrin.h>
#include <iostream>
#include <string>
using U = uint64_t;
struct alignas(64) Input { int8_t v[64]; };
struct Reply {
    U map, delta;
    uint8_t trip, epoch, clear, configured, error;
    bool operator==(const Reply&) const = default;
};
using Stream = std::array<Input,33>;
using Output = std::array<Reply,33>;
struct Table {
    U reach[64]{}, chunk[8][256]{};
    void load(int n) {
        for (int i=0;i<n*n;i++) std::cin>>reach[i];
        for (int j=0;j<8;j++)
            for (unsigned v=1;v<256;v++)
                chunk[j][v]=chunk[j][v&(v-1)]|reach[8*j+std::countr_zero(v)];
    }
};
template<int N,bool Native,bool Chunks>
__attribute__((noinline)) void run(const Stream& in,Output& out,const Table& table,bool ring){
    constexpr int M=N*N;
    constexpr U all=~U(0)>>(64-M), row=(U(1)<<N)-1;
    U prior=0,x=0,trip=0;
    out[0]={0,0,0,0,0,1,0};
    for(unsigned t=1;t<33;t++){
        U b=0;
        for(int j=0;j<M;j+=32){
            auto v=_mm256_loadu_si256(reinterpret_cast<const __m256i*>(in[t].v+j));
            auto flag=_mm256_cmpgt_epi8(v,_mm256_set1_epi8(9));
            b|=U(unsigned(_mm256_movemask_epi8(flag)))<<j;
        }
        b&=all;
        if(b!=prior){
            if(ring){
                if(Native)trip=b?row:0;
                else{
                    trip=0;
                    for(int i=0;i<N;i++)trip|=b>>(i*N);
                    trip&=row;
                }
                x=trip*(all/row);
            }else{
                x=0;
                if(Chunks){
                    for(int j=0;j<(M+7)/8;j++)x|=table.chunk[j][(b>>(8*j))&255];
                }else{
                    for(U rest=b;rest;rest&=rest-1)x|=table.reach[std::countr_zero(rest)];
                }
                trip=row;
                for(int i=0;i<N;i++)trip&=x>>(N*i);
            }
        }
        out[t]={x,prior^b,uint8_t(trip),uint8_t(t),uint8_t(ring && (prior&~b)),1,0};
        prior=b;
    }
}
uint64_t now(){
    timespec ts;
    int rc=clock_gettime(CLOCK_MONOTONIC_RAW,&ts);
    assert(!rc);
    return U(ts.tv_sec)*1000000000+ts.tv_nsec;
}
template<int N,bool Native> void measure(const std::string& key,const std::string& hash){
    Table tbl; tbl.load(N);
    Stream in{};Output expected{},out{};
    for(int k=0;k<44;k++){
        int seed;std::string job;bool ring;
        std::cin>>seed>>job>>ring;
        for(int t=0;t<=32;t++){
            std::string hex;U map,delta;unsigned trip,clear;
            std::cin>>hex>>map>>delta>>trip>>clear;
            assert(std::cin && hex.size()==2*N*N);
            for(int i=0;i<N*N;i++)
                in[t].v[i]=int8_t(std::stoi(hex.substr(hex.size()-2-2*i,2),nullptr,16));
            expected[t]={map,delta,uint8_t(trip),uint8_t(t),uint8_t(clear),1,0};
        }
        for(int method=0;method<=1;method++){
            auto solve=method?run<N,Native,true>:run<N,Native,false>;
            solve(in,out,tbl,ring);assert(out==expected);
            for(int cold=0;cold<=1;cold++){
                int reps=cold?1:512;
                for(int sample=-6;sample<31;sample++){
                    if(cold){
                        for(auto& v:in)_mm_clflush(&v);
                        _mm_mfence();
                    }
                    auto start=now();
                    for(int i=0;i<reps;i++){
                        solve(in,out,tbl,ring);
                        asm volatile(""::"m"(out):"memory");
                    }
                    auto ns=now()-start;
                    assert(out==expected);
                    if(sample>=0)
                        std::cout<<key<<','<<hash<<','<<seed<<','<<job<<','<<method<<','<<cold
                                 <<','<<sample<<','<<ns<<','<<reps<<'\n';
                }
            }
        }
    }
}
int main(){
    timespec ts;
    assert(!clock_getres(CLOCK_MONOTONIC_RAW,&ts));
    std::cerr<<"CLOCK_MONOTONIC_RAW resolution ns "<<ts.tv_nsec<<'\n';
    std::string key,hash;
    std::cout<<"profile,hash,seed,case,method,cold,sample,ns,reps\n";
    while(std::cin>>key>>hash){
        bool native=key[0]=='N';
        switch(key.back()){
#define SIDE(n) case '0'+n: if(native)measure<n,true>(key,hash);else measure<n,false>(key,hash); break
            SIDE(2);SIDE(7);SIDE(8);
#undef SIDE
            default: return 1;
        }
    }
}
