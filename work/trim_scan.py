from asset_check import *
from pathlib import PureWindowsPath
import hashlib, json
def stem(f):return short(f).split(b'.')[0]
def available(f):return f.lower().startswith((b'units\\',b'models\\')) and len(stem(f))>=8 and b'@' not in f
meta2=re.sub(rb'\\x([0-9a-fA-F]{2})',lambda m:bytes([int(m[1],16)]),metad).lower()
metad=metad+b'\0'+meta2
db=metad.replace(b'\0',b'')
refs={}
def outside(f, token):
 if token in db: return True
 return any(token in blob for k,blob in mdl.items() if f!=k)
protected={i.lower() for i in a.read_file('(listfile)').splitlines()}
modlist=sorted([m for m in models if available(m) and m.lower() not in protected and not outside(m,stem(m))])
print('models',len(modlist))
refs={m:[] for m in modlist}
textures=sorted(f for f in assets if f.lower().endswith(b'.dds') and size(f)>=75000 and f.lower() not in protected)
for f in textures:
 s=stem(f)
 if len(s)<7 or s in db:continue
 match=[m for m,x in mdl.items() if s in x]
 if len(match)==1 and match[0] in refs:
  refs[match[0]].append(f)
data={m.decode():[size(m)+sum(map(size,tex)),{f.decode():size(f) for f in tex}] for m,tex in refs.items()}
data=dict(sorted(data.items(),key=lambda row:-row[1][0]))
Path('work/editor/unused-assets.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
print(sum(x[0]for x in data.values()))
for m,(c,d) in list(data.items())[:34]:print(m,round(c/1000000,2),len(d))
