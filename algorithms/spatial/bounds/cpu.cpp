// Native hot jobs. Each caller supplies only initial samples and the event contract.
#include <bits/stdc++.h>
using namespace std;
using Tick=chrono::steady_clock;
using A=array<int,64>;
struct Case { A x{},want{},out{},cache{}; };
template<int N> void run(int op,int mode,int d,int k,Case& z){
    auto& x=z.x;
    auto& y=z.out;
    A w;
    if(op<2){
        if(mode==0){ // separate field
            for(int i=0;i<N*N;i++)
                w[i]=x[i]+(op?(i<N?0:w[i-N]):3);
            for(int j=0;j<N;j++){
                int s=0,e=0;
                for(int i=j;i<N*N;i+=N){s+=w[i];e+=w[i]*w[i];}
                y[j]=s;y[N+j]=e;
            }
        }else if(mode==1){ // fused
            for(int j=0;j<N;j++){
                int s=0,e=0,p=0;
                for(int i=j;i<N*N;i+=N){
                    p=x[i]+(op?p:3);
                    s+=p;e+=p*p;
                }
                y[j]=s;y[N+j]=e;
            }
        }else{
            if(mode!=3)for(int j=0;j<N;j++){
                int s=0,e=0;
                for(int i=j;i<N*N;i+=N){s+=x[i];e+=x[i]*x[i];}
                z.cache[j]=s;z.cache[N+j]=e;
            }
            for(int j=0;j<N;j++){
                y[j]=z.cache[j]+3*N;
                y[N+j]=z.cache[N+j]+6*z.cache[j]+9*N;
            }
        }
        return;
    }
    int h=0,idx=0;
    copy_n(x.begin(),N*N,w.begin());
    auto advance=[&](int t){
        for(int i=0;i<d;i++){
            int j=d==1?t%N:i;
            w[h*N+j]=137*(t+1)-91*j;
        }
        if(mode==1) h=h?h-1:N-1;
        else rotate(w.begin(),w.begin()+N*(N-1),w.begin()+N*N);
    };
    for(int t=0;t<8;t++){
        if(mode!=2)advance(t);
        if((t+1)%k)continue;
        if(mode==2){
            copy_n(x.begin(),N*N,w.begin());
            for(int a=0;a<=t;a++)advance(a);
        }
        int off=(h?h-1:N-1)*N;
        for(int j=0;j<N;j++)y[idx++]=w[off+j];
    }
}
template<int N> void batch(int op,int d,int k){
    Case z[3];
    int size=op==2?8*N/k:2*N;
    for(auto& v:z){
        for(int i=0;i<N*N;i++)cin>>v.x[i];
        for(int i=0;i<size;i++)cin>>v.want[i];
        assert(cin);
    }
    int loops=5000;
    for(int mode=0;mode<(op==0?4:op==1?2:3);mode++){
        cout<<N<<','<<op<<','<<d<<','<<k<<','<<mode<<','<<3*loops;
        for(int rep=-3;rep<21;rep++){
            auto start=Tick::now();
            for(int i=0;i<loops;i++)for(auto& v:z){
                run<N>(op,mode,d,k,v);
                asm volatile("" ::: "memory");
            }
            auto ns=chrono::duration_cast<chrono::nanoseconds>(Tick::now()-start).count();
            if(rep>=0)cout<<','<<ns;
            for(auto& v:z)assert(equal(v.want.begin(),v.want.begin()+size,v.out.begin()));
        }
        cout<<'\n';
    }
}
int main(){
    int n,op,d,k;
    while(cin>>n>>op>>d>>k){
        if(n==2)batch<2>(op,d,k);
        else batch<7>(op,d,k);
    }
}
