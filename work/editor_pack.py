"""Prepare an editor source from the already tested local map. No change to the original caches."""
from package_map import *
import sys,time
base=Path('work/editor')
base.mkdir(exist_ok=True)
src=base/'pre-editor.mpq.bak'
if not src.exists():src=dst
raw_hash='d0b24bcd2e2c42bc2225bd3df296fb58cd8a6d471773e75ed80eb90d96f08bf1'
def publish_info(ar,override,cn_assets):
 # Both builds use the two standard game dependencies. For the compact
 # CN build, reference only the graphic/audio bundles from the source map.
 deps=ET.fromstring(read('DocumentInfo',a)).findall('Dependencies/Value')
 deps=[x.text for x in deps[:6 if cn_assets else 2]]
 assert not any('PMS' in d or 'StarAramadaUV' in d for d in deps)
 doc=read('DocumentInfo',ar)
 doc=re.sub(r'<Dependencies>.*?</Dependencies>',lambda _:'<Dependencies>\n'+''.join('        <Value>'+d+'</Value>\n' for d in deps)+'    </Dependencies>',doc,flags=re.S)
 ET.fromstring(doc)
 override[b'DocumentInfo']=doc.encode('utf8')
 def editdesc(s):
  if '注意：本图现由' in s:
   s=s.split('注意：本图现由')[0]+'本图为独立修改版，单独统计战绩，不继承原图的管理名单。'
  return s
 for lang in ('zhCN','enUS'):
  fn=(lang+r'.SC2Data\LocalizedData\GameStrings.txt').encode()
  lines=read(fn,ar).splitlines()
  out=[editdesc(s) if s.startswith('DocInfo/DescLong=') else s for s in lines if not s.startswith('DocInfo/Website=')]
  override[fn]=as_text('\n'.join(out)+'\n')
 d=ar.read_file('DocumentHeader');pos=48
 for _ in range(struct.unpack_from('<I',d,44)[0]):pos=d.index(b'\x00',pos)+1
 count=struct.unpack_from('<I',d,pos)[0];pos+=4;values=[]
 for _ in range(count):
  n=struct.unpack_from('<H',d,pos)[0];name=d[pos+2:pos+2+n];pos+=n+2
  lang=d[pos:pos+4];n=struct.unpack_from('<H',d,pos+4)[0];v=d[pos+6:pos+6+n];pos+=n+6
  if name==b'DocInfo/Website':continue
  if name==b'DocInfo/DescLong':v=editdesc(v.decode('utf8')).encode('utf8')
  if name==b'DocInfo/DescShort':v='纯净版 | 独立统计 | 3v3 至 6v6'.encode('utf8')
  values.append(h(len(name))+name+lang+h(len(v))+v)
 assert pos==len(d)
 # Preserve the order used by the native editor on save.
 ordered=deps
 override[b'DocumentHeader']=d[:44]+u(len(deps))+b''.join(x.encode()+b'\0' for x in ordered)+u(len(values))+b''.join(values)
def gen_changes(ar,cn_assets=False):
 manifest=ET.Element('Components')
 for kind,path in [('gada','GameData'),('text','zhCN'),('info','DocumentInfo'),('mapi','MapInfo'),('trig','Triggers'),('terr','t3Terrain.xml'),('plob','Objects'),('text','enUS'),('font','UI/FontStyles.SC2Style'),('uiui','UI/Layout/DescIndex.SC2Layout')]:
  node=ET.SubElement(manifest,'DataComponent',Type=kind)
  if kind=='text':
   node.set('Locale',path)
   node.text='GameText'
  else:node.text=path
 ET.indent(manifest,space='    ')
 head='<?xml version="1.0" encoding="utf-8"?>\n'
 trigs=head+'''<TriggerData>
    <Root>
        <Item Type="CustomScript" Id="53A30001"/>
    </Root>
    <Element Type="CustomScript" Id="53A30001">
        <InitFunc>SA3_Initialize</InitFunc>
        <ScriptCode>
            include &quot;SA3Pure&quot;
        </ScriptCode>
    </Element>
</TriggerData>
'''
 code=unpacked(*getblock(ar,b'MapScript.galaxy'))
 assert code.count(b'void InitMap()')==1
 code=code.replace(b'void InitMap()',b'void SA3_Initialize()')
 wrapper=b'include "TriggerLibs/NativeLib"\r\ninclude "SA3Pure"\r\nvoid InitMap () {\r\n    libNtve_InitLib();\r\n    SA3_Initialize();\r\n}\r\n'
 override={b'ComponentList.SC2Components':as_text(head+ET.tostring(manifest,encoding='unicode')+'\n'),
  b'Triggers':as_text(trigs),b'SA3Pure.galaxy':code,b'MapScript.galaxy':wrapper}
 ver=bytearray(ar.read_file('DocumentInfo.version'))
 ver[4:8]=b'girt'
 ver[32:36]=u(1)
 ver[36:40]=u(int(time.time()))
 override[b'Triggers.version']=bytes(ver)
 for lang in ('zhCN','enUS'):
  override[(lang+r'.SC2Data\LocalizedData\TriggerStrings.txt').encode()]=as_text('CustomScript/Name/53A30001='+title+' - 初始化\n')
 style=br'Base.SC2Data\UI\FontStyles.SC2Style'
 s=read(style,ar)
 for key,alternate in [(r'UI\Fonts\MetronicforBlizzard.otf','#FontStandard'),(r'UI\Fonts\LiquidCrystal-Bold.otf','#FontNumbers'),('#FontBoss','#FontHeader'),('#CDT2','#FontStandard')]:
  s=s.replace('font="'+key+'"','font="'+alternate+'"')
 for name in ['CpTooltipTitle','CpTooltipText','CpTooltipInfo','MasteryLore','MasteryIngame']:
  s=s.replace('<Style name="'+name+'" ','<Style name="'+name+'" font="#FontStandard" ')
 s=s.replace('textcolor="#ColorLightRedGradient2"','textcolor="255,140,140"')
 ET.fromstring(s)
 override[style]=as_text(s)
 layout=br'Base.SC2Data\UI\Layout\NewUI.SC2Layout'
 t=read(layout,ar)
 # Optional decorative corners reference missing menu templates. Leave the
 # background, animation and the actual controls intact.
 t,n=re.subn(r'(?m)^[ \t]*<Frame type="Image" name="Corner\w+" template="MenuBackGroundTemplate/[^"]+" />\n','',t)
 assert n==8
 ET.fromstring(t)
 override[layout]=as_text(t)
 publish_info(ar,override,cn_assets)
 return override
