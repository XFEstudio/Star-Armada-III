from ballot.base import *
from ballot import combat,datafix
import re
ar=src()
s=br'''
bool SA3_BallotTest(bool c,bool a){
    unit old;
    unit dock;
    old=UnitGroupUnit(UnitCreate(1,"MobileShipyard",c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,1,Point(56,208),0.0),1);
    dock=UnitGroupUnit(UnitCreate(1,"InfestedMobileShipyard",c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,1,Point(44,202),0.0),1);
    Wait(1.0,c_timeGame);
    UnitClearSelection(1);
    UnitSelect(old,1,true);
    Wait(6.0,c_timeGame);
    UnitClearSelection(1);
    UnitSelect(dock,1,true);
    Wait(6.0,c_timeGame);
    UnitBehaviorAdd(dock,"FleetEngineeringMode",dock,1);
    return true;
}
'''
fn=br'Base.SC2Data\GameData\UnitData.xml'
u=ar.read_file(fn)
for name in [b'MobileShipyard',b'InfestedMobileShipyard']:
 v=re.search(b'<CUnit id="'+name+b'"[^>]*>.*?</CUnit>',u,re.S)[0]
 rows=re.search(b'<CardLayouts CardId="0008">(.*?)</CardLayouts>',v,re.S)[1]
 assert rows.count(b'FightlaucherDisable')==2
 after=re.sub(b'<CardLayouts>.*?</CardLayouts>',b'<CardLayouts>'+rows+b'</CardLayouts>',v,count=1,flags=re.S)
 u=once(u,v,after)
laboratory(sys.argv[1],probe(combat.apply(ar.read_file(code)),s,32),ar,{fn:u,**datafix.apply(ar)})
