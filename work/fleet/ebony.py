"""Bind the trial hybrid's native movement, resurrection and weapon upgrades."""
from copy import deepcopy
from xml.etree import ElementTree as ET
from fleet.cards import patch_table, encode
from fleet.hulls import get, path, block, append, gs, once

# Personalize only this pilot's buttons. Most are shared by regular hybrids.
HINTS={
    'EnterMicroWarpPulseAbilityA':'先移动，脱战 10 秒且生命高于 15% 时按 D 开启，X 退出。初始冷却 60 秒。',
    'HybridMicroWarpPulseUpgHNGM':'每级基础移速 +0.01，折跃额外移速 +0.0507，每秒额外消耗 0.75 能量。',
    'HybridXenoFleshAugmentationHWRH':'每级生命上限 +100，护甲 +2，能量上限 +25。',
    'HybridMetamorphosisExpoUpgHNEM':'每级生命、护盾和能量每秒各额外恢复 20。',
    'HybridPsiForceAmplificationExpoUpg':'每级能量上限 +1000，护盾上限 +2250，护盾护甲 +5，同化力场护甲增幅 +11%。',
    'HybridPsiReceptorsUpg':'增加武器和技能射程。每级视野半径 +0.25。',
    'HybridDarkSummonsHNEM':'解锁凶灵护卫，最多 4 个。按 E 进入功能页查看召唤。',
    'HybridGreaterTelekineticMove':'主面板按 G 选择中立小行星。引导后选中小行星手动移动。初始冷却 300 秒。',
    'HybridDamageAbsorptionFieldPassive':'移动中持续战斗，生命高于一半且能量至少一半时，每 10 秒叠加一层护盾护甲，最多 3 层。每层耗能，护甲加成可升级。',
    'HybridSightofAmon':'按 N 指定地点，准备 5 秒后照亮目标区域。施放消耗 5000 能量。',
    'HybridTheEndActive':'离开基地的终极技能限制区后按 R。消耗 5000 护盾和 5000 能量，初始冷却 900 秒。技能结束时自身死亡。',
    'SA3CmdHybridVoidTearActive':'先解锁重型灵能冲击和黑暗召唤。主面板按 T 指定地点，准备 10 秒后召唤裂隙。初始冷却 300 秒。',
}