def pack(path,outname,modified,cn_assets=False,omit=frozenset()):
 ar=mpyq.MPQArchive(str(path))
 assert path.resolve()!=outname.resolve() and not outname.exists()
 files=set(ar.files)
 if omit:
  assert not cn_assets and not set(omit).intersection(modified) and set(omit)<=files
  assert all(f.lower().endswith((b'.m3',b'.dds')) or f in {br'enUS.SC2Data\LocalizedData\GameStrings.txt',br'enUS.SC2Data\LocalizedData\TriggerStrings.txt'} for f in omit)
  files.difference_update(omit)
 if cn_assets:
  core=set(a.read_file('(listfile)').splitlines())
  needed={name.upper() for name in core}
  files={name for name in files if name.upper() in needed}
  for i in range(9,13):
   a1=archive(i);names=a1.read_file('(listfile)').splitlines()
   assert not [n for n in names if n.lower().endswith((b'.galaxy',b'.sc2lib',b'.xml',b'.sc2layout',b'.sc2style'))]
   a1.file.close()
 fnames=sorted(files|set(modified),key=bytes.upper)
 modified[b'(listfile)']=b''.join(fn+b'\r\n' for fn in fnames)
 fnames.extend([b'(listfile)',b'(attributes)'])
 hsize=1
 while hsize<len(fnames)*2:hsize*=2
 hashes=[b'\xff'*16]*hsize;blocks=bytearray()
 crcs=[];mds=[]
 digestmap={}
 def index(ar):
  return {(h.hash_a,h.hash_b):h.block_table_index for h in ar.hash_table if h.block_table_index<0xfffffffe}
 ht=index(ar)
 def quick(arc,t,fn):
  b=arc.block_table[t[arc._hash(fn,'HASH_A'),arc._hash(fn,'HASH_B')]]
  assert not b.flags & 0x10000
  arc.file.seek(b.offset);return arc.file.read(b.archived_size),b.size,b.flags
 tmp=outname.with_suffix('.part')
 with tmp.open('xb') as out:
  out.write(b'\0'*32)
  for i,fn in enumerate(fnames):
   if fn==b'(attributes)':
    modified[fn]=u(100)+u(5)+b''.join(crcs)+b'\0'*4+b''.join(mds)+b'\0'*16
   if fn in modified:
    data=modified[fn];blob,length,flags=packed(data)
   else:
    blob,length,flags=quick(ar,ht,fn)
    data=unpacked(blob,length,flags)
   assert length==len(data)
   crcs.append(u(zlib.crc32(data)));mds.append(hashlib.md5(data).digest())
   digestmap[fn.decode()]=hashlib.sha256(data).hexdigest()
   blocks+=struct.pack('<4I',out.tell(),len(blob),length,flags)
   out.write(blob)
   ix=ar._hash(fn,'TABLE_OFFSET')%hsize
   while hashes[ix]!=b'\xff'*16:ix=(ix+1)%hsize
   hashes[ix]=struct.pack('<4I',ar._hash(fn,'HASH_A'),ar._hash(fn,'HASH_B'),0,i)
  hpos=out.tell();out.write(enc(b''.join(hashes),'hash'))
  bpos=out.tell();out.write(enc(blocks,'block'))
  end=out.tell();out.seek(0)
  out.write(struct.pack('<4sIIHHIIII',b'MPQ\x1a',32,end,0,5,hpos,bpos,hsize,len(fnames)))
 ar.file.close()
 test=mpyq.MPQArchive(str(tmp))
 assert set(test.files)==set(fnames[:-2])
 ht=index(test)
 for fn in fnames:
  assert hashlib.sha256(unpacked(*quick(test,ht,fn))).hexdigest()==digestmap[fn.decode()]
 test.file.close()
 tmp.rename(outname)
 outname.with_suffix('.contents.json').write_text(json.dumps(digestmap,ensure_ascii=False,indent=2),'utf8')
 print('verified',len(digestmap),outname,end,hashlib.sha256(outname.read_bytes()).hexdigest())
if __name__=='__main__':
 assert hashlib.sha256(src.read_bytes()).hexdigest()==raw_hash
 compact='--cn-assets' in sys.argv
 ar=mpyq.MPQArchive(str(src));data=gen_changes(ar,compact);ar.file.close()
 out=base/(sys.argv[1] if len(sys.argv)>1 else 'test01')
 out.mkdir(exist_ok=True)
 pack(src,out/dst.name,data,compact)
