"""Native faction cards. All three docks share the selection layout but not the commander page ID."""
from xml.etree import ElementTree as ET
from fleet.hulls import path, get, block, append, once, gs, keys, names

DOCKS = ('FlagshipDock', 'HiveNest', 'QuantumGate')
DRONE = 'AdvancedAssimillatorDrone'
UMO = 'TrainFlagshipDockTerranUmojan'
DRONE_FACE = 'BuildAdvancedAssimilatorDrone'
# Fleet order is also the index used by the registration and pilot scripts.
# Native command slots are (card, row, column, hotkey).
SLOTS = [
    (13, 0, 2, 'D'), (3, 2, 0, 'Z'), (4, 0, 2, 'R'), (13, 2, 1, 'X'),
    (10, 0, 3, 'R'), (12, 0, 4, 'T'), (12, 2, 3, 'X'), (12, 1, 4, 'B'),
    (7, 0, 2, 'G'), (2, 1, 4, 'G'), (7, 0, 3, 'T'), (2, 2, 3, 'C'),
    (3, 2, 1, 'X'), (12, 2, 1, 'K'), (11, 0, 2, 'A'),
]
PAGES = {2:'泰伦联邦',3:'黑色行动特战队',4:'尤摩扬护国军',7:'莫比斯基金会',
         10:'奈拉齐姆',11:'净化者',12:'虫群',13:'机械异虫'}

def encode(n):
    return ET.tostring(n,encoding='utf-8',xml_declaration=False)

def patch_table(buf, tag, key, edit):
    old=block(buf,tag,key)
    node=ET.fromstring(old)
    edit(node)
    return once(buf,old,encode(node))

def layout(dock):
    cards={int(c.get('CardId','1')):c for c in dock.findall('CardLayouts')}
    for face,cmd in [('BuildBlackOpsArtemis','TrainFlagshipDockTerranBlackOps,Train9'),
                     ('BuildMechaCorruptor2','TrainHiveNestZergInfested,Train3'),
                     ('BuildPurifierCommandCarrier','TrainQuantumGateProtossPurifier,Train8')]:
        [(c,b)]=[(c,b) for c in cards.values() for b in c if b.get('Face')==face]
        assert b.get('AbilCmd')==cmd
        c.remove(b)
    for i,(page,r,col,hotkey) in enumerate(SLOTS,1):
        group=cards[page]
        slot=dict(Row=str(r),Column=str(col))
        old=[b for b in group if all(b.get(k)==v for k,v in slot.items())]
        if i==6:
            # The swarm card has 14 active slots. Keep the decorative crest as
            # a fallback behind the carrier when testing is closed.
            [crest]=old
            assert crest.get('Type')=='Passive' and crest.get('Face')=='Zerg'
            group.remove(crest)
        else:
            assert not old,(page,slot,i)
        ET.SubElement(group,'LayoutButtons',Face=f'SA3F{i:02}',Type='AbilCmd',
                      AbilCmd=f'SA3TestYard,Train{i}',**slot)
        if i==6:group.append(crest)
    [aad]=[b for b in cards[4] if b.get("Face")==DRONE_FACE]
    assert aad.get('AbilCmd')==UMO+',Train3' and aad.get('Row')=='2' and aad.get('Column')=='0'

