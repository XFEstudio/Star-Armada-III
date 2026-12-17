"""Build the separate publication copy. No external asset downloads or changes to the full local source."""
from editor_pack import *
import json
srcf=base/'2386-editable.mpq.bak'
assert hashlib.sha256(srcf.read_bytes()).hexdigest()=='2386105a674edbd6c7508045c2e3381ccf5699e0c5fa9abd1e484626fefd0e42'
db=json.loads((base/'unused-assets.json').read_text('utf8'))
selected=['Wraith_Umojan_Collection_portrait','Spacestations_mengsk','BattleCruiser_NoradII','Siegetank_mengsk_collection_portrait','SpaceStationUmojan','ProtossFrigate_Taldarim','Tempest_Nerazim_Portrait','Medivac_Mengsk_Collection_Portrait','Deprecated_Tempest_Portrait','Deprecated_Sentry_Portrait','ImperialWitness_mengsk_collection_Portrait','PredatorPortrait_BlackOps']
selected.remove('BattleCruiser_NoradII')
selected+=['Nerazim_Tempest_Shakuras','Hybrid_RiftEx','MotherShipCore_Nerazim','Battlecruiser_Gorgon_WarfieldCollection_Alternate']
unused={f:fields for f,fields in db.items() if Path(f).stem in selected}
assert len(unused)==len(selected)
omit=set(unused)
n=0
for f,(amount,tex) in unused.items():
 n+=amount
 for t,size in tex.items():
  if 'storm_uther' in t.lower() or Path(t).name=='escapeship_norm.dds':n-=size
  else:omit.add(t)
print(len(omit),'assets;',n,'bytes saved')
assert n>36000000
out=Path('国服发布源文件')
out.mkdir(exist_ok=True)
pack(srcf,out/dst.name,{},omit={f.encode() for f in omit})
sums=out/dst.with_suffix('.contents.json')
last=json.loads(sums.read_text("utf8"))
orig=json.loads((base/'verified-2386105a67.json').read_text('utf8'))['entry_sha256']
assert set(orig)-last.keys()==omit and not last.keys()-orig.keys()
assert {f for f in last if last[f]!=orig[f]}=={'(listfile)','(attributes)'}
sums.rename(base/'compact-contents.json')
(base/'publication-trim.json').write_text(json.dumps(dict(original_sha256=hashlib.sha256(srcf.read_bytes()).hexdigest(),sha256=hashlib.sha256((out/dst.name).read_bytes()).hexdigest(),removed=sorted(omit),removed_compressed_bytes=n),ensure_ascii=False,indent=2),'utf8')
print('verified all retained entries')
