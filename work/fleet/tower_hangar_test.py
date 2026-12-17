"""Offline test of both native tower hangars on BattleG.

Build: python work/fleet/tower_hangar_test.py
Play:  python work/fleet/play.py HangarG2 560 592 960 1104 1152 1232
Check: python work/fleet/tower_hangar_test.py --verify
Use the normal fleet PYTHONPATH and default Terran vote. Test-only bank and
script. Both rounds use new bases, since ConjoinedTOWER joins the fate of a
base and its weapon. No direct creation of either child, magazine commands
or time edits. The earlier HangarG test map and bank are left untouched.
"""

from pathlib import Path
import sys
from xml.etree import ElementTree as ET


BODY = br'''
bank SA3_HBank;
unit[2] SA3_HBase;
point[2] SA3_HSite;
unit[2] SA3_HFirst;
unit SA3_HCaster;
unit SA3_HTarget;
int SA3_HImpacts;
int SA3_HOwner;
string[2] SA3_HBody;
string[2] SA3_HAbil;
void SA3_HLog(string key,int value){
    BankValueSetFromInt(SA3_HBank,"Hangar",key,value);
}
unit SA3_HSpawn(string kind,int owner,fixed x){
    return UnitGroupUnit(UnitCreate(1,kind,c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,owner,Point(x,186.0),0.0),1);
}
void SA3_HInit(int i,string kind,string child,string abil,fixed x,string tag){
    SA3_HBody[i]=child;
    SA3_HAbil[i]=abil;
    SA3_HBase[i]=SA3_HSpawn(kind,SA3_HOwner,x);
    SA3_HSite[i]=UnitGetPosition(SA3_HBase[i]);
    SA3_HLog(tag+"Holder",UnitGetTag(SA3_HBase[i]));
}
unit SA3_HFind(int i){
    unitgroup g=UnitGroup(SA3_HBody[i],SA3_HOwner,RegionCircle(SA3_HSite[i],5.0),UnitFilter(0,0,0,0),0);
    unit u;
    int j;
    for(j=1;j<=UnitGroupCount(g,c_unitCountAll);j+=1){
        u=UnitGroupUnit(g,j);
        if(UnitIsAlive(u)){return u;}
    }
    return null;
}
void SA3_HAfter(int i,string tag){
    if(SA3_HBase[i]!=null && UnitIsAlive(SA3_HBase[i])){SA3_HLog(tag+"HolderAlive",1);}
    else{SA3_HLog(tag+"HolderAlive",0);}
    if(SA3_HFind(i)!=null){SA3_HLog(tag+"ChildAlive",1);}
    else{SA3_HLog(tag+"ChildAlive",0);}
}
bool SA3_HDamage(bool tc,bool run){
    if(run && SA3_HTarget!=null && EventUnit()==SA3_HTarget && EventUnitDamageSourcePlayer()==1 && EventUnitDamageAmount()>0.0){
        SA3_HImpacts+=1;
    }
    return true;
}
void SA3_HShot(int i,string tag,bool first){
    unit body=SA3_HFind(i);
    int j;
    int slots=0;
    SA3_HLog(tag+"Magazine",UnitMagazineCount(SA3_HBase[i],SA3_HAbil[i]));
    SA3_HLog(tag+"Used",SA3_TowerUsed);
    if(SA3_TowerGlobal){SA3_HLog(tag+"Global",1);}
    if(body==null){SA3_HLog(tag+"Body",0);return;}
    SA3_HLog(tag+"Body",UnitGetTag(body));
    if(UnitGetMagazine(body)==SA3_HBase[i]){SA3_HLog(tag+"Attached",1);}
    for(j=0;j<SA3_TowerUsed;j+=1){
        if(SA3_TowerSlots[j]==body){slots+=1;SA3_HLog(tag+"Slot",j);}
    }
    SA3_HLog(tag+"Slots",slots);
    SA3_HLog(tag+"Prior",SA3_TowerRecent(body,16));
    SA3_HTarget=body;
    SA3_HImpacts=0;
    UnitCreateEffectUnit(SA3_HCaster,"SA3Burst",body);
    Wait(0.0625,c_timeGame);
    SA3_HLog(tag+"Impacts",SA3_HImpacts);
    SA3_HLog(tag+"Source",FixedToInt(UnitGetCustomValue(body,6)));
    SA3_HLog(tag+"Recent",SA3_TowerRecent(body,16));
    SA3_HTarget=null;
    if(first){SA3_HFirst[i]=body;UnitKill(body);}
    else if(SA3_HFirst[i]==body){SA3_HLog(tag+"Same",1);}
}
bool SA3_HRun(bool tc,bool run){
    if(!run || GameIsOnline() || !sa3SoloStart){return true;}
    SA3_HBank=InputManager[1].l1lIlIlI;
    SA3_HOwner=14;
    if(PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.I11111ll[2],1)){SA3_HOwner=13;}
    SA3_HLog("owner",SA3_HOwner);
    TriggerAddEventUnitDamaged(TriggerCreate("SA3_HDamage"),null,c_unitDamageTypeAny,c_unitDamageEither,null);
    SA3_HCaster=SA3_HSpawn("ResourceContainerProtoss",1,39.0);
    SA3_HInit(0,"NullSpaceBeamPlatformBase","NullSpaceBeamPlatform","TowerHangarAProtoss",76.0,"Beam1");
    SA3_HInit(1,"VoidThrasherBASE","VoidThrasherArmada","TowerHangarAZerg",108.0,"Void1");
    Wait(1.0,c_timeGame);
    SA3_HShot(0,"Beam1",true);
    SA3_HShot(1,"Void1",true);
    Wait(1.0,c_timeGame);
    SA3_HAfter(0,"BeamAfter1");
    SA3_HAfter(1,"VoidAfter1");
    BankSave(SA3_HBank);
    Wait(34.0,c_timeGame);
    SA3_HAfter(0,"BeamAfter35");
    SA3_HAfter(1,"VoidAfter35");
    SA3_HInit(0,"NullSpaceBeamPlatformBase","NullSpaceBeamPlatform","TowerHangarAProtoss",86.0,"Beam2");
    SA3_HInit(1,"VoidThrasherBASE","VoidThrasherArmada","TowerHangarAZerg",118.0,"Void2");
    Wait(1.0,c_timeGame);
    SA3_HShot(0,"Beam2",false);
    SA3_HShot(1,"Void2",false);
    SA3_HLog("done",1);
    BankSave(SA3_HBank);
    return true;
}
'''


