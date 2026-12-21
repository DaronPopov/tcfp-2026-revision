#include <bits/stdc++.h>
using namespace std;
using Lit=uint32_t;
using Pair=pair<Lit,Lit>;
constexpr Lit X=0xfffffffeu; // either polarity denotes unknown, never a Boolean variable
struct Graph {
 vector<Pair> gates{{0,0}};
 unordered_map<uint64_t,Lit> memo;
 Lit variable(){gates.emplace_back(0,0); return (gates.size()-1)*2;}
 Lit land(Lit a,Lit b){
  if(b<a)swap(a,b);
  if(b>=X)return a==0?0:X;
  if(a==0||a==(b^1))return 0;
  if(a==1||a==b)return b;
  auto &v=memo[(uint64_t(a)<<32)|b];
  if(!v){v=gates.size()*2; gates.emplace_back(a,b);}
  return v;
 }
 Lit lor(Lit a,Lit b){return land(a^1,b^1)^1;}
 Lit diff(Lit a,Lit b){return lor(land(a,b^1),land(a^1,b));}
 using Word=array<Lit,32>;
 Word plus(Word a,Word b){
  Word s; Lit c=0;
  for(int i=0;i<32;i++){
   auto ab=diff(a[i],b[i]); s[i]=diff(ab,c);
   c=lor(land(a[i],b[i]),land(c,ab));
  }
  auto overflow=land(diff(a[31],b[31])^1,diff(s[31],a[31]));
  for(int i=0;i<32;i++)s[i]=lor(land(overflow,a[31]^(i!=31)),land(overflow^1,s[i]));
  return s;
 }
 // Emit only the transitive fan-in of nonzero discrepancies.
 void miter(vector<Lit> errors,string file){
  map<Lit,int> ids;
  vector<vector<int>> clauses;
  function<int(Lit)> encode=[&](Lit x)->int{
   assert(x>1);
   int &id=ids[x>>1];
   if(!id){
    id=ids.size();auto [a,b]=gates[x>>1];
    if(a){int p=encode(a),q=encode(b);clauses.push_back({-id,p});clauses.push_back({-id,q});clauses.push_back({id,-p,-q});}
   }
   return x&1?-id:id;
  };
  vector<int> any;
  for(auto x:errors){if(x>=X)throw runtime_error("unresolved unknown");if(x==1)throw runtime_error("concrete mismatch");if(x)any.push_back(encode(x));}
  clauses.push_back(any);
  ofstream mapping(file+".map"); for(auto [key,id]:ids)mapping<<key<<" "<<id<<"\n";
  ofstream f(file);f<<"p cnf "<<ids.size()<<" "<<clauses.size()<<"\n";
  for(auto &row:clauses){for(int i:row)f<<i<<" ";f<<"0\n";}
  cout<<file<<" vars "<<ids.size()<<" differences "<<any.size()<<endl;
 }
};
