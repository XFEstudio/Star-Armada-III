"""Economy of voted hulls. A rebuild and a first order use the same slot."""
from xml.etree import ElementTree as ET
from fleet.cards import patch_table,DRONE,UMO
from fleet.hulls import path,block,get,keys,gs

# Prefer a surviving train record. Missing records and the two old 5-second
# prototype entries are mapped to active ships of the same class.
TIME_SOURCES=(
    ('TrainHiveNestZergSwarm','HiveCerebro',40),
    ('TrainFlagshipDockTerranDominion','MinotaurBattlecruiser',20),
    ('TrainFlagshipDock','AdvancedScienceVessel',30),
    ('TrainHiveNest','AdvProspectorVessel',45),
    ('TrainQuantumGate','ShadowMotherShips',60),
    ('TrainHiveNest','MayhemCarrier',60),
    ('TrainHiveNestZergInfested','Abomination',40),
    ('TrainHiveNestZergSwarm','BroodlordArmada',25),
    ('TrainHiveNestZergHybrid','WraithArmada',20),
    ('TrainFlagshipDockTerranDominion','LiberatorAssault',25),
    ('TrainQuantumGateProtossTalDarim','EclipseCarrier',35),
    ('TrainFlagshipDock','Battleship',45),
    ('TrainQuantumGateSec','SPCHeavyBattlecruiser',30),
    ('TrainHiveNestZergInfested','InfestedMobileShipyard',70),
    ('TrainQuantumGateProtossPurifier','CommandCarrier',60),
    (UMO,DRONE,20),
)
PRICE=(400,250,300,250,400,400,400,250,300,250,300,350,300,400,400,150)
SCALE={'PlayerBountyNoob':-1,'PlayerBountyDeath':-1,
       'PlayerBountyKillStreakLevel':0.5,'PlayerBountyLevel':0.5}
RES=('Minerals','Vespene')

def times(ab):
    for name,ship,expected in TIME_SOURCES:
        a=ET.fromstring(block(ab,'CAbilTrain',name))
        [row]=[x for x in a.findall('InfoArray') if x.find(f"Unit[@value='{ship}']") is not None]
        assert int(row.get('Time'))==expected,(name,ship)
    return [t for _,_,t in TIME_SOURCES[:-1]]

def apply(ch,ar):
    units=get(ch,ar,'Unit')
    upgrades=get(ch,ar,'Upgrade')
    # Unlike the old unused secondary build card, rebuilding the carrier on
    # the live card must actually take 300 seconds. A post-order cooldown
    # alone would still let the first free rebuild finish after 60 seconds.
    def immortal(n):
        prefix='Abil,SA3TestYard,InfoArray[Train15].'
        for field,value in [('Resource[Custom]','0'),('Display[Custom]','0'),('Time','300')]:
            ET.SubElement(n,'EffectArray',Reference=prefix+field,Operation='Set',Value=value)
    upgrades=patch_table(upgrades,'CUpgrade','ProtossDCMAbilityQuantumCyberImmortality',immortal)
    # The purifier carrier shares both +200 progression and the +800
    # immortality bonus with the purifier mothership. Preserve the latter.
    def carrier(n):
        for k in RES:
            v=n.find(f"KillResource[@index='{k}']")
            assert v.get('value')=='1000'
            v.set('value',str(PRICE[14]))
    units=patch_table(units,'CUnit','CommandCarrier',carrier)
    ch[path('Unit')]=units
    targets={}
    for ship,price in zip(keys+[DRONE],PRICE,strict=True):
        n=ET.fromstring(block(units,'CUnit',ship))
        for res in RES:
            assert int(n.find(f"KillResource[@index='{res}']").get('value'))==price,ship
            targets[f'Unit,{ship},KillResource[{res}]']=price
    for upgrade,factor in SCALE.items():
        def reward(n):
            # Several prototype hulls have incomplete or mismatched links.
            # Remove only the relevant entries, then add one per resource.
            for e in n.findall('EffectArray'):
                if e.get('Reference') in targets:
                    n.remove(e)
            for ref,base in targets.items():
                ET.SubElement(n,'EffectArray',Reference=ref,Value=str(int(base*factor)))
        upgrades=patch_table(upgrades,'CUpgrade',upgrade,reward)
    def fast(n):
        sample=n.find("EffectArray[@Reference='Abil,TrainFlagshipDockTerranUmojan,InfoArray[Train3].Time']")
        assert sample.get('Operation')=='Set' and float(sample.get('Value'))==1
        for i in range(1,len(keys)+1):
            ref=f'Abil,SA3TestYard,InfoArray[Train{i}].Time'
            assert n.find(f"EffectArray[@Reference='{ref}']") is None
            ET.SubElement(n,'EffectArray',Reference=ref,Value=sample.get('Value'),Operation='Set')
    ch[path('Upgrade')]=patch_table(upgrades,'CUpgrade','TestCodeEnableTimeWarp',fast)
    # The shared purifier tooltip historically says double. The native
    # carrier bonus is a flat +800 for each resource, independent of streaks.
    def local(n):
        face=n.find(".//LayoutButtons[@AbilCmd='AbilityBuyPCC,Research5']")
        assert face.get('Face')=='ProtossQuantumCyberImmortality'
        face.set('Face','SA3ImmortalPCC')
    ch[path('Unit')]=patch_table(units,'CUnit','CommandCarrier',local)
    from fleet.hulls import append
    from fleet.cards import encode
    buttons=get(ch,ar,'Button')
    name='ProtossQuantumCyberImmortality'
    btn=ET.fromstring(block(buttons,'CButton',name))
    btn.set('id','SA3ImmortalPCC')
    if btn.find('Name') is None:
        ET.SubElement(btn,'Name',value='Button/Name/'+name)
    if btn.find('Tooltip') is not None:btn.remove(btn.find('Tooltip'))
    ET.SubElement(btn,'Tooltip',value='Button/Tooltip/SA3ImmortalPCC')
    ch[path('Button')]=append(buttons,[encode(btn)])
    ch[gs.encode()]+='Button/Tooltip/SA3ImmortalPCC=研究后，禁卫航母重建不消耗生命，建造时间改为 300 秒。自身击杀赏金额外增加 800 矿和 800 气。\r\n'.encode()
