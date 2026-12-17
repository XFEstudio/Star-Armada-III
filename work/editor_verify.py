from editor_pack import *
import runpy
def hexsha(t):return hashlib.sha256(t).hexdigest()
def calculate(f):
 ar=mpyq.MPQArchive(str(f))
 header=ar.read_file('DocumentHeader')
 assert header and header[:4]==b'H2CS' and title.encode() in header
 count=struct.unpack_from('<I',header,44)[0]
 dep=[x.decode()for x in header[48:].split(b'\0')[:count]]
 doc=ET.fromstring(read('DocumentInfo',ar))
 assert not any('DreamProtocol' in x or '178017' in x for x in dep)
 assert set(dep)=={x.text for x in doc.findall('Dependencies/Value')}
 manifest=ET.fromstring(read('ComponentList.SC2Components',ar))
 assert {'trig','gada','text','mapi','info','terr','plob'}<={n.attrib['Type'] for n in manifest}
 assert ET.fromstring(read('Triggers',ar)).find('Element/InitFunc').text=='SA3_Initialize'
 assert 'SA3_Initialize();' in read('MapScript.galaxy',ar) and 'include "SA3Pure"' in read('MapScript.galaxy',ar)
 old=Path('work/local.galaxy').read_bytes()
 assert ar.read_file('SA3Pure.galaxy')==old.replace(b'void InitMap()', b'void SA3_Initialize()')
 assert 'DocInfo/Name='+title in read(gs,ar).splitlines()
 assert 'SA3FairLocal' in read('BankList.xml',ar)
 tab={(s.hash_a,s.hash_b):s.block_table_index for s in ar.hash_table if s.block_table_index<0xfffffffe}
 entries={}
 raw=ar.read_file('(attributes)')
 cnt=len(ar.block_table)
 assert raw[:8]==u(100)+u(5) and len(raw)==8+20*cnt
 for fn in ar.files+[b'(listfile)',b'(attributes)']:
  ix=tab[ar._hash(fn,'HASH_A'),ar._hash(fn,'HASH_B')]
  b=ar.block_table[ix]
  ar.file.seek(b.offset)
  data=unpacked(ar.file.read(b.archived_size),b.size,b.flags)
  if fn!=b'(attributes)':
   crc,md5=digest(data)
   assert raw[8+ix*4:12+ix*4]==crc,fn
   ref=raw[8+cnt*4+ix*16:24+cnt*4+ix*16]
   if fn==b'(listfile)' and ref==bytes(16):
    assert set(data.splitlines())==set(ar.files)
   else:assert ref==md5,fn
  entries[fn.decode()]=hexsha(data)
 ar.file.close()
 return dict(file=f.name,bytes=f.stat().st_size,sha256=hexsha(f.read_bytes()),dependency_names=dep,entry_sha256=entries)
if __name__=='__main__':
 f=Path(sys.argv[1]) if len(sys.argv)>1 else dst
 ret=calculate(f)
 print(ret['sha256'],len(ret['entry_sha256']),ret['dependency_names'])
 before=json.loads((base/'full01'/dst.with_suffix('.contents.json')).read_text(encoding='utf8'))
 changed=[k for k,v in ret['entry_sha256'].items() if before.get(k)!=v]
 print('changed',len(changed),changed[:16])
 (base/('verified-'+ret['sha256'][:10]+'.json')).write_text(json.dumps(ret,ensure_ascii=False,indent=2),encoding='utf8')
