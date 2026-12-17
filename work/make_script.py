from trace import *
from inspect_map import unpack
import json,struct,collections
assert hashlib.sha256(find(keys[15]).read_bytes()).hexdigest()==keys[15]
# Resolve only constant, in-map string references. Never run the source.
raw=bytes(y^112 for n in unpack(L[103:715]) for y in struct.pack('<i',n))
ends=[0]+[n^3186981 for n in list(unpack(L[718:747]))[:7182]]
words=[raw[a:b] for a,b in zip(ends,ends[1:])]
assert words[594]==b'BAN' and words[806]==b'Mute'
def quote(t):
 if len(t)>192:return '('+'+'.join(quote(t[i:i+192]) for i in range(0,len(t),192))+')'
 if all(32<=c<127 and c not in (34,92) for c in t): return '"'+t.decode()+'"'
 return '"'+''.join('\\x%02x'%c for c in t)+'"'
matches=re.compile(r'lllIIl1lI\[([^\]]+)\]\[([^\]]+)\]\[([^\]]+)\]')
def lookup(m):
 idx=(calc(m[1])<<16)+(calc(m[2])<<8)+calc(m[3])
 return quote(words[idx])
def expand(t):
 t=matches.sub(lookup,t)
 while (i:=t.find('lllIII11I('))!=-1:
  j=i+len('lllIII11I('); k=j; d=1
  while d:
   d+=(t[k]=='(')-(t[k]==')');k+=1
  t=t[:i]+quote(words[calc(t[j:k-1])])+t[k:]
 assert 'lllIIl1lI[' not in t
 return t
Z=L[:]
def setlines(i,j,code):
 Z[i]=code
 for k in range(i+1,j+1):Z[k]=''
# Keep native libraries, drop the packed pool and replace lookups with literals.
setlines(1,13,'// Star Armada III - local fair play edition. Original map credits retained in document.')
Z[64]=Z[64].split(';include')[0]+';'
setlines(65,749,'include "TriggerLibs/NativeLib"\ninclude "TriggerLibs/LibertyLib"\nvoid')
# The management VM, browser bridge, extra entry points and entire RTD dispatcher are omitted.
# The two auxiliary data codecs are not needed by this local edition.
Z[21003]=L[21003].split('}')[0]+'}'
setlines(21004,26271,'void InitMap(){ ll11l1III(); IllIlll1(); }')
# Replace the VM prototypes by inert type-correct adapters. Drop unused wrappers below.
protos=re.findall(r'(\w+)\s+(\w+\([^;]*?\));',' '.join(['void']+F[12838:12944]))
assert len(protos)==41,len(protos)
Z[12837]=Z[12837][:-4]
setlines(12838,12943,'int')
Z[20779]=L[20779].replace('lll1llII();','')[:-4]
setlines(20780,20876,'int')
Z[13374]='l1IIl111(){}void'
Z[13383]='l11I1lI11(){}int'
Z[13558]='Il11lI1I;}const int'
Z[20488]=''
# Two self-contained codec interfaces, no execution or remote data.
setlines(13324,13328,'IlIIIll(arrayref<KeInitializeDpc>KeRemoveQueueDpc,int IIl111l1){return "";}KeInitializeDpc l1l11Ill1;int')
setlines(13411,13418,'ll1II1III(string lllI1111l,arrayref<l1I1lI111>I1lI1I1I){return false;}string l11I1III1(arrayref<l1I1lI111>KeRemoveQueueDpc,int IIl111l1,int l11llI1lI){return "";}l1I1lI111 RtlTestBit;int')
# Blunt account/data driven readers even when invoked from other ordinary functions.
setlines(13482,13512,'''l111I1lI1(int p,string k){return false;}
string Il1I1llI(string k,bool b){return "";}
int lIIIll11(int p,string k){return 0;}
string l1llII111(int p,string k,bool b){return "";}
string l1111l11I(int p,string k,bool b){return "";}string''')
Z[14358]='"";}string'
# Team assignment retains the original default/random path but accepts no preset groups.
Z[14473]=F[14473].split('lIII1I11(')[0]
Z[14474]='for(buildingID=1;buildingID<=12;buildingID+=1){'
Z[14475]='cameraSpeed=false;'+F[14475].split('ll1lIlIII[buildingID];}')[1]
# A match launched alone has an empty opposing roster by design. Record this once
# at setup so a normal match with one remaining player still ends on departures.
assert Z[16643].endswith('}void')
Z[16643]=Z[16643][:-4]+'bool sa3SoloStart=false;void'
Z[16654]+='sa3SoloStart=(PlayerGroupCount(AsymmetricKeyAlgorithm.lllI1ll)==1);'
for i,expected in [(18627,2),(18628,1),(18671,2),(18918,1),(18919,1),(18920,1)]:
 Z[i],n=re.subn(r'\(l11ll1IlI\[([^\]]+)\]==',r'(!sa3SoloStart&&l11ll1IlI[\1]==',Z[i])
 assert n==expected,(i,n)
