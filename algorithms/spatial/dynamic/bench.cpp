#include <bits/stdc++.h>
#include <immintrin.h>
using namespace std;
using U=uint64_t;
using Clock=chrono::steady_clock;
constexpr int H=INT_MAX;
int sat(long long x){return clamp(x,(long long)INT_MIN,(long long)INT_MAX);}
struct Edit {int i,x,on;};
struct alignas(64) State {
    U sources=0,mask=0,answer=0;
    int b[49]{},p[49]{},gen[49]{};
};
struct Job {
    int n,k,seed,cad,m;
    U left=0,all,child[49]{};
    int north[49],west[49],order[49],index[49];
    vector<Edit> ev[16];
    State initial;
    array<U,784> expected{};
    void read(){
        m=n*n; all=(1ULL<<m)-1;
        int h=0;
        for(int r=0;r<n;r++)for(int i=0;i<m;i++)if((i/n+i%n)%n==r){
            order[h]=i;index[i]=h++;
            if(r<n-1 || k==1)initial.mask|=1ULL<<i;
        }
        for(int i=0;i<m;i++){
            north[i]=(i+m-n)%m;west[i]=i/n*n+(i%n+n-1)%n;
            if(i%n==0)left|=1ULL<<i;
            child[north[i]]|=1ULL<<index[i];child[west[i]]|=1ULL<<index[i];
        }
        for(auto& edits:ev){
            int len;cin>>len;edits.resize(len);
            for(auto& e:edits)cin>>e.i>>e.x>>e.on;
        }
        for(int i=0;i<16/cad*(k==2?m:1);i++){
            long long v;cin>>v;expected[i]=U(v);
        }
        assert(cin);
    }
    U bits(U b,U mask)const{
        if(k==1){
            U cols=0;
            for(int i=0;i<m;i+=n)cols|=b>>i;
            return (cols&((1ULL<<n)-1))*(all/((1ULL<<n)-1));
        }
        U p=b;
        for(int a=1;a<n;a++){
            U s=p&mask;
            U down=((s<<n)&all)|(s>>(m-n));
            U right=((s<<1)&all&~left)|((s>>(n-1))&left);
            U q=b|down|right;
            if(q==p)break;
            p=q;
        }
        return p;
    }
    void run(State& z,int mode,U* out)const{
        for(int t=0;t<16;t++){
            U dirty=0;
            bool changed=false,del=false;
            for(auto e:ev[t]){
                U bit=1ULL<<e.i;
                bool old=z.mask&bit;
                if(k<2 && mode==0){
                    changed|=old!=bool(e.on)||bool(z.sources&bit)!=bool(e.x);
                    z.sources=e.x?z.sources|bit:z.sources&~bit;
                }else{
                    if(old==bool(e.on)&&z.b[e.i]==e.x)continue;
                    changed=true;del|=z.b[e.i]&&!e.x;
                    z.b[e.i]=e.x;
                    dirty|=1ULL<<index[e.i];z.gen[e.i]=t+1;
                    if(old!=bool(e.on)){
                        dirty|=child[e.i];
                        for(U q=child[e.i];q;q&=q-1)z.gen[order[countr_zero(q)]]=t+1;
                    }
                }
                z.mask=e.on?z.mask|bit:z.mask&~bit;
            }
            if(k<2 && mode==0){
                if(changed)z.answer=bits(z.sources,z.mask);
            }else if(k==1){
                // Worklist, re-seed all live sources after deletion.
                if(changed){
                    int q[49],h=0,tail=0;
                    if(del||mode==1)z.answer=0;
                    for(int i=0;i<m;i++)if(z.b[i]&&!(z.answer>>i&1)){
                        q[tail++]=i;z.answer|=1ULL<<i;
                    }
                    while(h<tail){
                        int j=(q[h++]+n)%m;
                        if(!(z.answer>>j&1)){q[tail++]=j;z.answer|=1ULL<<j;}
                    }
                }
            }else if(changed){
                auto update=[&](int i){
                    int a=north[i],b=west[i];
                    int l=(z.mask>>a&1)?z.p[a]:0,r=(z.mask>>b&1)?z.p[b]:0;
                    int p=k==2?sat((long long)sat((long long)l+r)+z.b[i]):l|r|z.b[i];
                    if(z.p[i]!=p){
                        z.p[i]=p;
                        if(k<2)z.answer^=1ULL<<i;
                        if((z.mask>>i)&1){
                            if(mode==2)dirty|=child[i];
                            if(mode==3)for(U q=child[i];q;q&=q-1)z.gen[order[countr_zero(q)]]=t+1;
                        }
                    }
                };
                if(mode==2)while(dirty){
                    int i=order[countr_zero(dirty)];dirty&=dirty-1;update(i);
                }else for(int a=0;a<m;a++){
                    int i=order[a];if(mode==1||z.gen[i]==t+1)update(i);
                }
            }
            if((t+1)%cad==0){
                if(k==2){for(int i=0;i<m;i++)*out++=U(z.p[i]);}
                else *out++=z.answer;
            }
        }
    }
};
int main(){
    for(;;){
        Job j{};
        if(!(cin>>j.n>>j.k>>j.seed>>j.cad))break;
        j.read();
        for(int mode=j.k==2?1:0;mode<=(j.k==1?2:3);mode++){
            alignas(64) State states[16];
            array<array<U,784>,16> out{};
            for(int cold:{0,1}){
                cout<<j.n<<','<<j.k<<','<<j.seed<<','<<j.cad<<','<<mode<<','<<cold;
                for(int rep=-4;rep<31;rep++){
                    for(auto& z:states)z=j.initial;
                    if(cold)for(auto& z:states)
                        for(size_t i=0;i<sizeof z;i+=64)_mm_clflush((char*)&z+i);
                    _mm_mfence();
                    auto start=Clock::now();
                    for(int i=0;i<16;i++)j.run(states[i],mode,out[i].data());
                    asm volatile("" ::: "memory");
                    auto ns=chrono::duration_cast<chrono::nanoseconds>(Clock::now()-start).count();
                    if(rep>=0)cout<<','<<ns;
                    for(auto& v:out)assert(v==j.expected);
                }
                cout<<endl;
            }
        }
    }
    return 0;
}
