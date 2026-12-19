#!/usr/bin/env python3
import json, shlex, subprocess, sys
from pathlib import Path
HOME=Path.home().resolve()
ALLOW={'pwd','ls','git','python3','pip','pytest','uname','df','free','whoami','date','which','mkdir','touch','cp','mv'}
TOOLS=[
{'name':'system_info','description':'Basic Linux container information.','inputSchema':{'type':'object','properties':{},'additionalProperties':False}},
{'name':'list_files','description':'List files below Linux home.','inputSchema':{'type':'object','properties':{'path':{'type':'string','default':'.'}},'additionalProperties':False}},
{'name':'read_file','description':'Read UTF-8 text below Linux home, maximum 500 KB.','inputSchema':{'type':'object','properties':{'path':{'type':'string'}},'required':['path'],'additionalProperties':False}},
{'name':'write_file','description':'Write UTF-8 text below Linux home, maximum 500 KB.','inputSchema':{'type':'object','properties':{'path':{'type':'string'},'content':{'type':'string'}},'required':['path','content'],'additionalProperties':False}},
{'name':'run_command','description':'Run one allowlisted command without a shell.','inputSchema':{'type':'object','properties':{'command':{'type':'string'},'cwd':{'type':'string','default':'.'}},'required':['command'],'additionalProperties':False}}]
def safe(s):
 p=Path(s).expanduser(); p=p if p.is_absolute() else HOME/p; p=p.resolve()
 if p!=HOME and HOME not in p.parents: raise ValueError('Path outside Linux home.')
 return p
def res(s,err=False): return {'content':[{'type':'text','text':str(s)}],'isError':err}
def call(n,a):
 if n=='system_info': return res('Home: '+str(HOME)+'\n'+subprocess.run(['uname','-a'],capture_output=True,text=True).stdout)
 if n=='list_files':
  p=safe(a.get('path','.'));
  if not p.is_dir(): raise ValueError('Not a directory.')
  return res('\n'.join(('[DIR] ' if x.is_dir() else '[FILE] ')+x.name for x in sorted(p.iterdir())[:300]))
 if n=='read_file':
  p=safe(a['path'])
  if not p.is_file() or p.stat().st_size>500000: raise ValueError('Missing file or over 500 KB.')
  return res(p.read_text(encoding='utf-8'))
 if n=='write_file':
  p=safe(a['path']); d=a['content']
  if len(d.encode())>500000 or not p.parent.is_dir(): raise ValueError('Content too large or parent missing.')
  p.write_text(d,encoding='utf-8'); return res('Saved '+str(p))
 if n=='run_command':
  raw=a['command']; v=shlex.split(raw)
  if not v or v[0] not in ALLOW: raise ValueError('Executable is not allowlisted.')
  if any(x in raw for x in [';','&&','||','|','`','$','>','<']) or chr(10) in raw or chr(13) in raw: raise ValueError('Shell operators disabled.')
  if v[0]=='python3' and len(v)>1 and v[1] not in ['--version','-V']:
   script=safe(v[1])
   if not script.is_file(): raise ValueError('Python scripts must be existing files under Linux home.')
   v[1]=str(script)
  cwd=safe(a.get('cwd','.'));
  if not cwd.is_dir(): raise ValueError('Working directory missing.')
  p=subprocess.run(v,cwd=cwd,capture_output=True,text=True,timeout=60); return res('Exit code: '+str(p.returncode)+'\n'+(p.stdout+p.stderr).strip())
 raise ValueError('Unknown tool.')
def send(x): sys.stdout.write(json.dumps(x,separators=(',',':'))+'\n'); sys.stdout.flush()
for line in sys.stdin:
 try:
  q=json.loads(line); m=q.get('method'); i=q.get('id')
  if m=='notifications/initialized': continue
  if m=='initialize': send({'jsonrpc':'2.0','id':i,'result':{'protocolVersion':'2024-11-05','capabilities':{'tools':{}},'serverInfo':{'name':'kd-control','version':'1.0.0'}}})
  elif m=='ping': send({'jsonrpc':'2.0','id':i,'result':{}})
  elif m=='tools/list': send({'jsonrpc':'2.0','id':i,'result':{'tools':TOOLS}})
  elif m=='tools/call':
   a=q.get('params',{});
   try: v=call(a.get('name',''),a.get('arguments',{}))
   except Exception as e: v=res(str(e),True)
   send({'jsonrpc':'2.0','id':i,'result':v})
  elif i is not None: send({'jsonrpc':'2.0','id':i,'error':{'code':-32601,'message':'Method not found'}})
 except Exception as e: send({'jsonrpc':'2.0','id':None,'error':{'code':-32700,'message':str(e)}}),'\n','\r','>','<']): raise ValueError('Shell operators disabled.')\n  if v[0]=='python3' and len(v)>1 and v[1] not in ['--version','-V']:\n   script=safe(v[1])\n   if not script.is_file(): raise ValueError('Python scripts must be existing files under Linux home.')\n   v[1]=str(script)
  cwd=safe(a.get('cwd','.'));
  if not cwd.is_dir(): raise ValueError('Working directory missing.')
  p=subprocess.run(v,cwd=cwd,capture_output=True,text=True,timeout=60); return res('Exit code: '+str(p.returncode)+'\n'+(p.stdout+p.stderr).strip())
 raise ValueError('Unknown tool.')
def send(x): sys.stdout.write(json.dumps(x,separators=(',',':'))+'\n'); sys.stdout.flush()
for line in sys.stdin:
 try:
  q=json.loads(line); m=q.get('method'); i=q.get('id')
  if m=='notifications/initialized': continue
  if m=='initialize': send({'jsonrpc':'2.0','id':i,'result':{'protocolVersion':'2024-11-05','capabilities':{'tools':{}},'serverInfo':{'name':'kd-control','version':'1.0.0'}}})
  elif m=='ping': send({'jsonrpc':'2.0','id':i,'result':{}})
  elif m=='tools/list': send({'jsonrpc':'2.0','id':i,'result':{'tools':TOOLS}})
  elif m=='tools/call':
   a=q.get('params',{});
   try: v=call(a.get('name',''),a.get('arguments',{}))
   except Exception as e: v=res(str(e),True)
   send({'jsonrpc':'2.0','id':i,'result':v})
  elif i is not None: send({'jsonrpc':'2.0','id':i,'error':{'code':-32601,'message':'Method not found'}})
 except Exception as e: send({'jsonrpc':'2.0','id':None,'error':{'code':-32700,'message':str(e)}})