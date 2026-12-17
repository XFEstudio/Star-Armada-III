"""Read a local Battle.net CN header if it matches the exact locked map hash."""
from probe import cache,hashlib,Path
import json, os, sys, time, struct
expected=bytes.fromhex(json.loads(Path('国服发布源文件/锁定包校验.json').read_text('utf8'))['locked_sha256'])
target='星系舰队III纯净版'
def var():
 global i
 b=x[i];n=b>>1&63;k=6;i+=1
 while b&128:
  b=x[i];n+=(b&127)<<k;k+=7;i+=1
  if k>78:raise ValueError()
 return n
def parse():
 global i
 t=x[i];i+=1
 if t==0:return [parse() for _ in range(var())]
 if t==1:n=(var()+7)//8
 elif t==2:n=var()
 elif t==3:return (var(),parse())
 elif t==4:
  i+=1;return parse() if x[i-1] else None
 elif t==5:return {var():parse() for _ in range(var())}
 elif t==6:n=1
 elif t==7:n=4
 elif t==8:n=8
 elif t==9:return var()
 else:raise ValueError()
 i+=n;return x[i-n:i]
def files():
 for d in os.scandir(cache):
  if not d.is_dir() or len(d.name)!=2:continue
  for sub in os.scandir(d.path):
   if not sub.is_dir():continue
   if '--all' not in sys.argv and sub.stat().st_mtime<time.time()-2400:continue
   for f in os.scandir(sub.path):
    if f.name.endswith(('.s2mh','.s2mi')):yield Path(f.path)
def show():
 global x,i
 found=False
 for p in files():
  x=p.read_bytes();i=0
  if expected not in x and target.encode() not in x:continue
  if p.suffix=='.s2mi':
   z=parse()[0];v=z[0][1]
   if z[7]!=target.encode() or not z[1].startswith(b's2mh\0\0CN'):continue
   val=dict(name=target,cn_map_id=z[0][0],version=f'{v>>16}.{v&65535}',locked=z[4]==b'\x01',
            private=z[5]==b'\x01',header_sha256=z[1][8:].hex(),index_sha256=hashlib.sha256(x).hexdigest())
   print(json.dumps(val,ensure_ascii=False))
   if val['version']=='1.0' and val['locked'] and not val['private'] and val['index_sha256']==p.stem.lower():
    Path('国服发布源文件/国服索引.json').write_text(json.dumps(val,ensure_ascii=False,indent=2)+'\n','utf8')
   continue
  if b's2ma\0\0CN' not in x or hashlib.sha256(x).hexdigest()!=p.stem.lower():continue
  t=parse()[0];v=t[0][1]
  if t[2][8:]!=expected and t[1]!=target.encode():continue
  found=True
  val=dict(name=t[1].decode('utf8','replace'),cn_map_id=t[0][0],version=f'{v>>16}.{v&65535}',dependencies=t[14],locked_sha256=t[2][8:].hex(),header_sha256=p.stem)
  print(json.dumps(val,ensure_ascii=False))
  if t[2][8:]==expected and t[1] in (target.encode(),(target+'.SC2Map').encode()):
   Path('国服发布源文件/国服文档信息.json').write_text(json.dumps(val,ensure_ascii=False,indent=2)+'\n','utf8')
 if not found:print('No matching CN cache header yet')
if __name__=='__main__':show()
