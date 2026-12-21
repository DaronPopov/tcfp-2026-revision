#include "event.hpp"
string bitname(string s,int i){return s+"["+to_string(i)+"]";}
#include "composed.hpp"
int main(int argc,char**argv){
 Machine m(argv[1]);
 Ref ref(argv[3]); auto add=[&](Graph::Word a,Graph::Word b){return argc==4?ref.add(m,a,b):m.plus(a,b);};
 using W=Graph::Word;
 vector<W> phase(49),bias(49),sum(49);
 for(int i=0;i<49;i++){
  for(auto &x:bias[i])x=m.variable();
  for(auto &x:phase[i])x=m.variable();
  sum[i]=i<7?bias[i]:add(sum[i-7],bias[i]);
 }
 int time=0,tx=0,issue=0,done=0;
 vector<Lit> errors,steps;
 vector<W> x=phase, coupling(49), fields(49);
 for(int k=0;k<42;k++)fields[k][16]=1;
 // The same symbolic literal denotes the same function of the input words.
 // Check all lanes hold between commit edges, including the inter-slot gaps.
 vector<string> bits;
 for(int k=0;k<49;k++)for(int i=0;i<128;i++)
  bits.push_back(bitname(bitname("u_array.tile_state_out",k),i));
 vector<Lit> snapshot;
 int observed=0;
 auto verify=[&](){
  for(int k=0;k<49;k++){
   W lane[]={x[k],fields[k],coupling[k],bias[k]};
   for(int i=0;i<128;i++)
    steps.push_back(m.diff(m.get(bits[k*128+i]),lane[i/32][i%32]));
  }
 };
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
  if(fire)verify();
  int age=done<21?time-end:9999;
  int launch=done%3==0?-12:-11;
  expect("u_array.step_start",age==launch);
  // Registered state after this edge. The next edge accepts a new issue.
  int state=finish?4:age==-1?3:issue==done||fire?0:age<launch?1:2;
  for(int i=0;i<3;i++)expect(bitname("u_array.fsm_state",i),(state>>i)&1);
  for(int i=0;i<49;i++){
   expect(bitname("u_array.pulses",i),age==-2);
   expect(bitname("u_array.completed",i),age==-1);
  }
  if(issue && done<21){
   ++observed;
   if(snapshot.empty()||age==-1){
    snapshot.clear();
    for(auto &name:bits)snapshot.push_back(m.get(name));
   }else for(size_t i=0;i<bits.size();i++)assert(m.get(bits[i])==snapshot[i]);
  }
  if(age==-1){
   for(int k=0;k<49;k++)coupling[k]=x[(k+42)%49];
   if(done%3==0)for(int k=42;k<49;k++)x[k]=W{};
   if(done%3==1)x=coupling;
   if(done%3==2)for(int k=0;k<49;k++)x[k]=add(x[k],bias[k]);
   verify();
  }
  if(finish){verify();done++;}
  expect("busy",issue!=done&&!fire);
  Lit st=m.get("tx_start");assert(st<2);
  if(st){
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
     case 2:target=coupling[k];break;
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
 assert(observed==508);
 assert(steps.size()==63*49*128 && errors.size()==792*8);
 m.miter(errors,"result.cnf");
 m.miter(steps,"steps.cnf");
 for(int col=0;col<7;col++){
  vector<Lit> part;for(size_t i=0;i<steps.size();i++)if((i/128)%7==size_t(col))part.push_back(steps[i]);
  m.miter(part,"col"+to_string(col)+".cnf");
 }
}
