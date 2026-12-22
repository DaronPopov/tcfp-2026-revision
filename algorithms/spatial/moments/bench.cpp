// Offline fixture replay only. One resident, hot input. No device calls.
#include <bits/stdc++.h>
using namespace std;
using I=int64_t;
using Buf=vector<uint8_t>;
Buf readfile(string path){
    ifstream f(path,ios::binary);
    assert(f);
    return Buf(istreambuf_iterator<char>(f),{});
}
void put(Buf& b,I x,int len=4){
    for(int i=len-1;i>=0;i--) b.push_back(uint64_t(x)>>(8*i));
}
I get(const uint8_t* p,int n){
    uint64_t v=0;
    for(int i=0;i<n;i++) v=(v<<8)|p[i];
    return n==4?int32_t(v):I(v);
}
struct Input {
    int id,d,t;
    vector<int16_t> x;
    void header(Buf& z) const{
        z.clear();put(z,0x4d303631);put(z,id);put(z,d,2);put(z,t,2);
    }
    void cpu(Buf& z) const{
        header(z);
        for(int i=0;i<d;i++){
            int s=0; I e=0;
            for(int j=0;j<t;j++){int k=x[i*t+j];s+=k;e+=k*k;}
            put(z,s);put(z,e,8);
        }
    }
    void direct(int c,I* out) const{
        for(int i=0;i<d;i++){
            I e=0;
            for(int j=0;j<t;j++){I v=x[i*t+j]-c;e+=v*v;}
            out[i]=e;
        }
    }
};
// Fixed schema, validated once on entry into an immutable session.
void validate(const Buf& z,int id,int d,int t){
    assert(z.size()==12u*(d+1) && get(z.data(),4)==0x4d303631 &&
           get(&z[4],4)==id && get(&z[8],2)==d && get(&z[10],2)==t);
    for(int i=1;i<=d;i++){
        I s=get(&z[12*i],4),e=get(&z[12*i+4],8);
        assert(e>=0 && e<=I(t)*268435456 && s*s<=t*e && (s-e)%2==0);
    }
}
void query(const Buf& z,int c,I* out){
    int d=get(&z[8],2),t=get(&z[10],2);
    for(int i=1;i<=d;i++)
        out[i-1]=get(&z[12*i+4],8)-2*c*get(&z[12*i],4)+I(t)*c*c;
}
struct Replay{
    int n,route;
    Buf tx,rx;
    void build(const Input& in,Buf& z){
        bool fresh=route==0;
        tx.clear();
        size_t pos=0;
        auto take=[&](int k){
            assert(pos+k<=rx.size());
            pos+=k;return get(&rx[pos-k],k);
        };
        auto byte=[&](int v){tx.push_back(v);};
        auto word=[&](int v){put(tx,v);};
        auto half=[&](int v){put(tx,v,2);};
        auto ack=[&]{I r=take(1);assert(r==6);};
        byte('B');byte(7);byte(29);word(0x04010003);
        for(int i:{7,8,9,10,11,13}){byte(i);word(i==7?65536:0);}
        ack();byte('P');half(2*n);
        if(fresh){
            for(int i=1;i<n;i++)word(0x4e8);
            word(0x70a);word(0x43b);
        }else{
            word(0x50a);
            for(int i=2;i<n;i++)word(0x4e8);
            word(0x7e8);word(0x41b);
        }
        for(int i=1;i<n;i++)word(fresh?0x4e8:0x468);
        ack();
        auto launch=[&](int a,int k){
            byte('Y');byte(1);byte(0);half(1);half(a);half(k);half(1);
            I r=take(4);assert(r==65540);
        };
        in.header(z);
        for(int c=0;c<in.d;c+=n){
            int m=min(n,in.d-c);
            I S[7]={},E[7]={};
            for(int a=0;a<in.t;a+=n){
                auto load=[&]{
                    byte('L');byte(n*n);
                    for(int i=0;i<n;i++)for(int j=0;j<n;j++){
                        int k=i+a<in.t && j<m?in.x[(c+j)*in.t+a+i]:0;
                        byte(i*16+j);word(256*k);word(0);word(0);word(256*k);
                    }
                    ack();
                };
                auto read=[&](bool sum){
                    byte('Q');byte(m);
                    for(int j=0;j<m;j++)byte(16*(n-1)+j);
                    ack();
                    for(int j=0;j<m;j++){
                        I p=take(4),f=take(4),u=take(4),b=take(4);
                        if(sum || !fresh){
                            I v=sum?p:b;assert(v%256==0 && abs(v)<=256*n*16384);
                            S[j]+=v/256;
                        }
                        if(!sum){
                            I k=a+n<=in.t?in.x[(c+j)*in.t+a+n-1]:0;
                            assert(u>=0 && p==u+k*k && (fresh?b:f)==k*k);
                            E[j]+=p;
                        }
                    }
                };
                load();
                if(route==2) launch(0,2*n);
                else{
                    launch(0,n-fresh);
                    if(fresh){read(true);load();}
                    launch(n-fresh,n+fresh);
                }
                read(false);
            }
            for(int j=0;j<m;j++){put(z,S[j]);put(z,E[j],8);}
        }
        assert(pos==rx.size());
    }
};
template<class F> void measure(string name,int loops,F fn){
    cout<<name<<','<<loops;
    for(int sample=-2;sample<11;sample++){
        auto start=chrono::steady_clock::now();
        for(int l=0;l<loops;l++){
            fn();
            asm volatile("" ::: "memory");
        }
        auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
        if(sample>=0)cout<<','<<ns;
    }
    cout<<endl;
}
int main(int argc,char** argv){
    assert(argc==2);
    string path=argv[1],name=filesystem::path(path).filename();
    Input in;
    ifstream f(path+".in");f>>in.id>>in.d>>in.t;assert(f);
    in.x.resize(in.d*in.t);
    for(auto &k:in.x){f>>k;assert(f && abs(k)<=16384);}
    auto expected=readfile(path+".z");
    Buf z;
    auto check=[&]{validate(z,in.id,in.d,in.t);};
    in.cpu(z);check();assert(z==expected);
    int loops=20000000/int(in.x.size());
    measure(name+",cpu",loops,[&]{in.cpu(z);check();});
    for(int n:{2,7}){
        int route=0;
        for(string r:{"fresh","staged","joint"}){
            string base=path+"."+to_string(n)+"."+r;
            Replay rep{n,route++,{},readfile(base+".rx")};
            rep.build(in,z);check();assert(z==expected && rep.tx==readfile(base+".tx"));
            measure(name+","+r+to_string(n),max(10,loops/80),[&]{rep.build(in,z);check();});
        }
    }
    for(int K:{1,8,64,256}){
        vector<I> ref(in.d*K),ans(ref.size());
        for(int mode:{0,1}){
            auto run=[&]{
                for(int j=0;j<K;j++){
                    int c=(j*197+in.id)%65536-32768;
                    if(mode)query(z,c,&ans[j*in.d]);
                    else in.direct(c,&ref[j*in.d]);
                }
            };
            measure(name+","+(mode?"query":"raw")+to_string(K),max(8,loops/K),run);
        }
        assert(ref==ans);
    }
}