def weapon(ch,ar):
    # Keep the short-range weapon's three pulses, firing arc, splash, drain
    # and recharge unchanged. Scale damage only, including later upgrades.
    effects=get(ch,ar,'Effect')
    extra=[]
    damage=['PsiDrainStreamDamage','PsiDrainStreamDamageB','PsiDrainStreamDamageDisplay']
    for key in damage+['PsiDrainStreamSet']:
        tag='CEffectDamage' if key in damage else 'CEffectCreatePersistent'
        n=ET.fromstring(block(effects,tag,key))
        n.set('id','SA3'+key)
        for f in n:
            if f.tag in ['Amount','ShieldBonus']:
                f.set('value',str(1.5*float(f.get('value'))))
            elif f.tag=='PeriodicEffectArray' and f.get('value') in damage:
                f.set('value','SA3'+f.get('value'))
        extra.append(encode(n))
    effects=patch_table(effects,'CEffectCreatePersistent','PsiDrainStreamSetHWRH',
        lambda n:n.find("PeriodicEffectArray[@value='PsiDrainStreamSet']").set('value','SA3StreamSwitch'))
    extra.append(b'<CEffectSwitch id="SA3StreamSwitch"><CaseArray Validator="SA3Electrivore" Effect="SA3PsiDrainStreamSet"/><CaseDefault value="PsiDrainStreamSet"/></CEffectSwitch>')
    ch[path('Effect')]=append(effects,extra)
    ch[path('RequirementNode')]=append(get(ch,ar,'RequirementNode'),[
        b'<CRequirementCountUpgrade id="SA3HasElectrivore"><Count Link="HybridALLAbilityElectrivore" State="CompleteOnly"/></CRequirementCountUpgrade>',
        b'<CRequirementAnd id="SA3Electrivore"><OperandArray value="SA3EbonyPilot"/><OperandArray value="SA3HasElectrivore"/></CRequirementAnd>'])
    ch[path('Requirement')]=append(get(ch,ar,'Requirement'),[
        b'<CRequirement id="SA3Electrivore"><NodeArray index="Use" Link="SA3Electrivore"/></CRequirement>'])
    ch[path('Validator')]=append(get(ch,ar,'Validator'),[
        b'<CValidatorPlayerRequirement id="SA3Electrivore"><ResultNoPlayer value="Error"/><Find value="1"/><Value value="SA3Electrivore"/></CValidatorPlayerRequirement>'])
    def linear(n):
        for e in n.findall('EffectArray'):
            ref=e.get('Reference','').split(',')
            if len(ref)!=3 or ref[0]!='Effect' or ref[1] not in damage:continue
            ref[1]='SA3'+ref[1]
            ET.SubElement(n,'EffectArray',Reference=','.join(ref),Value=str(float(e.get('Value'))*1.5))
    def power(n):
        for field,value in [('Cost.Vital[Energy]','450'),('DisplayEffect','SA3PsiDrainStreamDamageDisplay')]:
            ET.SubElement(n,'EffectArray',Operation='Set',Reference='Weapon,PsiDrainStreamHWRH,'+field,Value=value)
    upgrades=get(ch,ar,'Upgrade')
    for k in ['ZergALLLinearUpgrade2','HybridALLLinearUpgrade2','CreepMobWeaponLevel']:
        upgrades=patch_table(upgrades,'CUpgrade',k,linear)
    ch[path('Upgrade')]=patch_table(upgrades,'CUpgrade','HybridALLAbilityElectrivore',power)

