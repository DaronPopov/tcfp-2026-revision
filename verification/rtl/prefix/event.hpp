#include "graph.hpp"
// AIGER subset: inputs, rising edge flops, outputs and ordered 2-input AND.
// No properties, constraints, fairness, clocks as data or abstract memories.
struct Machine:Graph{
 unsigned M,I,L,O,A;
 vector<Pair> logic;
 vector<vector<unsigned>> fan;
 vector<Lit> state,din,outputs;
 vector<unsigned> depth;
 vector<bool> dirty;
 vector<vector<unsigned>> pending;
 map<string,unsigned> pins,ports;
 Lit read(Lit x){return state[x/2]^(x&1);}
 void change(unsigned idx,Lit v){
  if(state[idx]==v)return;
  state[idx]=v;
  for(auto k:fan[idx])if(!dirty[k]){
   dirty[k]=true;pending[depth[k]].push_back(k);
  }
 }
 void settle(){
  for(auto &batch:pending){
   for(auto k:batch){
    auto [a,b]=logic[k];change(k,land(read(a),read(b)));dirty[k]=false;
   }
   batch.clear();
  }
 }
 vector<Lit> next;
 void rise(){
  settle();
  for(unsigned j=0;j<L;j++)next[j]=read(din[j]);
  for(unsigned j=0;j<L;j++)change(1+I+j,next[j]);
  settle();
 }
 void set(string name,Lit v){change(pins.at(name),v);}
 Lit get(string name){return read(ports.at(name));}
 Machine(string path){
  ifstream f(path); string s;
  getline(f,s);istringstream h(s);h>>s>>M>>I>>L>>O>>A;
  assert(s=="aag"&&M==I+L+A&&h&&!(h>>s));
  cout<<M<<" nodes "<<I<<" inputs "<<L<<" flops "<<O<<" outputs"<<endl;
  fan.resize(M+1);logic.resize(M+1);state.resize(M+1);depth.resize(M+1);dirty.resize(M+1);
  din.resize(L);next.resize(L);outputs.resize(O);
  for(unsigned k=1;k<=I;k++){unsigned id; f>>id; assert(id==2*k);}
  getline(f,s);
  for(unsigned j=0;j<L;j++){
   getline(f,s);istringstream row(s); Lit id,init=0;
   row>>id>>din[j];assert(row&&id==2*(I+j+1)&&din[j]<=2*M+1);
   if(row>>init)assert(init<=1||init==id);
   state[id/2]=init==id?X:init;
  }
  for(auto &id:outputs){f>>id;assert(id<=2*M+1);}
  for(unsigned k=I+L+1;k<=M;k++){
   auto &[a,b]=logic[k];unsigned id;f>>id>>a>>b;
   assert(f&&id==2*k&&a/2<k&&b/2<k);
   fan[a/2].push_back(k);fan[b/2].push_back(k);
   depth[k]=1+max(depth[a/2],depth[b/2]);
  }
  pending.resize(*max_element(depth.begin(),depth.end())+1);
  getline(f,s);
  while(getline(f,s)&&s!="c"){
   if(s[0]!='i'&&s[0]!='o')continue;
   istringstream row(s.substr(1));unsigned k;string name;row>>k>>name;
   if(s[0]=='i')pins[name]=1+k;else ports[name]=outputs.at(k);
  }
  assert(pins.size()==12&&ports.size()==O&&fan[pins.at("clk")].empty());
  for(unsigned k=1;k<=I;k++)state[k]=X;
  for(auto [name,k]:pins)state[k]=0;
  for(auto v:din)assert(v/2!=pins.at("clk"));
  for(unsigned k=I+L+1;k<=M;k++){
   auto [a,b]=logic[k];state[k]=land(read(a),read(b));
  }
 }
};
