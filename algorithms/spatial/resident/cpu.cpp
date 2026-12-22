// Native application reference. Two outputs only when the seam is requested.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <limits>
using I=int32_t;
using L=int64_t;
using Grid=std::array<I,49>;
I clip(L a){return I(std::clamp<L>(a,INT32_MIN,INT32_MAX));}

template<int N,bool detail,bool checkpoint,bool fast>
__attribute__((noinline)) void solve(const Grid& x,Grid& seam,Grid& out){
    if constexpr(!detail){
        if constexpr(fast){
            std::array<I,N> v{},p{};
            for(int r=0;r<N;r++) for(int c=0;c<N;c++){
                int i=r*N+c;
                v[c]=clip(L(v[c])+x[i]);
                p[c]=clip(L(p[c])+v[c]);
                if constexpr(checkpoint) seam[i]=v[c];
                out[i]=p[c];
            }
        }else{
            for(int c=0;c<N;c++){
                I v=0;
                for(int i=c;i<N*N;i+=N) seam[i]=v=clip(L(v)+x[i]);
                I p=0;
                for(int i=c;i<N*N;i+=N) out[i]=p=clip(L(p)+seam[i]);
            }
        }
    }else if constexpr(fast && N==2){
        // Two opposing pairs coincide. The second pass depends on own parity only.
        for(int i=0;i<4;i++){
            if constexpr(checkpoint) seam[i]=2*((x[i^1]>>2)+(x[i^2]>>2));
            I other=2*((x[i]>>2)+(x[i^3]>>2));
            out[i]=clip(L(x[i])-4*(other>>2));
        }
    }else{
        Grid scratch;
        auto sweep=[](const Grid& a,Grid& b){
            for(int i=0;i<N*N;i++){
                int r=i/N,c=i%N;
                b[i]=(a[(i+N*N-N)%(N*N)]>>2)+(a[(i+N)%(N*N)]>>2)+
                     (a[r*N+(c+1)%N]>>2)+(a[r*N+(c+N-1)%N]>>2);
            }
        };
        if constexpr(fast){
            // Reuse each quarter product for its four consumers.
            Grid tmp;
            for(int t=0;t<2;t++){
                for(int i=0;i<N*N;i++) tmp[i]=(t?seam[i]:x[i])>>2;
                for(int i=0;i<N*N;i++){
                    int r=i/N,c=i%N;
                    I z=tmp[(i+N*N-N)%(N*N)]+tmp[(i+N)%(N*N)]+
                        tmp[r*N+(c+1)%N]+tmp[r*N+(c+N-1)%N];
                    if(t) out[i]=clip(L(x[i])-z);
                    else seam[i]=z;
                }
            }
        }else{
            sweep(x,seam); sweep(seam,scratch);
            for(int i=0;i<N*N;i++) out[i]=clip(L(x[i])-scratch[i]);
        }
    }
}

template<int N,bool D,bool C,bool F> void test(const std::array<Grid,3>& in){
    Grid s{},y{};
    for(auto& x:in){
        solve<N,D,C,F>(x,s,y);
        for(int i=0;i<N*N;i++) std::cout<<y[i]<<' ';
        if(C) for(int i=0;i<N*N;i++) std::cout<<s[i]<<' ';
    }
    for(int trial=0;trial<13;trial++){
        auto a=std::chrono::steady_clock::now();
        for(int j=0;j<20000;j++) for(auto& x:in){
            solve<N,D,C,F>(x,s,y);
            asm volatile("" : : "r"(y.data()),"r"(s.data()) : "memory");
        }
        auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(
            std::chrono::steady_clock::now()-a).count();
        if(trial>=2) std::cout<<ns<<' ';
    }
    std::cout<<'\n';
}
template<int N,bool D> void group(){
    std::array<Grid,3> in{};
    for(auto& x:in) for(int j=0;j<N*N;j++) if(!(std::cin>>x[j])) std::exit(1);
    test<N,D,false,false>(in);test<N,D,false,true>(in);
    test<N,D,true,false>(in);test<N,D,true,true>(in);
}
int main(){group<2,false>();group<2,true>();group<7,false>();group<7,true>();}
