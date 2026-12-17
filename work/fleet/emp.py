"""S017. Keep the original StarBase equipment, timers, radius and target classes."""
from fleet.hulls import path,block,once,append,gs,get
import re
from xml.etree import ElementTree as ET
def apply(ch,ar):
 def replace(k,kind,id,before,after):
  data=get(ch,ar,k);old=block(data,kind,id)
  ch[path(k)]=once(data,old,once(old,before,after))
 # Drain energy with an actual cost each second. The previous passive
 # regen modifier was suppressed along with positive regeneration.
 replace('Behavior','CBehaviorBuff','ElectroMagneticResonanceFieldActiveBehavior',
         b'<VitalRegenArray index="Energy" value="-50"/>',b'')
 replace('Effect','CEffectSet','ActiveElectroMagneticResonanceFieldBaseEffect',
         b'</CEffectSet>',b'<EffectArray value="SA3EmpDrain"/></CEffectSet>')
 ch[path('Effect')]=append(get(ch,ar,'Effect'),[b'<CEffectModifyUnit id="SA3EmpDrain"><ImpactUnit Value="Source"/><VitalArray index="Energy"><Change value="-50"/></VitalArray></CEffectModifyUnit>'])
 replace('Behavior','CBehaviorBuff','ElectroMagneticResonanceFieldActiveBehavior',
         b'<StateFlags index="SuppressEnergyRegen" value="1"/>',b'')
 replace('Behavior','CBehaviorBuff','ElectroMagneticResonanceFieldActiveBehavior',
         b'<InfoFlags index="Hidden" value="1"/>',br'<InfoIcon value="Assets\Textures\tip_empscrambler.dds"/><DisplayDuration index="Self" value="1"/><DisplayDuration index="Ally" value="1"/>')
 # Create a dedicated Off control without relabelling the Psi Destroyer.
 module='ElectroMagneticResonanceFieldEmitterModule'
 for k,kind,id in [('Unit','CUnit',module),('Abil','CAbilBehavior','ElectroMagneticFieldSwitch')]:
  replace(k,kind,id,b'"PsiDestroyerSwitchOFF"',b'"SA3EmpOff"')
 btn=get(ch,ar,'Button')
 ch[path('Button')]=append(btn,[br'<CButton id="SA3EmpOff"><Icon value="Assets\Textures\tip_empscrambler.dds"/></CButton>'])
 table=ch[gs.encode()]
 entries={
 'Unit/Name/'+module:'EMP 新星发射器',
 'Button/Name/BuildEMPNovaEmitterModule':'建造 EMP 新星发射器（防御建筑）',
 'Button/Tooltip/BuildEMPNovaEmitterModule':'为 15 范围内的盟军主基地接通电磁共振场。建成后需等待 180 秒，在发射器上手动开启。',
 'Button/Name/ElectroMagneticResonanceFieldSwitchON':'开启 EMP 共振场',
 'Button/Tooltip/ElectroMagneticResonanceFieldSwitchON':'每秒有 33% 概率干扰主基地周围 60 范围内的敌方机械、机器人及部分导弹，持续削弱移速、射程、盾甲与能量回复。<n/>发射器每秒消耗 50 能量，最多开启 45 秒。与灵能毁灭场互斥。',
 'Button/Name/SA3EmpOff':'关闭 EMP 共振场',
 'Button/Tooltip/SA3EmpOff':'停止向主基地供能。已生效的干扰会在短时间内消退。',
 'Behavior/Name/ElectroMagneticResonanceFieldActiveBehavior':'EMP 共振场已开启',
 'Behavior/Tooltip/ElectroMagneticResonanceFieldActiveBehavior':'正在向附近的盟军主基地供能。每秒消耗 50 能量，能量不足时自动关闭。',
 'Behavior/Name/ElectroMagneticFieldGeneratorMechanicalImp':'电磁干扰（机械）',
 'Behavior/Name/ElectroMagneticFieldGeneratorRoboticImp':'电磁干扰（机器人）',
 'Behavior/Tooltip/ElectroMagneticFieldGeneratorMechanicalImp':'移动速度降低 20%，射程、侦测、盾甲与能量回复受到压制。',
 'Behavior/Tooltip/ElectroMagneticFieldGeneratorRoboticImp':'移动速度降低 10%，射程、侦测、盾甲与能量回复受到压制。'}
 for k,v in entries.items():
  key=(k+'=').encode();line=key+v.encode()
  if key in table:
   table,n=re.subn(br'(?m)^'+re.escape(key)+br'[^\r\n]*',lambda m:line,table)
   assert n==1,k
  else:table=table.rstrip(b'\r\n')+b'\r\n'+line+b'\r\n'
 ch[gs.encode()]=table
 for k in ['Behavior','Button','Abil','Unit']:ET.fromstring(ch[path(k)])