def apply(ch,ar):
    units=get(ch,ar,'Unit')
    source=ET.fromstring(block(units,'CUnit','WraithArmada'))
    def fit(ship):
        main=ship.find('CardLayouts')
        tech=ship.find("CardLayouts[@CardId='0002']")
        ship.remove(ship.find("BehaviorArray[@Link='MicroWarpPulseBaseA']"))
        ET.SubElement(ship,'AbilArray',Link='MicroWarpPulseA')
        move=main.find("LayoutButtons[@AbilCmd='move,Move']")
        main.remove(move)
        assert tech.find("LayoutButtons[@Row='1'][@Column='4']") is None
        move.set('Column','4')
        tech.append(move)
        main.remove(main.find("LayoutButtons[@AbilCmd='move,HoldPos']"))
        for cmd in ['move,HoldPos','MicroWarpPulseA,On','MicroWarpPulseA,Off']:
            main.append(deepcopy(source.find(f"CardLayouts/LayoutButtons[@AbilCmd='{cmd}']")))
    ch[path('Unit')]=patch_table(units,'CUnit','EbonyTerror',fit)
    # The regular Wraith and the trial ship share the rift and its bounty
    # scaling. Change the resulting hull only for the registered trial pilot.
    icon=ET.fromstring(block(get(ch,ar,'Button'),'CButton','SA3F09')).find('Icon').get('value')
    upgrade=ET.Element('CUpgrade',id='SA3EbonyRift')
    ET.SubElement(upgrade,'Flags',index='TechTreeCheat',value='0')
    ET.SubElement(upgrade,'MaxLevel',value='1')
    # The stack is gated by the bought passive. At rank zero the stock
    # stack would drain energy but provide zero flat shield armor.
    ET.SubElement(upgrade,'EffectArray',Reference='Behavior,DamageAssimilationFieldDisplay,Modification.ShieldArmorBonus',Value='1')
    hints=[]
    for i,(face,tip) in enumerate(HINTS.items()):
        key='Button/Tooltip/Eb9'+str(i)
        hints.append(key+'='+tip)
        ET.SubElement(upgrade,'EffectArray',Operation='Set',Reference=f'Button,{face},Tooltip',Value=key)
    for face in ['HybridDamageAbsorptionFieldPassive','HybridDamageAbsorptionFieldUpg']:
        ET.SubElement(upgrade,'EffectArray',Operation='Set',Reference=f'Button,{face},Name',Value='Button/Name/SA3Field09')
    for field,value in [('Weapon,PsiDrainStreamHWRH,DisplayAttackCount','3'),
                        ('Button,ResurrectWraith,Name','Button/Name/SA3Revive09'),
                        ('Button,ResurrectWraith,Tooltip','Button/Tooltip/SA3Revive09'),
                        ('Button,ResurrectWraith,Icon',icon)]:
        ET.SubElement(upgrade,'EffectArray',Operation='Set',Reference=field,Value=value)
    ch[path('Upgrade')]=append(get(ch,ar,'Upgrade'),[encode(upgrade)])
    # Some unit-link fields cannot be changed by a running upgrade. Resolve
    # the spawn at cast time, leaving the normal effect as the default.
    ch[path('RequirementNode')]=append(get(ch,ar,'RequirementNode'),[
        b'<CRequirementCountUpgrade id="SA3EbonyPilot"><Flags index="TechTreeCheat" value="0"/><Count Link="SA3EbonyRift" State="CompleteOnly"/></CRequirementCountUpgrade>'])
    ch[path('Requirement')]=append(get(ch,ar,'Requirement'),[
        b'<CRequirement id="SA3EbonyPilot"><NodeArray index="Use" Link="SA3EbonyPilot"/></CRequirement>'])
    ch[path('Validator')]=append(get(ch,ar,'Validator'),[
        b'<CValidatorPlayerRequirement id="SA3EbonyPilot"><ResultNoPlayer value="Error"/><Find value="1"/><Value value="SA3EbonyPilot"/></CValidatorPlayerRequirement>'])
    effects=get(ch,ar,'Effect')
    spawn=ET.fromstring(block(effects,'CEffectCreateUnit','SpawnResurrectHWRH'))
    spawn.set('id','SA3Revive09')
    spawn.find('SpawnUnit').set('value','EbonyTerror')
    effects=patch_table(effects,'CEffectSet','SpawnResurrectHWRHSpawnSet',
        lambda n:n.find("EffectArray[@value='SpawnResurrectHWRH']").set('value','SA3ReviveSwitch'))
    ch[path('Effect')]=append(effects,[encode(spawn),
        b'<CEffectSwitch id="SA3ReviveSwitch"><CaseArray Validator="SA3EbonyPilot" Effect="SA3Revive09"/><CaseDefault value="SpawnResurrectHWRH"/></CEffectSwitch>'])
    def field(n):
        mod=n.find('Modification')
        for link in ['SA3Buy09','SA3Radar09','ExponentialUpgradesHWRH','LinearUpgradesAHWRH','LinearUpgradesBHWRH']:
            ET.SubElement(mod,'AbilLinkEnableArray',value=link)
    ch[path('Behavior')]=patch_table(get(ch,ar,'Behavior'),'CBehaviorBuff','SadisticTranscendence',field)
    weapon(ch,ar)
    ch[gs.encode()]=once(ch[gs.encode()],'使用重型灵能冲击、埃蒙之视和虚空裂隙限制敌方行动。'.encode(),
        '移动中按 D 微型折跃，X 退出。高耗能技能先在 E → E 中升级灵能放大。'.encode())
    ch[gs.encode()]+= ('\r\n'.join(hints)+'\r\n').encode()+(
        'Button/Name/SA3Field09=混合体 伤害同化力场\r\n'
        'Button/Name/SA3Revive09=复活黯黑恐惧\r\n'
        'Button/Tooltip/SA3Revive09=消耗资源和一次复活机会，在裂隙处复活黯黑恐惧。\r\n'
    ).encode()
