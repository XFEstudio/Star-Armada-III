"""Compare the editor's locked output with the exact files from the CN source manifest."""
from editor_pack import *
import os
folder=Path('国服发布源文件')
f=next((Path(os.environ["TEMP"])/'StarCraftIITemp'/'Publish').glob('*/*.SC2Map'))
expect=hashlib.sha256(f.read_bytes()).hexdigest()
assert not f.with_suffix('.SC2Map.temp').exists()
assert expect not in {'6f051e97bf05f4cf85e63351e1c67fda77bc6a208a1dbd55e490afb0d7a24054','08a576b191a6254f4729588d2f547f18c166f33da50d18b6c0ea721aa3c5ee59'}
src=json.loads((folder/'校验记录.json').read_text("utf8"))['verified_source']
ar=mpyq.MPQArchive(str(f),listfile=False)
tbl={(k.hash_a,k.hash_b):k.block_table_index for k in ar.hash_table if k.block_table_index<0xfffffffe}
extra=set(tbl.values())
same=[];changed={};missing=[]
for k,value in src['entry_sha256'].items():
 fn=k.encode()
 ix=tbl.get((ar._hash(fn,'HASH_A'),ar._hash(fn,'HASH_B')))
 if ix is None:missing.append(k);continue
 extra.discard(ix)
 b=ar.block_table[ix]
 ar.file.seek(b.offset)
 data=unpacked(ar.file.read(b.archived_size),b.size,b.flags)
 assert len(data)==b.size
 new=hashlib.sha256(data).hexdigest()
 if new!=value:changed[k]=new
 else:same.append(k)
ar.file.close()
print('same',len(same),'changed',list(changed)[:20],'omitted',missing[:20],'unknown count',len(extra))
assert 'SA3Pure.galaxy' in same and 'MapScript.galaxy' in same and 'BankList.xml' in same
assert set(changed)=={'(listfile)','(attributes)'} and not extra
assert set(missing)=={'ComponentList.SC2Components','Triggers','Triggers.version'}
assert {s[:4] for s in same if s.endswith('\\GameStrings.txt')}=={'zhCN'}
print('verified locked sha',expect)
assert not any(n.lower().endswith(('.m3','.dds','.galaxy','.ogg','.wav')) for n in list(changed)+missing)
out=dict(source_sha256=src['sha256'],locked_sha256=expect,locked_bytes=f.stat().st_size,unchanged=len(same),changed=changed,omitted=missing,unknown_indexes=sorted(extra))
(folder/'锁定包校验.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n','utf8')
