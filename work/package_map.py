from probe import *
import zlib,bz2,struct,collections,io,json
from xml.etree import ElementTree as ET
u=lambda n:struct.pack('<I',n & 0xffffffff)
h=lambda n:struct.pack('<H',n)
title='星系舰队III纯净版'
dst=Path(title+'.SC2Map')
def description(text):
 return (text.replace('在星系舰队III中，',f'在{title}中，')
             .replace('In Star Armada II,',f'In {title},')
             .replace('스타 아르마다 II 에서는',f'{title}에서는'))
blocksize=16384
def enc(buf,name):
 k=a._hash('('+name+' table)','TABLE')
 d=0xeeeeeeee
 out=bytearray()
 for (v,) in struct.iter_unpack('<I',buf):
  d=(d+a.encryption_table[0x400+(k&255)])&0xffffffff
  out+=u(v^(k+d))
  k=(((~k<<21)+0x11111111)|(k>>11))&0xffffffff
  d=(v+33*d+3)&0xffffffff
 return bytes(out)
def getblock(ar,name):
 ix=ar.get_hash_table_entry(name).block_table_index
 b=ar.block_table[ix]
 assert ar.header['sector_size_shift']==5 and b.flags in [0x81000200,0x80000200,0x84000200]
 ar.file.seek(b.offset)
 block=ar.file.read(b.archived_size)
 return block,b.size,b.flags
def unpacked(block,length,flags):
 def decomp(t,n):
  if len(t)==n:return t
  if t[0]==2:return zlib.decompress(t[1:])
  if t[0]==16:return bz2.decompress(t[1:])
  raise ValueError((t[:8],len(t),n))
 if flags&0x01000000:return decomp(block,length)
 if length==0:return b''
 count=(length+blocksize-1)//blocksize
 off=struct.unpack_from('<%dI'%(count+1),block)
 out=bytearray()
 for i in range(count):
  t=decomp(block[off[i]:off[i+1]],min(length-len(out),blocksize))
  out+=t
 assert len(out)==length
 return bytes(out)
def packed(t):
 def sector(data):
  c=b'\x02'+zlib.compress(data,8)
  return c if len(c)<len(data) else data
 if len(t)<=blocksize:return sector(t),len(t),0x81000200
 pieces=[sector(t[k:k+blocksize]) for k in range(0,len(t),blocksize)]
 offsets=[4*(len(pieces)+1)]
 for b in pieces:offsets.append(offsets[-1]+len(b))
 return b''.join(map(u,offsets))+b''.join(pieces),len(t),0x80000200
def header():
 d=a.read_file('DocumentHeader')
 assert d[44:48]==u(6)
 p=48
 for i in range(6):p=d.index(b'\x00',p)+1
 out=d[:44]+u(2)+b'file:Campaigns/VoidStory.SC2Campaign\0file:Mods/Void.SC2Mod\0'
 count=struct.unpack_from('<I',d,p)[0];p+=4;out+=u(count)
 for j in range(count):
  k=struct.unpack_from('<H',d,p)[0];name=d[p+2:p+2+k];p+=2+k
  lang=d[p:p+4];k=struct.unpack_from('<H',d,p+4)[0];val=d[p+6:p+6+k];p+=6+k
  if name==b'DocInfo/Name':val=title.encode()
  if name==b'DocInfo/DescLong':val=description(val.decode('utf8')).encode('utf8')
  out+=h(len(name))+name+lang+h(len(val))+val
 assert p==len(d)
 return out
def as_text(x):return b'\xef\xbb\xbf'+x.replace('\r','').replace('\n','\r\n').encode('utf8')
def translated():
 merged={}
 for ar in [archive(13),a]:
  for line in read(gs,ar).splitlines():
   if not line or line.startswith('//') or '=' not in line:continue
   k,val=line.split('=',1)
   if k.startswith(('Param/Value/BAN_','Param/Value/MUTE_')) or k in ['Param/Value/'+id for id in ('lib_Auto_3C9763C2','lib_Auto_40940323','521E57D3','FA34A8D4')]:continue
   merged[k]=val
 merged['DocInfo/Name']=title
 merged['DocInfo/DescShort']='纯净版 | 独立统计 | 3v3 至 6v6'
 merged['DocInfo/DescLong']=description(merged['DocInfo/DescLong'])
 welcome='Param/Value/6761A39D'
 merged[welcome]=merged[welcome].replace('欢迎来到Star Armada III！',f'欢迎来到{title}！')
 return as_text(''.join(k+'='+v+'\n' for k,v in merged.items()))
