from pathlib import Path
import struct,collections,zlib
d=Path('D:/StarCraft II/SC2Data/data')
entries=[]
for idx in d.glob('*.idx'):
 t=idx.read_bytes()
 for pos in range(40,40+int.from_bytes(t[32:36],'little'),18):
  ofs=int.from_bytes(t[pos+9:pos+14],'big')
  size=int.from_bytes(t[pos+14:pos+18],'little')
  entries.append((ofs>>30,ofs%2**30,size))

import itertools,re
def part(x):
 if x[:1]==b'N':return x[1:]
 if x[:1]==b'Z':return zlib.decompress(x[1:])
 return b''
for j,group in itertools.groupby(sorted(entries),lambda t:t[0]):
 with (d/('data.%03d'%j)).open('rb') as f:
  for _,ofs,size in group:
   if size<4000 or size>2400000:continue
   f.seek(ofs+30)
   head=f.read(12)
   if head[:4]!=b'BLTE':continue
   hsize=int.from_bytes(head[4:8],'big')
   if hsize>20000 or hsize<12:continue
   meta=f.read(hsize-12)
   n=int.from_bytes(head[9:12],'big')
   if not n or len(meta)!=n*24:continue
   lens=[struct.unpack_from('>II',meta,i*24)for i in range(n)]
   if sum(x[1] for x in lens)<32000:continue
   if lens[0][0]>40000:continue
   t=part(f.read(lens[0][0]))
   if not t or not any(x in t for x in (b'native ',b'libNtve_',b'libLbty_',b'NativeLib',b'LibertyLib',b'const int c_',b'libCamp_')):continue
   if b'\0' in t[:200]:continue
   t+=b''.join(part(f.read(m))for m,l in lens[1:])
   label=None
   if b'native ' in t and b'PlayerHandle (' in t or b'native ' in t and b'PlayerHandle(' in t:label='natives'
   elif t.count(b'libNtve_')>500:label='nativeLib'
   elif t.count(b'libLbty_')>50:label='libertyLib'
   elif b'c_allianceIdChat' in t:label='constants'
   if label and (label,len(t)) in {('natives',266965),('nativeLib',49357),('nativeLib',260208),('libertyLib',51307)}:
    print(label,j,len(t),t[:92],flush=True)
    Path('work/'+label+str(len(t))+'.inc').write_bytes(t)
