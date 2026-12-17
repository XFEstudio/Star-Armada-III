"""Data layer for voted flagships. cards.py attaches the commands to each faction."""
from fleet.base import *
from fleet.registry import FLEET
from xml.etree import ElementTree as ET
import re,json
keys=[z[0]for z in FLEET]
names=['复制者大君主','黑色行动阿尔忒弥斯','先进科学球','盖瑞','暗影母舰','混乱航母','拟态者','原始巢虫领主','黯黑恐惧','恶性体','幻象航母','重型战列舰','幻影战列舰','感染船坞','净化者禁卫航母']
roles=['机动支援','潜行突击','战场干扰','光环支援','隐匿掩护','触手母舰','近距感染','巢虫突袭','灵能压制','酸液轰击','虚空舰载机','重炮攻坚','隐形伏击','工程生产','净化者支援']
tips=[
 '出场按 C 可提前破茧。每 2 秒为 12 范围内其他友方旗舰补充 30 点护盾和 12 点能量。可主动释放灵能毁灭。',
 '携带大和炮、隐形设备与核鱼雷。适合从侧翼干扰和击破敌方火力舰。',
 '伽马射线与辐射弹头压制敌舰，可使用防御矩阵保护队友，利用时间跳跃撤离。',
 '通过治疗、加速与能量场支援附近队友。选好光环并抓准强化时机。',
 '借助隐形力场掩护舰队，用暗影护盾和全息诱饵应对集火。',
 '舰载机在外线牵制，近身时用触手和感染导弹作战。',
 '利用触手和冲锋压住前线。每 2 秒使 8 范围内的敌方旗舰受到 60 点感染伤害。',
 '出场按 C 可提前破茧。利用近身吸取和巢虫持续消耗敌人，必要时结茧。',
 '使用重型灵能冲击、埃蒙之视和虚空裂隙限制敌方行动。',
 '每 2 秒对 7 范围内的敌方旗舰造成 90 点酸蚀伤害。阵亡时在 10 范围内引发 300 点酸爆。研究 EMP 后，在基地按 E → R → G 装填，需 1000 能量。返回主面板，按 R 选中敌舰发射。',
 '混合体航母，利用虚空拦截机与侦察机作战，可发动毁灭波或相位转移。',
 '重型高速等离子炮组集中对付大型目标。注意保护侧翼，避免被舰载机包围。',
 '隐形力场掩护蓄能，切换等离子武器把握伏击时机。',
 '进入工程模式后训练独立支援舰，并用灵能发射器和感染设施控制战场。',
 '部署净化者道标，研究并派出支援无人机，保护友方舰队。']
buttons=[x["button"]for x in json.loads(Path('work/ballot/ships_evidence.json').read_text('utf8'))]+['BuildMechaCorruptor2','BuildPurifierCommandCarrier']
def path(k):return ('Base.SC2Data\\GameData\\'+k+'Data.xml').encode()
def get(ch,ar,k):return ch.get(path(k)) or ar.read_file(path(k))
def block(s,tag,id):
 m=re.search(br'<'+tag.encode()+br' id="'+id.encode()+br'"[^>]*(?<!/)>.*?</'+tag.encode()+b'>',s,re.S)
 assert m,(tag,id)
 return m[0]
def append(s,rows):
 return once(s,b'</Catalog>',b'\r\n'.join([b'    '+x for x in rows])+b'\r\n</Catalog>')
