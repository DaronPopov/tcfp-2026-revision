#include "../verification/event.hpp"
string bit(string s,int i){return s+"["+to_string(i)+"]";}
int main(int argc,char **argv){
 Machine m(argv[1]);
 assert(argc==4 && (string(argv[3])=="broadcast"||string(argv[3])=="row"));
 bool send=string(argv[3])=="broadcast";
 using W=Graph::Word;
 vector<W> b(49),x(49),s(49);
 for(int i=0;i<49;i++){
  if(!send||i<7)for(auto &v:b[i])v=m.variable();
  if(!send)for(auto &v:x[i])v=m.variable();
  s[i]=send?b[i%7]:(i%7?m.plus(s[i-1],b[i]):b[i]);
 }
 int t=0,n=0,issued=0,done=0;
 vector<Lit> differences;
 auto tick=[&](){
  ++t;m.rise();
  int count=send?7:21;
  auto start=[&](int j){
    return send?3599+24*j:3631+73*(j/3)+(j%3==0?0:j%3==1?25:49);
  };
  bool issue=issued<count && t==start(issued);
  bool retire=done<count && t==start(done)+20+(!send&&done%3==0);
  assert(m.get("issue")==issue && m.get("done")==retire);
  if(issue)issued++;
  if(retire)done++;
  if(!m.get("tx_start"))return;
  assert(m.get("tx_start")==1&&n<792);
  int headers[]={6,6,6,0,1,0,4,6};
  W target{};
  if(n<8){
   for(int i=0;i<8;i++)target[i]=(headers[n]>>i)&1;
  }else{
   int k=(n-8)/16;
   switch(((n-8)/4)%4){
    case 0:target=s[k];break;
    case 1:if(send){if(k<42)target=b[k%7];}else target[16]=k%7!=6;break;
    case 2:
     if(send){if(k>=7)target=b[k%7];}
     else if(k%7!=1)target=s[k%7==0?k+5:k-2];
     break;
    case 3:target=b[k];break;
   }
  }
  for(int j=0;j<8;j++)differences.push_back(m.diff(m.get(bit("tx_data",j)),target[j+(n<8?0:8*(3-n%4))]));
  ++n;
 };
 ifstream f(argv[2]);int id,reset,salt,delay;
 f>>id>>reset>>salt>>delay;
 assert(f && id==0 && reset==2 && !salt && !delay);
 m.set("rst",1);tick();tick();m.set("rst",0);tick();
 for(int p=0;p<5;p++){
  int len;f>>len;
  for(int j=0;j<len;j++){
   int byte;f>>byte;assert(f);
   for(int i=0;i<8;i++){
    Lit v=(byte>>i)&1;
    if(p==1&&j>=2){
     int k=(j-2)/17,l=(j-2)%17;
     if(l>=1&&l<=4)v=x.at(k)[(4-l)*8+i];
     if(l>=13)v=b.at(k)[(16-l)*8+i];
    }
    m.set(bit("rx_data",i),v);
   }
   m.set("rx_valid",1);tick();m.set("rx_valid",0);tick();tick();tick();
  }
  for(int j=0;j<12+(p==3?8000:p==4?4000:0);j++)tick();
 }
 assert(t==(send?15827:15859));
 assert(issued==done&&done==(send?7:21)&&n==792);
 cout<<t<<" edges "<<done<<" commands "<<n<<" replies\n";
 m.miter(differences,"result.cnf");
}
