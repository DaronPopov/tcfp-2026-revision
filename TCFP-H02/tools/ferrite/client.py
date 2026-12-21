import subprocess,json,sys,time,pathlib,os,signal
signal.alarm(1500)
p=subprocess.Popen([os.path.expanduser('~/.cargo/bin/ferrite'),'--mcp'],stdin=-1,stdout=-1,text=True)
def rpc(m,args,i=1):
 x=dict(jsonrpc='2.0',method=m,params=args)
 if i:x['id']=i
 print(json.dumps(x),file=p.stdin,flush=True)
 if not i:return
 while True:
  v=json.loads(p.stdout.readline())
  if v.get('id')==i:break
 with open('tools/ferrite/history.jsonl','a') as f:print(json.dumps([time.time(),x,v]),file=f)
 return v.get('result',v)
v=rpc('initialize',dict(protocolVersion='2024-11-05',capabilities={},clientInfo=dict(name='H02',version='1')))
rpc('notifications/initialized',{},0)
def call(name,**kw):return rpc('tools/call',dict(name=name,arguments=kw),2)
if __name__=='__main__':
 if len(sys.argv)==1:
  print(v.get('serverInfo'));t=rpc('tools/list',{},3)
  s={a['name']:a['inputSchema'] for a in t['tools']};json.dump(s,open('tools/ferrite/schema.json','w'),indent=1)
  print([k for k in s if k.startswith(('bg_','exec','fpga','vivado','health','session','git_status','board','verilog','pwd'))]);print(s.get('exec'))
 else:print(json.dumps(call(sys.argv[1],**json.loads(sys.argv[2]))))