def val(v,k):return v.find(k).get('value')
def init(ch,ar):
 u=get(ch,ar,'Unit')
 f=block(u,'CUnit','HiveCerebro')
 f=once(f,b'id="HiveCerebro"',b'id="SA3ReplicatorOverlord"')
 f=once(f,b'<Description value="Button/Tooltip/HCRB"/>',b'<Description value="Button/Tooltip/SA3F01"/>')
 for k,v in [('Speed','1.65'),('Acceleration','0.55'),('LifeStart','8200'),('LifeMax','8200'),('ShieldsMax','5800')]:
  f,n=re.subn(b'<'+k.encode()+br' value="[^"]+"/>',('<%s value="%s"/>'%(k,v)).encode(),f);assert n==1
 # Keep the brain's researched abilities, with an independent repair pulse and unit identity.
 u=append(u,[f])
 for k in ['FlagshipDock','HiveNest','QuantumGate']:
  a=block(u,'CUnit',k)
  b=once(a,b'</CUnit>',b'    <AbilArray Link="SA3TestYard"/>\r\n    </CUnit>')
  u=once(u,a,b)
 ch[path('Unit')]=u
 a=get(ch,ar,'Actor')
 actor=block(a,'CActorUnit','HiveCerebro')
 actor=actor.replace(b'id="HiveCerebro"',b'id="SA3ReplicatorOverlord"').replace(b'unitName="HiveCerebro"',b'unitName="SA3ReplicatorOverlord"')
 actor=actor.replace(b'SetTintColorBlendPair {0,255,0 20.000000}',b'SetTintColorBlendPair {50,205,255 35.000000}')
 actor=re.sub(br'<UnitIcon value="[^"]+"/>',lambda m:br'<UnitIcon value="buttons\Wireframe-Collection-Mecha-Overlord.dds"/>',actor)
 ch[path('Actor')]=append(a,[actor])
def yard(ch,ar):
 u=get(ch,ar,'Upgrade')
 lock=block(u,'CUpgrade','LOCKFLAGSHIPHBS').replace(b'id="LOCKFLAGSHIPHBS"',b'id="LOCKFLAGSHIPSA3Trial"')
 for key,slot in [('TrainFlagshipDockTerranBlackOps',9),('TrainQuantumGateProtossPurifier',8),('TrainHiveNestZergInfested',3)]:
  ref='Abil,%s,InfoArray[Train%d].Button.Requirements'%(key,slot)
  lock,n=re.subn(re.escape(ref.encode())+br'" Value="[^"]+"',ref.encode()+b'" Value="COMMINGSOON"',lock)
  assert n==1
 ch[path('Upgrade')]=append(u,[lock,b'<CUpgrade id="SA3TrialAccess"><Flags index="TechTreeCheat" value="0"/><MaxLevel value="1"/></CUpgrade>'])
 rq=get(ch,ar,'Requirement');rn=get(ch,ar,'RequirementNode')
 orig=ET.fromstring(block(rq,'CRequirement','FlagshipBuildLimit')).find('NodeArray').get('Link')
 join=ET.fromstring(block(rn,'CRequirementNot',orig)).find('OperandArray').get('value')
 had=block(rn,'CRequirementOr',join)
 add=[];new=[]
 for k in keys:
  node='CountUnit'+k+'QueuedOrBetter'
  if node.encode() not in had:
   add.append(('<OperandArray value="%s"/>'%node).encode())
   if ('id="'+node+'"').encode() not in rn:
    new.append(('<CRequirementCountUnit id="%s"><Flags index="TechTreeCheat" value="0"/><Tooltip value=""/><Count Link="%s" State="QueuedOrBetter"/></CRequirementCountUnit>'%(node,k)).encode())
 assert len(add)==5
 # Only expand the shared limit. A second copy would drift when another ship is added.
 rn=once(rn,had,once(had,b'</CRequirementOr>',b''.join(add)+b'</CRequirementOr>'))
 new+=[b'<CRequirementCountUpgrade id="SA3TrialEnabled"><Flags index="TechTreeCheat" value="0"/><Count Link="SA3TrialAccess" State="CompleteOnly"/></CRequirementCountUpgrade>',
  ('<CRequirementAnd id="SA3TrialFree"><OperandArray value="SA3TrialEnabled"/><OperandArray value="%s"/></CRequirementAnd>'%orig).encode()]
 ch[path('RequirementNode')]=append(rn,new)
 ch[path('Requirement')]=append(rq,[b'<CRequirement id="SA3TrialFlagshipLimit"><NodeArray index="Show" Link="SA3TrialFree"/><NodeArray index="Use" Link="SA3TrialFree"/></CRequirement>'])
 ab=get(ch,ar,'Abil')
 y=block(ab,'CAbilTrain','TrainFlagshipDockTerranBlackOps')
 basic=re.search(br'<InfoArray index="Train2".*?</InfoArray>',y,re.S)[0]
 header=y.split(b'<InfoArray',1)[0].replace(b'TrainFlagshipDockTerranBlackOps',b'SA3TestYard')
 rows=[];bt=get(ch,ar,'Button')
 btns=[];icons=[]
 from fleet.economy import times
 durations=times(ab)
 for i,(k,face) in enumerate(zip(keys,buttons),1):
  nm='SA3F%02d'%i
  train=ET.fromstring(basic); train.set('index','Train%d'%i);train.set('Time',str(durations[i-1]))
  train.find('Button').set('Requirements','SA3TrialFlagshipLimit')
  train.find('Button').set('DefaultButtonFace',nm)
  train.find('Unit').set('value',k)
  rows.append(ET.tostring(train,encoding='utf8',xml_declaration=False))
  icon=val(ET.fromstring(block(bt,'CButton',face)),'Icon')
  # Two legacy wireframes are almost solid black on the command grid.
  # Use the carrier-family silhouette and the coloured Mimesis icon.
  if i in (6,7):
   icon={6:r'Assets\Textures\wireframe-terran-morros.dds',7:r'Assets\Textures\InfectionMimesis.dds'}[i]
   assert ar.read_file(icon)[:4]==b'DDS '
  icons.append(icon.replace('\\','/'))
  btns.append(('<CButton id="%s"><Icon value="%s"/><AlertIcon value="%s"/><TooltipImage value="%s"/></CButton>'%(nm,icon,icon,icon)).encode())
 ch[path('Button')]=append(bt,btns)
 ch[path('Abil')]=append(ab,[header+b'\r\n'.join(rows)+b'</CAbilTrain>'])
 effects=[('<CEffectDamage id="SA3%s"><Kind value="Spell"/><Amount value="%d"/><Death value="Blast"/><SearchFilters value="-;Player,Ally,Hidden,Invulnerable"/></CEffectDamage>'%(effect,n)).encode() for effect,n in [('Spore',60),('Acid',90),('Burst',300)]]
 ch[path('Effect')]=append(get(ch,ar,'Effect'),effects)
 return icons