# No historical competitive profiles or overrides. Keep per-session starting defaults.
Z[17311]=L[17311].rsplit('bool',1)[0]+'void'
setlines(17312,17317,'I1II1II(int l1IIl1lII);void')
Z[17326]='DefaultUnitSpeed[buildingID]=2500;MmSystemLockPagesCount[buildingID]=2500;DefaultResourceGatherRate[buildingID]=0;}}bool'
Z[17340]='true;}I1llI1II();'+L[17340].split('I1llI1II();',1)[1]
Z[17342]=L[17342].split('SetAlgorithmBlockSize();')[0]+'SetAlgorithmBlockSize();'
Z[17343]=''
# The old single-player auto-open path bypassed the removed debug chat command.
assert 'IIIlll11(IllII,true,false);' in Z[17342]
Z[17342]=Z[17342].replace('IIIlll11(IllII,true,false);','')
setlines(17181,17184,'l1I11IIll(){}void IIIlll1l(int p){}const int')
setlines(20158,20167,'IIII11I(bool a,bool b){return false;}void l1llIIllI(){}int')
for reg in ('l1IIIII11();','l1llIIllI();'):
 assert Z[20778].count(reg)==1
 Z[20778]=Z[20778].replace(reg,'')
setlines(17281,17289,'')
Z[17344]='l1IIlII(5,Il11I1ll[152]);'+F[17344].split('l1IIlII(5,Il11I1ll[152]);')[1]
# Do not schedule collection of chat messages or delayed external callbacks.
Z[17216]='true;}bool'
setlines(17217,17223,'')
Z[17227]='buildingID;}string'
Z[17228]='DefaultBuildingVision;int'
setlines(17229,17237,'MmSessionSize=0;bool')
# Disable destructive voting and stale controls, retain the normal race ballot.
setlines(16982,17001,'IllIllll(){}void III11Ill(int I1l1I){}void')
# Keep the four map controls clear of the native SC2 bottom-right menu buttons.
for i,offsets in [(17057,{320:398}),(19313,{260:334,200:270,380:462})]:
 Z[i]=F[i]
 for old,new in offsets.items():
  prefix='l11l1III(CertificateTrust[3],60,40,Il11I1ll[84],'
  assert Z[i].count(prefix+str(old)+',320,')==1
  Z[i]=Z[i].replace(prefix+str(old)+',320,',prefix+str(new)+',320,')
Z[19314]=L[19314].split('if((')[0]+L[19314].split('false);}',1)[1]
# Remove callbacks together with their registration calls.
removed=[]
for b,e in [(17392,17399),(18943,19203),(19204,19222),(19223,19288),(20114,20141)]:
 q=' '.join(F[b:e+1])
 for name in re.findall(r'\b(\w+)\(\)\{\w+=l11llIII1\(',q):
  assert Z[20778].count(name+'();')==1,name
  Z[20778]=Z[20778].replace(name+'();','')
  removed.append(name)
 assert F[b-1].endswith('bool') and F[e].endswith('bool')
 setlines(b,e,'')
# Standard information UI: show slot instead of a stable account ID, no kick button.
setlines(20192,20209,'l1IlI111l(int p){return "P"+IntToString(p);}void')
Z[20223]=F[20223].split('l1(I1lIll(),50,50,Il11I1ll[140],500+')[0]+'IllIIIlI=0;'+F[20223].split('IllIIIlI=0;',1)[1]
Z[20224]=F[20224].split('ll1IIlIl("Param/Expression/lib_Auto_5DEBEF87"')[0]
Z[20225]=''
Z[20226]='}}}bool'
# Retain self-contained local statistics only, never read original account data.
Z[16642]=expand(L[16642]).replace('"agentphilipscalm"','"SA3FairLocal"')
assert 'SA3FairLocal' in Z[16642]
Z[20697]='buildingID;}void'
Z[20717]=re.sub(r'\blll11\([^)]*\);','',L[20717])
# No persisting timestamped records keyed by player handle.
Z[20702]='lllIIl1l;}void'
# Avoid re-identifying players through unused storage helpers.
assert 'PlayerHandle(' in L[3003] and L[3003].startswith('II1IIIl(){')
Z[3003]='II1IIIl(){DataTableSetString(false,"syscall_ret","");}void'
# Drop unused administrative native adapters at their single sink.
for i in range(750,3734):
 if 'KickFromGame(' in Z[i] or 'PlayerSetState(' in Z[i]:
  Z[i]=re.sub(r'\{(?:KickFromGame|PlayerSetState)\(.*?\);\}',r'{}',Z[i])
# Future proof: reject any call across the removed boundary.
code='\n'.join(Z[1:])
left=[]
for ret,sig in protos:
 name=sig.split('(')[0]
 if re.search(r'\b'+name+r'\b',code):left.append(name)
print('removed registrations',len(removed),'boundary',left)
print('syntax transitions',[(i,F[i][-48:]) for i in (17311,17317,20487,20488,20697,20702,20717)])
assert not left
code=expand(code)
Path('work/local.galaxy').write_text(code,encoding='utf8',newline='\n')
print('map script',len(code))
