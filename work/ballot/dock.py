from ballot.base import *
from ballot import combat,datafix
ar=src()
s=br'''
bank sa3Proof;
void sa3Lab(string key,int val){
    BankValueSetFromInt(sa3Proof,"check",key,val);
    BankSave(sa3Proof);
}
int sa3Toggle(unit dock,int cmd){
    int bits=0;
    if(UnitAbilityExists(dock,"FightlaucherDisable")) {bits+=1;}
    if(UnitIssueOrder(dock,Order(AbilityCommand("FightlaucherDisable",cmd)),c_orderQueueReplace)) {bits+=2;}
    return bits;
}
bool SA3_BallotTest(bool c,bool a){
    unit old;
    unit dock;
    sa3Proof=InputManager[1].l1lIlIlI;
    old=UnitGroupUnit(UnitCreate(1,"MobileShipyard",c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,1,Point(56,208),0.0),1);
    dock=UnitGroupUnit(UnitCreate(1,"InfestedMobileShipyard",c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,1,Point(44,202),0.0),1);
    Wait(1.0,c_timeGame);
    sa3Lab("regularOn",sa3Toggle(old,0));
    sa3Lab("infestedOn",sa3Toggle(dock,0));
    Wait(2.0,c_timeGame);
    sa3Lab("regularStop",UnitBehaviorCount(old,"FightLauncherDisable"));
    sa3Lab("infestedStop",UnitBehaviorCount(dock,"FightLauncherDisable"));
    sa3Lab("regularOff",sa3Toggle(old,1));
    sa3Lab("infestedOff",sa3Toggle(dock,1));
    Wait(2.0,c_timeGame);
    sa3Lab("regularResume",UnitBehaviorCount(old,"FightLauncherDisable"));
    sa3Lab("infestedResume",UnitBehaviorCount(dock,"FightLauncherDisable"));
    return true;
}
'''
laboratory(sys.argv[1],probe(combat.apply(ar.read_file(code)),s,32),ar,datafix.apply(ar))