def changes():
 doc=read('DocumentInfo')
 doc=re.sub(r'<Dependencies>.*?</Dependencies>','<Dependencies>\n        <Value>file:Mods/Void.SC2Mod</Value>\n        <Value>file:Campaigns/VoidStory.SC2Campaign</Value>\n    </Dependencies>',doc,flags=re.S)
 ET.fromstring(doc)
 bank=read('BankList.xml').replace('SA3Imperial','SA3FairLocal')
 gsdata=translated()
 return {b'DocumentInfo':doc.encode(),b'DocumentHeader':header(),b'BankList.xml':bank.encode(),
 b'MapScript.galaxy':Path('work/local.galaxy').read_bytes(),gs.encode():gsdata,
 b'enUS.SC2Data\\LocalizedData\\GameStrings.txt':gsdata}
def digest(data):return (u(zlib.crc32(data)),hashlib.md5(data).digest())
def build():
 files={}; archives={};modified=changes()
 for i in [9,10,11,12,13,14,15]:
  assert hashlib.sha256(find(keys[i]).read_bytes()).hexdigest()==keys[i]
  if i==14:continue
  ar=archives[i]=archive(i)
  for fn in ar.read_file('(listfile)').splitlines():
   if i!=15 and (fn in (b'DocumentHeader',b'DocumentInfo',b'ComponentList.SC2Components',b'PreloadAssetDB.txt') or fn.endswith((b'.version',b'\\GameStrings.txt'))):continue
   files[fn.upper()]=(fn,i)
 for fn in modified:files[fn.upper()]=(fn,0)
 attrs=[]
 tablelen=1
 while tablelen<len(files)*2+4:tablelen*=2
 hashes=[b'\xff'*16]*tablelen;blocks=bytearray()
 filelist=sorted(files.values(),key=lambda k:k[0].upper())
 listing=b''.join(fn+b'\r\n' for fn,_ in filelist)
 modified[b'(listfile)']=listing
 audit={};sources=collections.Counter()
 srcattrs={i:unpacked(*getblock(ar,b'(attributes)'))for i,ar in archives.items()}
 tmp=Path('work/staging.mpq')
 with tmp.open('wb') as out:
  out.write(b'\0'*32)
  for index,(fn,i) in enumerate(filelist+[(b'(listfile)',0),(b'(attributes)',0)]):
   if fn==b'(attributes)':
    attrs.append((b'\0'*4,b'\0'*16))
    modified[fn]=u(100)+u(5)+b''.join(c for c,m in attrs)+b''.join(m for c,m in attrs)
   if i:
    ar=archives[i];block,size,flags=getblock(ar,fn)
    idx=ar.get_hash_table_entry(fn).block_table_index
    st=srcattrs[i];count=len(ar.block_table)
    assert st[:8]==u(100)+u(5)
    origin=(st[8+idx*4:12+idx*4],st[8+count*4+idx*16:24+count*4+idx*16])
    try:plain=unpacked(block,size,flags)
    except Exception as ex:raise ValueError((fn,i,ex))
    assert origin==digest(plain),(fn,origin,digest(plain))
   else:
    plain=modified[fn];block,size,flags=packed(plain)
   assert len(plain)==size
   if fn!=b'(attributes)':attrs.append(digest(plain))
   audit[fn.decode()]=hashlib.sha256(plain).hexdigest()
   sources[i]+=1
   blocks+=struct.pack('<4I',out.tell(),len(block),size,flags)
   out.write(block)
   off=a._hash(fn,'TABLE_OFFSET')%tablelen
   while hashes[off]!=b'\xff'*16:off=(off+1)%tablelen
   hashes[off]=struct.pack('<4I',a._hash(fn,'HASH_A'),a._hash(fn,'HASH_B'),0,index)
  hpos=out.tell();out.write(enc(b''.join(hashes),'hash'))
  bpos=out.tell();out.write(enc(blocks,'block'))
  end=out.tell();out.seek(0)
  out.write(struct.pack('<4sIIHHIIII',b'MPQ\x1a',32,end,0,5,hpos,bpos,tablelen,len(attrs)))
 test=mpyq.MPQArchive(str(tmp))
 assert len(test.files)==len(filelist)
 for fn in test.files+[b'(listfile)',b'(attributes)']:
  pos=test._hash(fn,'TABLE_OFFSET')%tablelen
  target=test.get_hash_table_entry(fn)
  while test.hash_table[pos]!=target:
   assert test.hash_table[pos].block_table_index!=0xffffffff
   pos=(pos+1)%tablelen
  assert hashlib.sha256(unpacked(*getblock(test,fn))).hexdigest()==audit[fn.decode()]
 test.file.close()
 tmp.replace(dst)
 Path('work/contents.json').write_text(json.dumps(audit,ensure_ascii=False,indent=1),'utf8')
 print('verified',len(audit),sources,end,hashlib.sha256(dst.read_bytes()).hexdigest())
if __name__=='__main__':build()
