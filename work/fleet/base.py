from editor_pack import *
import sys,subprocess,json
from collections import Counter
from mode_pack import once
from trace import simplify,human
folder=Path('work/fleet')
parent=Path('投票修复版')/dst
sha='c164948654882488104579f40b6749c3c6b94d3483f804765ff2896028b13463'
code=b'SA3Pure.galaxy'
def src():
 assert hashlib.sha256(parent.read_bytes()).hexdigest()==sha
 return mpyq.MPQArchive(str(parent))
def check(out,sc):
 out.mkdir(exist_ok=True,parents=True)
 f=out/'modes.galaxy'
 f.write_bytes(once(sc,b'void SA3_Initialize()',b'void InitMap()'))
 (out/'SA3Pure.galaxy').write_bytes(sc)
 r=subprocess.check_output(['node','work/check.js',str(f)],encoding='utf8')
 print(r.splitlines()[0])
 if 'parse 0 bind 0' not in r: raise ValueError(r[:150])
 def diag(file):return Counter(m for i,m in json.loads(Path(str(file)+'.checks.json').read_text('utf8')))
 extra=diag(f)-diag('work/ballot/build01/modes.galaxy')
 print("extra",extra)
 if out.name.startswith("Bug") and all("c_gameCatalog" in x for x in extra):return
 if extra:raise ValueError(extra)
def probe(sc,body,n,fn='SA3_BallotTest'):
 a=sc.index(b'void SA3_Initialize(){')
 return sc[:a]+body+b'\n'+once(sc[a:],b'll11l1III(); IllIlll1();',('ll11l1III(); IllIlll1(); TriggerAddEventTimeElapsed(TriggerCreate("%s"),%s.0,c_timeGame);'%(fn,n)).encode())
def testpack(out,ar,changes):
 from modes.test_copy import digest
 out.mkdir(parents=True,exist_ok=True)
 path=out/dst
 assert not path.exists()
 bt=list(ar.block_table)
 def idx(f):return ar.get_hash_table_entry(f).block_table_index
 at=bytearray(unpacked(*getblock(ar,b'(attributes)')))
 assert at[:8]==u(100)+u(5)
 for name,data in changes.items():
  i=idx(name);c,m=digest(data);at[8+4*i:12+4*i]=c
  x=8+4*len(bt)+16*i;at[x:x+16]=m
 patches={idx(k):packed(v) for k,v in {**changes,b'(attributes)':bytes(at)}.items()}
 with path.open('xb') as fd:
  ar.file.seek(0);fd.write(ar.file.read(32))
  for k,old in enumerate(bt):
   if k in patches:blob,size,flags=patches[k]
   else:
    ar.file.seek(old.offset);blob,size,flags=ar.file.read(old.archived_size),old.size,old.flags
   bt[k]=(fd.tell(),len(blob),size,flags);fd.write(blob)
  hpos=fd.tell();ar.file.seek(ar.header['hash_table_offset']);fd.write(ar.file.read(ar.header['hash_table_entries']*16))
  bpos=fd.tell();fd.write(enc(b''.join(struct.pack('<4I',*t) for t in bt),'block'))
  end=fd.tell();fd.seek(8);fd.write(u(end));fd.seek(16);fd.write(u(hpos)+u(bpos))
 t=mpyq.MPQArchive(str(path))
 assert all(t.read_file(k)==v for k,v in changes.items())
 t.file.close();print('test verified',path)
def laboratory(label,sc,ar,extra={}):
 name=('SA3Fleet'+label).encode()
 assert not (Path.home()/'Documents/StarCraft II/Banks'/(name.decode()+'.SC2Bank')).exists()
 sc=sc.replace(b'SA3FairLocal',name)
 out=folder/label
 check(out,sc)
 testpack(out,ar,{code:sc,b'BankList.xml':ar.read_file(b'BankList.xml').replace(b'SA3FairLocal',name),**extra})
 ar.file.close()