def requirements(ch,ar):
    rn=get(ch,ar,'RequirementNode')
    rq=get(ch,ar,'Requirement')
    lock=ET.fromstring(block(rq,'CRequirement','FLAGSHIPLOCKAAD'))
    use=lock.find("NodeArray[@index='Use']").get('Link')
    nodes=[]
    def node(t,k,**attrs):
        el=ET.Element('CRequirement'+t,id=k)
        if t=='CountUpgrade':
            ET.SubElement(el,'Flags',index='TechTreeCheat',value='0')
            ET.SubElement(el,'Count',Link=attrs['upgrade'],State='QueuedOrBetter')
        elif t=='Not':
            ET.SubElement(el,'OperandArray',index='0',value=attrs['links'][0])
        else:
            for link in attrs['links']:ET.SubElement(el,'OperandArray',value=link)
        nodes.append(encode(el))
    node('CountUpgrade','SA3HasFlagship',upgrade='FlagshipSelected')
    node('CountUpgrade','SA3OwnTrial',upgrade='LOCKFLAGSHIPSA3Trial')
    node('Not','SA3Unselected',links=['SA3HasFlagship'])
    node('Or','SA3TrialOwner',links=['SA3Unselected','SA3OwnTrial'])
    node('And','SA3TrialReady',links=['SA3TrialFree','SA3TrialOwner'])
    node('And','SA3AADFirst',links=['SA3TrialFree','SA3Unselected'])
    # The stock random commander can already award an AAD. Preserve its
    # original reconstruction lock and the assimilation / evac-beacon guards.
    node('Or','SA3AADAccess',links=['SA3TrialEnabled','CountUpgradeLOCKFLAGSHIPAADQueuedOrBetter'])
    node('And','SA3AADRebuild',links=['SA3AADAccess',use])
    ch[path('RequirementNode')]=append(rn,nodes)
    def gate(n,show,condition):
        for v in n.findall('NodeArray'):n.remove(v)
        ET.SubElement(n,'NodeArray',index='Show',Link=show)
        ET.SubElement(n,'NodeArray',index='Use',Link=condition)
    rq=patch_table(rq,'CRequirement','FLAGSHIPLOCKAAD',lambda n:gate(n,'SA3AADAccess','SA3AADRebuild'))
    rq=patch_table(rq,'CRequirement','SA3TrialFlagshipLimit',lambda n:gate(n,'SA3TrialReady','SA3TrialReady'))
    first=ET.Element('CRequirement',id='SA3AADLimit')
    gate(first,'SA3AADFirst','SA3AADFirst')
    ch[path('Requirement')]=append(rq,[encode(first)])
    ab=get(ch,ar,'Abil')
    def drone(n):
        [face]=[v.find('Button') for v in n.findall('InfoArray') if v.find('Unit') is not None
                and v.find('Unit').get('value')==DRONE]
        assert face.get('DefaultButtonFace')==DRONE_FACE
        face.set('Requirements','SA3AADLimit')
    for k in (UMO,'TrainFlagshipDock'):ab=patch_table(ab,'CAbilTrain',k,drone)
    ch[path('Abil')]=ab
    def cancel(n):
        [e]=[e for e in n if e.get('Reference')==f'Abil,{UMO},InfoArray[Train3].Button.Requirements']
        assert e.get('Value')=='FlagshipBuildLimit'
        e.set('Value','SA3AADLimit')
    ch[path('Upgrade')]=patch_table(get(ch,ar,'Upgrade'),'CUpgrade','BlockCancelDupSelectAAD',cancel)

# Use native permanent buffs so the regular sensor upgrades and vision
# suppressors affect the hull. Do not change any detector abilities.
SIGHT = {2:'TerranVisionMedium', 3:'TerranVisionLarge', 5:'ProtossVisionMassive',
         6:'TerranVisionMassive', 7:'TerranVisionLarge', 8:'ZergVisionMassive',
         9:'ProtossVisionMassive', 10:'TerranVisionMedium', 11:'ProtossVisionLarge',
         12:'TerranVisionLarge', 13:'TerranVisionLarge'}

def sight(ch,ar,units):
    from decimal import Decimal
    buffs=ET.fromstring(get(ch,ar,'Behavior'))
    for i,link in SIGHT.items():
        old='TowerVision' if i in (3,5,6) else 'FlagshipVision'
        buff=buffs.find(f"*[@id='{link}']")
        assert buff.find("BehaviorFlags[@index='Permanent']").get('value')=='1'
        def change(n):
            [b]=n.findall(f"BehaviorArray[@Link='{old}']")
            b.set('Link',link)
            if old=='TowerVision':
                # The tower buff lacked the native ship's energy regeneration.
                regen=n.find('EnergyRegenRate')
                extra=buff.find("Modification/VitalRegenArray[@index='Energy']")
                regen.set('value',str(Decimal(regen.get('value'))-Decimal(extra.get('value'))))
        units=patch_table(units,'CUnit',keys[i-1],change)
    def shipyard_sensor(n):
        [ref]=n.findall("EffectArray[@Reference='Effect,FlagshipVisionEffect,RevealRadius']")
        key='Effect,TerranVisionMassiveEffect,RevealRadius'
        assert n.find(f"EffectArray[@Reference='{key}']") is None
        ET.SubElement(n,'EffectArray',Reference=key,Value=ref.get('Value'))
    ch[path('Upgrade')]=patch_table(get(ch,ar,'Upgrade'),'CUpgrade',
                                    'TerranALLExponetionalUpgrade3A2',shipyard_sensor)
    return units

def apply(ch,ar):
    requirements(ch,ar)
    units=get(ch,ar,'Unit')
    for k in DOCKS:units=patch_table(units,'CUnit',k,layout)
    ch[path('Unit')]=sight(ch,ar,units)
    buttons=get(ch,ar,'Button')
    for i,(_,_,_,key) in enumerate(SLOTS,1):
        buttons=patch_table(buttons,'CButton',f'SA3F{i:02}',lambda n:ET.SubElement(n,'Hotkey',value=key))
    # Existing secondary H/D bindings collided with the first ship on each card.
    for face,key in [('BuildADVLiberator','V'),('BuildAbomination','A')]:
        buttons=patch_table(buttons,'CButton',face,lambda n:n.find('Hotkey').set('value',key))
    ch[path('Button')]=buttons
    s=ch[gs.encode()]
    s=once(s,('Button/Name/'+DRONE_FACE+'=建造先进同化无人机').encode(),
             ('Button/Name/'+DRONE_FACE+'=测试舰 · 先进同化无人机').encode())
    ch[gs.encode()]=s
