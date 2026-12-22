#define main benchmark_main
#include "bench.cpp"
#undef main
// Same bit-parallel propagation and observation. Prepared masks are an ablation only.
struct Step {U src,mask;bool changed;};
int main(){
    for(;;){
        Job j{};
        if(!(cin>>j.n>>j.k>>j.seed>>j.cad))break;
        j.read();
        if(j.k==2)continue;
        Step steps[16];
        U s=0,m=j.initial.mask;
        for(int t=0;t<16;t++){
            U a=s,b=m;
            for(auto e:j.ev[t]){
                U bit=1ULL<<e.i;
                s=e.x?s|bit:s&~bit;
                m=e.on?m|bit:m&~bit;
            }
            steps[t]={s,m,a!=s||b!=m};
        }
        for(int rep=-4;rep<31;rep++){
            long long t[2];
            for(int p=0;p<2;p++){
                int cut=(p+rep+4)%2;
                array<U,784> out{};
                auto start=Clock::now();
                for(int l=0;l<256;l++){
                    if(!cut){
                        #ifdef COMPACT
                        U src=0,mask=j.initial.mask,ans=0;
                        int o=0;
                        for(int t=0;t<16;t++){
                            U a=src,b=mask;
                            for(auto e:j.ev[t]){
                                U bit=1ULL<<e.i;
                                src=e.x?src|bit:src&~bit;
                                mask=e.on?mask|bit:mask&~bit;
                            }
                            if(a!=src||b!=mask)ans=j.bits(src,mask);
                            if((t+1)%j.cad==0)out[o++]=ans;
                        }
#else
                        State z=j.initial;
                        j.run(z,0,out.data());
#endif
                    }else{
                        U result=0;
                        int o=0;
                        for(int i=0;i<16;i++){
                            if(steps[i].changed)result=j.bits(steps[i].src,steps[i].mask);
                            if((i+1)%j.cad==0)out[o++]=result;
                        }
                    }
                    asm volatile("" ::: "memory");
                }
                t[cut]=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-start).count();
                assert(out==j.expected);
            }
            if(rep>=0)cout<<j.n<<','<<j.k<<','<<j.seed<<','<<j.cad<<','<<rep<<','<<t[0]<<','<<t[1]<<'\n';
        }
    }
}
