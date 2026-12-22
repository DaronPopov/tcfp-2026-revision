// Fixed shape only. Retain M061 validation and exact bytes from A06.
#define main previous_main
#include "../moments/bench.cpp"
#undef main
static void fast(const Input& in,Buf& z){
    assert(in.d==257 && in.t==29);
    in.header(z);
    z.resize(12*258);
    for(int i=0;i<257;i++){
        int s=0; I e=0;
        for(int j=0;j<29;j++){
            int x=in.x[i*29+j];
            s+=x;e+=x*x;
        }
        auto a=__builtin_bswap32(uint32_t(s));
        auto b=__builtin_bswap64(uint64_t(e));
        memcpy(&z[12*i+12],&a,4);
        memcpy(&z[12*i+16],&b,8);
    }
    validate(z,in.id,257,29);
}
int main(){
    static_assert(endian::native==endian::little);
    Input in;
    cin>>in.id>>in.d>>in.t;
    in.x.resize(in.d*in.t);
    for(auto& x:in.x){cin>>x;assert(cin && abs(x)<=16384);}
    Buf ref,z;
    in.cpu(ref);fast(in,z);assert(z==ref);
    measure("sparse,fast",4000,[&]{fast(in,z);});
    assert(z==ref);
}
