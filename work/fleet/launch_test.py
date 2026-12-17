"""Isolated real F06 training, launcher switch and a nearby enemy target."""
from fleet.integrate import *
s=br'''
bank sa3Proof;
void rec(string k,int n){BankValueSetFromInt(sa3Proof,"Test",k,n);BankSave(sa3Proof);}
bool SA3_BallotTest(bool tc,bool run){
    unit ship;
    unit enemy;
    int i;
    int j;
    int n;
    int peak=0;
    if(!run || GameIsOnline()){return true;}
    sa3Proof=InputManager[1].l1lIlIlI;
    if(!SA3_TrialOrder(1,6)){return false;}
    Wait(61.0,c_timeGame);
    ship=SA3_TrialHull[1];
    if(ship==null || !UnitIsAlive(ship)){return false;}
    rec("stock",UnitMagazineCount(ship,"HeavyAssaultCarrierHangarA"));
    UnitSetPosition(ship,Point(90,178),false);
    enemy=UnitGroupUnit(UnitCreate(1,"AdvancedScienceVessel",c_unitCreateIgnoreBirth | c_unitCreateIgnorePlacement,14,Point(98,178),0.0),1);
    UnitSetState(enemy,c_unitStateMoveSuppressed,true);
    if(UnitIssueOrder(ship,Order(AbilityCommand("WeaponSystemSwitchFighterLaunchAuto",0)),c_orderQueueReplace)){rec("onOrder",1);}
    Wait(0.5,c_timeGame);
    if(UnitIssueOrder(ship,OrderTargetingUnit(AbilityCommand("attack",0),enemy),c_orderQueueReplace)){rec("attack",1);}
    for(i=1;i<=24;i+=1){
        for(j=1;j<=UnitWeaponCount(ship);j+=1){
            if(UnitWeaponGet(ship,j)=="LaunchGriffinHACA" && UnitWeaponIsEnabled(ship,j)){rec("enabled",1);}
        }
        n=UnitCount("GriffinFighter",1,RegionEntireMap(),UnitFilter(0,0,0,0),0);
        if(n>peak){peak=n;}
        Wait(0.5,c_timeGame);
    }
    rec("peak",peak);
    rec("hp",FixedToInt(UnitGetPropertyFixed(enemy,c_unitPropLife,c_unitPropCurrent)));
    rec("end",UnitMagazineCount(ship,"HeavyAssaultCarrierHangarA"));
    return true;
}
'''
ar=src();ch=build(ar)
laboratory(sys.argv[1],probe(ch.pop(code),s,38),ar,ch)