def create():
    from fleet.base import folder, dst, code, probe, laboratory, mpyq
    ar = mpyq.MPQArchive(str(folder / 'BattleG' / dst))
    script = ar.read_file(code)
    assert b'SA3_AttachTower(sa3Created);' in script
    laboratory('HangarG2', probe(script, BODY, 34, 'SA3_HRun'), ar)


def verify():
    bank = Path.home() / 'Documents/StarCraft II/Banks/SA3FleetHangarG2.SC2Bank'
    values = {key.get('name'): int(key.find('Value').get('int'))
              for key in ET.parse(bank).findall('.//Section[@name="Hangar"]/Key')}
    print(dict(sorted(values.items())))
    assert values['done'] == 1
    for kind in ('Beam', 'Void'):
        for index in ('1', '2'):
            tag = kind + index
            assert values[tag+'Body'] and values[tag+'Slots'] == 1
            assert values[tag+'Magazine'] == values[tag+'Attached'] == 1
            assert not values.get(tag+'Global') and not values.get(tag+'Same')
            assert values[tag+'Impacts'] > 0 and values[tag+'Prior'] == 16
            assert values[tag+'Source'] == values['owner'] * 16 + 1
            assert values[tag+'Recent'] == 1
        assert values[kind+'1Body'] != values[kind+'2Body']
        assert values[kind+'1Holder'] != values[kind+'2Holder']
        assert values[kind+'After35HolderAlive'] == values[kind+'After35ChildAlive'] == 0
    first = {values[kind+'1Slot'] for kind in ('Beam', 'Void')}
    second = {values[kind+'2Slot'] for kind in ('Beam', 'Void')}
    assert len(first) == 2 and first == second
    print('PASS: both original holders died and two new magazine bodies reused both listener slots')


if __name__ == '__main__':
    verify() if '--verify' in sys.argv else create()