def strings(ch,ar):
 s=ch.get(gs.encode()) or ar.read_file(gs)
 extra=[]
 for i,(key,n,tip) in enumerate(zip(keys,names,tips),1):
  label='SA3F%02d'%i
  extra.extend(['Button/Name/'+label+'=测试舰 · '+n,'Button/Tooltip/'+label+'='+tip])
  k='Unit/Name/'+key
  if i==1:extra.append(k+'='+n+'（<d ref="Unit,SA3ReplicatorOverlord,KillResource[Minerals]"/> / <d ref="Unit,SA3ReplicatorOverlord,KillResource[Vespene]"/>）')
  elif i in [2,6,7,9,10,11]:
   prefix=re.escape((k+'=').encode())
   s,ct=re.subn(br'(?m)^('+prefix+br')[^(\r\n<]+(?=\()',lambda m:m[1]+n.encode(),s)
   assert ct==1,(key,ct)
 assert b'Button/Name/SA3F01=' not in s
 ch[gs.encode()]=s.rstrip(b'\r\n')+b'\r\n'+('\r\n'.join(extra)+'\r\n').encode()
def apply(ch,ar,fit=True):
 init(ch,ar)
 if fit:
  from fleet import outfit
  outfit.apply(ch,ar)
 icons=yard(ch,ar)
 strings(ch,ar)
 for k,v in ch.items():
  if k.endswith(b'.xml'):ET.fromstring(v)
 return icons
if __name__=='__main__':
 ar=src();c={};icons=apply(c,ar,False);print(len(icons),[(k.decode().split('\\')[-1],len(v))for k,v in c.items()])
