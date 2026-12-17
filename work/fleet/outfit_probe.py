"""Offline-only one-level checks. No game launch, map writes or network IO.

audit(ar, ch) returns 15 JSON-serializable records for the release report.
probe(ar, ch) returns Galaxy source only. Run once on a live trial ship in
each isolated single-player match. The probe does not buy a research button.
"""
from xml.etree import ElementTree as ET

# Independently specified expectations. Every test reads the live unit's
# maximum life, never the current life or an unmodified catalog value.
CASES=(
    ('SA3ReplicatorOverlord','ZergALLLinearUpgrade8',150),
    ('BlackOpSMinotaurBattlecruiser','TerranALLLinearUpgrade6A',100),
    ('AdvancedScienceVessel','TerranDEArrmor',100),
    ('AdvProspectorVessel','TerranDEArrmor',35),
    ('ShadowMotherShips','ProtossNerArmorUpgrade',200),
    ('MayhemCarrier','TerranALLLinearUpgrade6A',100),
    ('InfectionMimesis','ZergALLLinearUpgrade6',275),
    ('PrimalBroodlord','ZergALLLinearUpgrade8',100),
    ('EbonyTerror','HybridALLLinearUpgrade6',100),
    ('Malignancy','TerranALLLinearUpgrade6A',75),
    ('Phantasm','ProtossALLLinearUpgrade6',100),
    ('Battleship','TerranIMArrmor',100),
    ('SPCHeavyBattlecruiser','TerranDEArrmor',100),
    ('InfestedMobileShipyard','ZergALLLinearUpgrade6',300),
    ('CommandCarrier','ProtossALLLinearUpgrade6',200),
)

def audit(ar,ch):
    def table(name):
        key=('Base.SC2Data\\GameData\\'+name+'Data.xml').encode()
        return {x.get('id'):x for x in ET.fromstring(ch.get(key) or ar.read_file(key)) if x.get('id')}
    units,abilities,upgrades=map(table,('Unit','Abil','Upgrade'))
    report=[]
    for i,(ship,upgrade,delta) in enumerate(CASES,1):
        hull=units[ship]
        mounted={x.get('Link')for x in hull.findall('AbilArray')}
        links={key+','+item.get('index','') for key in mounted if key in abilities
               for item in abilities[key].findall('InfoArray') if item.get('Upgrade')==upgrade}
        cards={x.get('CardId',''):x for x in hull.findall('CardLayouts')}
        reachable=set()
        todo=['']
        while todo:
            page=todo.pop()
            if page in reachable or page not in cards:continue
            reachable.add(page)
            for b in cards[page].findall('LayoutButtons'):
                dest=b.get('SubmenuCardId')
                sub=b.find('SubmenuCardId')
                if sub is not None:dest=sub.get('value')
                if dest:todo.append(dest)
        found=[(page,n.get('AbilCmd')) for page in sorted(reachable)
               for n in cards[page].findall('LayoutButtons') if n.get('AbilCmd') in links]
        if not found:raise ValueError(('No accessible research',ship,upgrade,links))
        ref='Unit,'+ship+',LifeMax'
        effects=[x for x in upgrades[upgrade].findall('EffectArray') if x.get('Reference')==ref]
        if len(effects)!=1 or effects[0].get('Operation','Add')!='Add' or float(effects[0].get('Value'))!=delta:
            raise ValueError(('Unexpected effect',ship,upgrade,ref,delta))
        report.append(dict(id=f'F{i:02d}',unit=ship,card=found[0][0],command=found[0][1],
                           upgrade=upgrade,property='LifeMax',expectedDelta=delta))
    return report

def probe(ar,ch):
    checked=audit(ar,ch)
    lines=['int sa3ResearchBefore=0;','int sa3ResearchAfter=0;',
           'string SA3_CheckResearch(int i){']
    for i,r in enumerate(checked,1):
        lines.append('    if(i==%d){return "%s";}'%(i,r['upgrade']))
    lines.extend(['    return "";','}','int SA3_CheckDelta(int i){'])
    for i,r in enumerate(checked,1):
        lines.append('    if(i==%d){return %d;}'%(i,r['expectedDelta']))
    lines.extend(['    return 0;','}'])
    return ('\n'+'\n'.join(lines)+'\n').encode('ascii')+br'''
bool SA3_TestLevel(int i,unit ship){
    string key=SA3_CheckResearch(i);
    int level;
    sa3ResearchBefore=0;
    sa3ResearchAfter=0;
    if(GameIsOnline() || !sa3SoloStart || key=="" || ship==null){return false;}
    if(!UnitIsAlive(ship) || UnitGetOwner(ship)!=1){return false;}
    level=TechTreeUpgradeCount(1,key,c_techCountCompleteOnly);
    sa3ResearchBefore=UnitGetPropertyInt(ship,c_unitPropLifeMax,true);
    TechTreeUpgradeAddLevel(1,key,1);
    Wait(0.5,c_timeGame);
    if(!UnitIsAlive(ship)){return false;}
    sa3ResearchAfter=UnitGetPropertyInt(ship,c_unitPropLifeMax,true);
    return TechTreeUpgradeCount(1,key,c_techCountCompleteOnly)==level+1 && sa3ResearchAfter-sa3ResearchBefore==SA3_CheckDelta(i);
}
'''
