"""Make the source's data labels and their corresponding catalog references neutral."""
from editor_pack import *
previous=base/'df9-editable.mpq.bak'
assert hashlib.sha256(previous.read_bytes()).hexdigest()=='df9fb3f9aba9dd0f812538b4d8cfef17def155feea678ff5242ba06ecb01c2aa'
out=base/'neutral01'
out.mkdir(exist_ok=True)
ar=mpyq.MPQArchive(str(previous))
# Replacement identifiers contain a project-specific prefix. Keep old filename references
# intact. No asset file has such a name in this archive.
pairs=[
 ('BigFuckingGun','SA3SiegeCannon'),('BIGFUCKINGUN','SA3SiegeProjectile'),
 ('ChuChuMotherfucker','SA3EngineOverdrive'),('FuckingBigGun','SA3HeavyGun'),
 ('FuckingPotato','SA3ColdPotato'),('HeavyArmorFuCK','SA3HeavyArmorPiercing'),
 ('MissileFUCKYE','SA3MissileShockwave'),('SlowFUCKING','SA3SlowField'),
 ('FUCKKKKK','SA3StatusEffect'),('FUCKKKK','SA3StatusCheck'),
 ('FuckYou','SA3EffectGate'),('fuckyou','sa3effectgate'),('ApplyFuck','SA3ApplyStatus'),
 ('fuckREQIUER','SA3StatusRequirement')]
def fixtext(data,fn):
 for s,t in pairs:
  assert t.encode() not in data
  data=data.replace(s.encode(),t.encode())
 if fn.endswith(b'GameStrings.txt'):
  rules={'Big Fucking Gun Missile':'重型攻城炮弹','Big Fucking Gun SHBC':'重型攻城炮冲击',
         'Chu Chu Motherfucker Base Apply Buff':'引擎超载基础效果',
         'Chu Chu Motherfucker Stack Apply Buff':'引擎超载叠加效果',
         '干**的!':'引擎超载','=SA3StatusEffect\r':'=状态效果\r','=SA3SlowField\r':'=减速力场\r'}
  for s,t in rules.items():data=data.replace(s.encode(),t.encode())
  data=re.sub(br'(?m)^(Button/Tooltip/TerranSA3EngineOverdriveActive=)[^\r\n]*',
          lambda m:m[1]+'启动引擎超载，逐步提高移动速度和碰撞伤害。'.encode(),data)
  assert b'fuck' not in data.lower()
 return data
modified={}
assert not any(b'fuck' in fn.lower() for fn in ar.files)
for fn in ar.files:
 if not fn.lower().endswith((b'.xml',b'.txt',b'.sc2style',b'.sc2layout',b'.sc2cutscene',b'.galaxy')):continue
 old=unpacked(*getblock(ar,fn))
 if b'fuck' not in old.lower():continue
 assert not fn.lower().endswith(b'.galaxy')
 data=fixtext(old,fn)
 left=[line[:130] for line in data.splitlines() if b'fuck' in line.lower() and b'MEMESOUNDS\\' not in line]
 assert not left,(fn,left[:4])
 if fn.endswith(b'.xml'):
  ET.fromstring(data)
  # Every modified XML can be fully restored by the inverse name substitution.
  copy=data
  for s,t in reversed(pairs):copy=copy.replace(t.encode(),s.encode())
  assert copy==old,fn
 if fn.endswith(b'.txt') and b'LocalizedData' in fn:
  assert len(old.splitlines())==len(data.splitlines())
  def keys_of(raw):return {row.split(b'=',1)[0]for row in raw.splitlines()if b'=' in row}
  assert len(keys_of(old))==len(keys_of(data)),fn
 if old!=data:modified[fn]=data
print('changed',len(modified),[i.decode() for i in modified])
ar.file.close()
pack(previous,out/dst.name,modified)
