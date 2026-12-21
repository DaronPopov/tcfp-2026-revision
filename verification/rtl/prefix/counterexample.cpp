#include "event.hpp"
string bitname(string s,int i){return s+"["+to_string(i)+"]";}
int main(int argc,char**argv){
 Machine m(argv[1]);
 using W=Graph::Word;
 vector<W> phase(49),bias(49),sum(49);
 for(int i=0;i<49;i++){
  for(auto &x:bias[i])x=m.variable();
  for(auto &x:phase[i])x=m.variable();
  sum[i]=i<7?bias[i]:m.plus(sum[i-7],bias[i]);
 }
 int time=0,tx=0,issue=0,done=0;
 vector<Lit> errors;
 auto expect=[&](string s,int x){if(m.get(s)!=unsigned(x))throw runtime_error(s+" at "+to_string(time));};
 auto tick=[&](){
  m.rise();++time;
  if(time%1000==0)cout<<"edge "<<time<<" symbolic nodes "<<m.gates.size()<<endl;
  int start=3631+(issue/3)*73+(issue%3==0?0:issue%3==1?25:49);
  int end=3631+(done/3)*73+(done%3==0?21:done%3==1?45:69);
  bool fire=issue<21&&time==start;
  bool finish=done<21&&time==end;
  expect("issue",fire);expect("done",finish);
  if(fire){
   int op=issue%3==0?2:issue%3==1?3:0;
   for(int i=0;i<3;i++)expect(bitname("op",i),(op>>i)&1);
   issue++;
  }
  if(finish)done++;
  expect("busy",issue!=done&&!fire);
  Lit st=m.get("tx_start");assert(st<2);
  if(st){
   if(tx>=8) {cout<<"byte "<<tx; for(int k=0;k<8;k++) cout<<" "<<m.get(bitname("tx_data",k)); cout<<"\n";}
   assert(tx<792);
   W target{};
   int offset=0;
   if(tx<8){
    int header[]={6,6,6,0,1,0,4,6};
    for(int i=0;i<8;i++)target[i]=(header[tx]>>i)&1;
   }else{
    int k=(tx-8)/16;
    switch(((tx-8)%16)/4){
     case 0:target=sum[k];break;
     case 1:target[16]=k<42;break;
     case 2:if(k>=7)target=sum[k-7];break;
     case 3:target=bias[k];break;
    }
    offset=8*(3-tx%4);
   }
   for(int i=0;i<8;i++)errors.push_back(m.diff(m.get(bitname("tx_data",i)),target[offset+i]));
   if(tx==791)assert(time==13463);
   tx++;
  }
 };
 ifstream f(argv[2]); int id,reset,salt,delay;
 f>>id>>reset>>salt>>delay;assert(f&&id==0&&reset==2&&!salt&&!delay);
 m.set("rst",1);tick();tick();m.set("rst",0);tick();
 for(int p=0;p<5;p++){
  int len;f>>len;
  for(int j=0;j<len;j++){
   int byte;f>>byte;assert(f&&byte>=0&&byte<=255);
   for(int i=0;i<8;i++){
    Lit x=(byte>>i)&1;
    if(p==1&&j>=2){
     int k=(j-2)/17,l=(j-2)%17;
     if(l>=1&&l<=4)x=phase.at(k)[(4-l)*8+i];
     if(l>=13)x=bias.at(k)[(16-l)*8+i];
    }
    m.set(bitname("rx_data",i),x);
   }
   m.set("rx_valid",1);tick();m.set("rx_valid",0);tick();tick();tick();
  }
  for(int j=0;j<12+(p==3?8000:p==4?4000:0);j++)tick();
 }
 assert(time==15859&&issue==21&&done==21&&tx==792);
 cout<<time<<" edges "<<tx<<" bytes "<<done<<" done"<<endl;
 ofstream log("symbols"); for(int k=0;k<49;k++){ for(auto x:bias[k])log<<x<<" ";for(auto x:phase[k])log<<x<<" ";log<<"\n";}
 for(auto x:errors)log<<x<<" ";
 m.miter(errors,"result.cnf");
}
