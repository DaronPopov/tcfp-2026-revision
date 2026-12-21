// Evaluate independently EQY-checked default adder cones as proof cutpoints.
struct Ref {
 vector<Pair> table;
 vector<unsigned> outputs;
 Ref(string path){
  ifstream f(path);
  string kind;int m,i,l,o,a;
  f>>kind>>m>>i>>l>>o>>a;
  assert(kind=="aag"&&i==64&&o==32&&l==0&&a+64==m);
  table.resize(m+1);outputs.resize(o);
  for(int j=1;j<=i;j++){int id;f>>id;assert(id==2*j);}
  for(auto &out:outputs)f>>out;
  for(int j=65;j<=m;j++){
   int id;auto &[x,y]=table[j];f>>id>>x>>y;assert(id==2*j&&x<2u*j&&y<2u*j);
  }
  string k,name;int count=0;
  while(f>>k&&k!="c"){
   f>>name;int j=stoi(k.substr(1));
   assert(name==bitname(k[0]=='o'?"y":j>=32?"b":"a",j%32));count++;
  }
  assert(count==96);
 }
 Graph::Word add(Graph& m,Graph::Word a,Graph::Word b){
  vector<Lit> v(table.size());Graph::Word s;
  for(int j=0;j<32;j++){v[j+1]=a[j];v[j+33]=b[j];}
  auto val=[&](Lit x){return v[x/2]^(x&1);};
  for(unsigned j=65;j<table.size();j++){auto [x,y]=table[j];v[j]=m.land(val(x),val(y));}
  for(int j=0;j<32;j++)s[j]=val(outputs[j]);
  return s;
 }
};
