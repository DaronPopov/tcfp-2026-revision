// A05 cold-window measurements. No driver, sockets or serial port.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <omp.h>
#include <string>
#include <vector>
using namespace std;
#ifdef A05_MASKED
constexpr bool masked=true;
#else
constexpr bool masked=false;
#endif
using L=int64_t;
using B=uint8_t;
using Wide=__int128_t;
using Timer=chrono::steady_clock;
constexpr L M=2147483647;
vector<B> hexdata(){
    string s;cin>>s;
    vector<B> out;
    for(size_t i=0;i<s.size();i+=2) out.push_back(stoul(s.substr(i,2),nullptr,16));
    return out;
}
struct Window{
    int n,d,t;
    string name;
    vector<int16_t> x;
    vector<int> energy,ids,end,ref;
    vector<L> hi,expected;
    vector<B> ans,oracle,req,rep,wire;
    bool load(){
        if(!(cin>>name>>n>>d>>t)) return false;
        assert((n==2||n==7)&&d>=1&&d<=257&&t>=1&&t<=29);
        x.resize(d*t);ref.resize(d);expected.resize(d);
        for(auto& v:x)cin>>v;
        for(auto& v:ref)cin>>v;
        for(auto& v:expected)cin>>v;
        oracle=hexdata();req=hexdata();rep=hexdata();
        energy.resize(d);hi.resize(d);ids.resize(d);end.resize(d);
        ans.resize(d*d);wire.resize(req.size());
        return true;
    }
    void cpu(){
        for(int i=0;i<d;i++){
            L e=0;
            for(int j=0;j<t;j++){int v=x[i*t+j];e+=v*v;}
            hi[i]=e;energy[i]=min(e,M);
        }
    }
    void device(){
        size_t w=0,z=0;
        auto put=[&](int v){wire[w++]=B(v);};
        auto word=[&](uint32_t v){for(int b=24;b>=0;b-=8) put(v>>b);};
        auto get=[&](){return rep.at(z++);};
        auto read=[&](){L v=0;for(int b=0;b<4;b++)v=v*256+get();return v;};
        auto ack=[&](){if(get()!=6)abort();};
        put('B');put(7);put(29);word(0x04010003);
        for(int a:{7,8,9,10,11,13}){put(a);word(a==7?65536:0);}
        ack();
        int words=masked?2*n:n+1;
        put('P');put(0);put(words);word(0x70a);word(0x43b);
        for(int i=1;i<n;i++){if(masked)word(0x44a);word(0x4e8);}
        ack();
        fill(hi.begin(),hi.end(),0);fill(energy.begin(),energy.end(),0);
        for(int h=0;h<d;h+=n)for(int a=0;a<t;a+=n){
            int count=min(n,d-h);
            put('L');put(n*n);
            for(int r=0;r<n;r++)for(int c=0;c<n;c++){
                int v=(c<count && a+r<t)?x[(h+c)*t+a+r]:0;
                put(16*r+c);word(256*v);word(masked && r<n-1?65536:0);word(0);word(0);
            }
            ack();
            for(int v:{89,1,0,0,1,0,0,0,words,0,1})put(v);
            if(read()!=65540)abort();
            put('Q');put(count);
            for(int i=0;i<count;i++)put(16*(n-1)+i);
            ack();
            for(int i=h;i<h+count;i++){
                L p=read(),f=read(),u=read(),b=read();
                int v=a+n<=t?x[i*t+a+n-1]:0;
                if(f||b!=v*v||u>M||p!=min(M,u+b))abort();
                energy[i]=min(M,energy[i]+p);
                hi[i]+=p==M?L(min(n,t-a))*(1LL<<30):p;
            }
        }
        if(w!=wire.size()||z!=rep.size())abort();
        asm volatile(""::"r"(wire.data()):"memory");
    }
    int schedule(bool direct){
        int m=0;
        for(int i=0;i<d;i++)if(hi[i])ids[m++]=i;
        if(direct){fill_n(end.begin(),m,m);return m;}
        sort(ids.begin(),ids.begin()+m,[&](int i,int j){
            return hi[i]!=hi[j]?hi[i]>hi[j]:i<j;
        });
        L k=L(t)*512*512;
        int last=m;
        for(int a=0;a<m;a++){
            while(last>a+1 && Wide(hi[ids[a]])*hi[ids[last-1]]<Wide(k)*k)--last;
            if(last<=a+1)return a;
            end[a]=last;
        }
        return m;
    }
    void row(int a){
        int i=ids[a];
        for(int b=a+1;b<end[a];b++){
            int j=ids[b];
            L dot=0;
            for(int r=0;r<t;r++) dot+=int(x[i*t+r])*int(x[j*t+r]);
            ans[min(i,j)*d+max(i,j)]=abs(dot)>=L(t)*512*512;
        }
    }
    void downstream(int rows,int nt){
        fill(ans.begin(),ans.end(),0);
        if(nt==1){for(int a=0;a<rows;a++)row(a);}
        else{
            #pragma omp parallel for schedule(static,1) num_threads(nt)
            for(int a=0;a<rows;a++)row(a);
        }
        asm volatile(""::"r"(ans.data()),"r"(energy.data()):"memory");
    }
    void benchmark(int mode,int nt){
        auto prep=[&](){if(mode==2)device();else cpu();};
        auto job=[&](){prep();int rows=schedule(!mode);downstream(rows,nt);};
        job();
        assert(energy==ref && ans==oracle);
        if(mode==2)assert(hi==expected && wire==req);
        int rows=schedule(!mode);
        vector<int> load(nt);
        for(int i=0;i<rows;i++)load[i%nt]+=end[i]-i-1;
        int count=accumulate(load.begin(),load.end(),0);
        int loops=d>100?8:32;
        cout<<name<<','<<n<<','<<mode<<','<<nt<<','<<count<<','<<*max_element(load.begin(),load.end())<<','<<loops;
        auto measure=[&](auto fn){
            for(int b=0;b<13;b++){
                auto begin=Timer::now();
                for(int l=0;l<loops;l++)fn();
                auto ns=chrono::duration_cast<chrono::nanoseconds>(Timer::now()-begin).count();
                if(b>=2)cout<<','<<ns;
            }
        };
        measure(job);
        measure([&](){prep();asm volatile(""::"r"(hi.data()),"r"(energy.data()):"memory");});
        measure([&](){int m=schedule(!mode);asm volatile(""::"r"(m),"r"(ids.data()),"r"(end.data()):"memory");});
        measure([&](){downstream(rows,nt);});
        assert(energy==ref && ans==oracle);
        cout<<'\n';
    }
};
int main(){
    omp_set_dynamic(0);
    #pragma omp parallel num_threads(4)
    {assert(omp_get_num_threads()==4);assert(omp_get_place_num()==omp_get_thread_num());}
    Window w;
    while(w.load())for(int n:{1,4})for(int m:{0,1,2})w.benchmark(m,n);
}
