from editor_pack import *
old=base/'519e-editable.mpq.bak'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='519e2aed4e31892592b91d1d880916978325d1f70a96931e9e2dcfd2bff7e288'
ar=mpyq.MPQArchive(str(old))
up=br'Base.SC2Data\GameData\UpgradeData.xml'
before=ar.read_file(up)
upd,n=re.subn(br'(?m)^[ \t]*<ScoreResult value="BuildOrder"\s*/>\r?\n',b'',before)
assert n==1006 and upd.count(b'<EffectArray')==before.count(b'<EffectArray')==45816
assert upd.count(b'<ScoreAmount')==before.count(b'<ScoreAmount')==1013
ET.fromstring(upd)
omit={i for i in ar.files if i.lower().startswith(b'enus.sc2data')}
assert len(omit)==2
for name in omit:
 assert ar.read_file(name)==ar.read_file(b'zhCN'+name[4:])
ml=b'ComponentList.SC2Components'
manifest,n=re.subn(br'(?m)^[ \t]*<DataComponent Type="text" Locale="enUS">GameText</DataComponent>\r?\n',b'',ar.read_file(ml))
assert n==1
doc,n=re.subn(br'(?s) *<PatchNote>.*?</PatchNote>\r?\n',b'',ar.read_file('DocumentInfo'))
assert n==1
ET.fromstring(manifest);ET.fromstring(doc)
d=ar.read_file('DocumentHeader');pos=48
for _ in range(struct.unpack_from('<I',d,44)[0]):pos=d.index(b'\x00',pos)+1
head=d[:pos]
count=struct.unpack_from('<I',d,pos)[0];pos+=4;values=[]
for _ in range(count):
 start=pos
 n=struct.unpack_from('<H',d,pos)[0];name=d[pos+2:pos+2+n];pos+=n+2
 lang=d[pos:pos+4];n=struct.unpack_from('<H',d,pos+4)[0];v=d[pos+6:pos+6+n];pos+=n+6
 if lang==b'NChz' and not name.startswith(b'DocInfo/PatchNote'):values.append(d[start:pos])
assert pos==len(d) and len(values)>10
newheader=head+u(len(values))+b''.join(values)
modified={up:upd,ml:manifest,b'DocumentInfo':doc,b'DocumentHeader':newheader}
ar.file.close()
out=base/'cntext01'
out.mkdir(exist_ok=True)
pack(old,out/dst.name,modified,omit=omit)
print('CN text only, deleted duplicate files',len(omit),'header values',len(values))
