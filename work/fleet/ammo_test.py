"""Offline F10 fixture only. Build with ammo_test.py AmmoA, then run play.py
AmmoA 608 816 940 1136 1408 3200 5600 5800 6000 6400 7056 with FLEET_ACTIONS=64:-tf yes.

No license, unlock, ammo, cooldown, position or target-filter override. The
only player grants are resources, maximum reactor upgrade and energy refills.
"""
from fleet.integrate import *
from fleet import ammo
body = br'''
bank ammoLog;
unit ammoShip;
int ammoEmpHits;
int ammoStormHits;
int ammoSyrexHits;
int ammoEmpDmg;
int ammoStormDmg;
int ammoSyrexDmg;
int ammoElectronicHits;
int ammoElectronicDmg;
void rec(string k,int n){BankValueSetFromInt(ammoLog,"Test",k,n);}
void flag(string k,bool b){if(b){rec(k,1);}else{rec(k,0);}}
int ammoStat(unit u,int k){return FixedToInt(UnitGetPropertyFixed(u,k,c_unitPropCurrent));}
int ammoLeft(string cmd,int slot){
    return FixedToInt(UnitAbilityChargeInfo(ammoShip,AbilityCommand(cmd,slot),c_unitAbilChargeCountLeft));
}
void ammoPower(){
    UnitSetPropertyFixed(ammoShip,c_unitPropEnergy,UnitGetPropertyFixed(ammoShip,c_unitPropEnergyMax,c_unitPropCurrent));
}
int ammoSyrex(){
    return FixedToInt(UnitGetChargeUsed(ammoShip,"TrainAmmoReloadLBTStandardSyrexMissiles"));
}
bool ammoObserveDamage(bool tc,bool go){
    string s;
    int val;
    if(!go || GameIsOnline()){return true;}
    s=EventUnitDamageEffect();
    val=FixedToInt(EventUnitDamageAmount()*10.0);
    if(s=="EMShockwaveElectronicDamage"){ammoElectronicHits+=1;ammoElectronicDmg+=val;rec("empElectronicOwner",EventUnitDamageSourcePlayer());}
    if(s=="EMStormDamage"){rec("empStormOwner",EventUnitDamageSourcePlayer());}
    if(EventUnitDamageSourcePlayer()!=1){return true;}
    if(s=="EMStormDamage"){ammoEmpHits+=1;ammoEmpDmg+=val;}
    if(StringFind(s,"MissilePodDamage",true)>=1){ammoStormHits+=1;ammoStormDmg+=val;}
    if(StringFind(s,"SyrexMissileDamage",true)>=1){ammoSyrexHits+=1;ammoSyrexDmg+=val;}
    return true;
}
unit ammoDummy(point p,string kind){
    unit u;
    int i;
    u=UnitGroupUnit(UnitCreate(1,kind,c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,14,p,0.0),1);
    if(u==null){return null;}
    UnitBehaviorRemove(u,"Construction",1);
    UnitSetState(u,c_unitStateMoveSuppressed,true);
    UnitSetPropertyFixed(u,c_unitPropLife,UnitGetPropertyFixed(u,c_unitPropLifeMax,c_unitPropCurrent));
    UnitSetPropertyFixed(u,c_unitPropEnergy,UnitGetPropertyFixed(u,c_unitPropEnergyMax,c_unitPropCurrent));
    for(i=1;i<=UnitWeaponCount(u);i+=1){UnitWeaponSetPeriodRemaining(u,i,120.0);}
    TriggerAddEventUnitDamaged(TriggerCreate("ammoObserveDamage"),UnitRefFromUnit(u),c_unitDamageTypeAny,c_unitDamageEither,null);
    return u;
}
void ammoBuy(string key,string id,int slot){
    abilcmd c=AbilityCommand(id,slot);
    order o=Order(c);
    int m=PlayerGetPropertyInt(1,c_playerPropMinerals);
    int g=PlayerGetPropertyInt(1,c_playerPropVespene);
    int e;
    ammoPower();
    e=ammoStat(ammoShip,c_unitPropEnergy);
    flag(key+"Base",UnitBehaviorEnabled(ammoShip,"BaseUpgradeEffect"));
    flag(key+"Show",!UnitCheckAbilCmdState(ammoShip,c,c_cmdStateHidden));
    flag(key+"Ready",UnitOrderIsValid(ammoShip,o));
    flag(key+"OK",UnitIssueOrder(ammoShip,o,c_orderQueueReplace));
    Wait(0.1875,c_timeGame);
    rec(key+"M",m-PlayerGetPropertyInt(1,c_playerPropMinerals));
    rec(key+"G",g-PlayerGetPropertyInt(1,c_playerPropVespene));
    rec(key+"E",e-ammoStat(ammoShip,c_unitPropEnergy));
    rec(key+"Lock",UnitBehaviorCount(ammoShip,"AmmoReloadingStandardLBT"));
    BankSave(ammoLog);
    Wait(2.8125,c_timeGame);
}
bool SA3_BallotTest(bool tc,bool run){
    unit home=SA3_TrialBase(1);
    unit dummy;
    order o;
    int i;
    int peak=0;
    int stage=0;
    int ready=0;
    int hp;
    int t;
    point loc;
    abilcmd emp=AbilityCommand("EMShockwaveCruiseMissile",0);
    abilcmd hurricane=AbilityCommand("HurricaneMissilePodsLBT",0);
    abilcmd reload=AbilityCommand("TrainAmmoReloadLBT",28);
    if(!run || GameIsOnline() || !sa3SoloStart || home==null){return true;}
    ammoLog=InputManager[1].l1lIlIlI;
    flag("vote",SA3_TestFleetOn);
    o=Order(AbilityCommand("SA3TestYard",9));
    flag("build",UnitIssueOrder(home,o,c_orderQueueAddToEnd));
    BankSave(ammoLog);
    Wait(28.0,c_timeGame);
    ammoShip=SA3_TrialHull[1];
    if(ammoShip==null || !UnitIsAlive(ammoShip) || UnitGetType(ammoShip)!="Malignancy"){return true;}
    rec("ship",SA3_TrialChoice[1]);
    flag("hostile",!PlayerGetAlliance(1,c_allianceIdPassive,14));
    flag("ammo",UnitAbilityExists(ammoShip,"TrainAmmoReloadLBT"));
    UnitClearSelection(1);
    UnitSelect(ammoShip,1,true);
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,40000);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,40000);
    TechTreeUpgradeAddLevel(1,"TerranALLExponentialUpgrade2",10);
    Wait(1.0,c_timeGame);
    rec("energyMax",ammoStat(ammoShip,c_unitPropEnergyMax));
    rec("empStart",ammoLeft("EMShockwaveCruiseMissile",0));
    rec("hStart",ammoLeft("HurricaneMissilePodsLBT",0));
    rec("startCD",FixedToInt(UnitGetCooldown(ammoShip,"HeavyNuke")));
    ammoBuy("empBuy","SA3Buy10",6);
    rec("empTech",TechTreeUpgradeCount(1,"TerranLBTAbilityEMShockwaveCruiseMissile",c_techCountCompleteOnly));
    ammoBuy("empLoad","TrainAmmoReloadLBT",4);
    rec("empFull",ammoLeft("EMShockwaveCruiseMissile",0));
    ammoBuy("hBuy","SA3Buy10",5);
    rec("hTech",TechTreeUpgradeCount(1,"TerranLBTAbilityHurricaneMissilePods",c_techCountCompleteOnly));
    ammoBuy("hLoad","TrainAmmoReloadLBT",2);
    rec("hFull",ammoLeft("HurricaneMissilePodsLBT",0));
    BankSave(ammoLog);
    // Turn off the player's ordinary automatic basic reload for measurement.
    flag("auto",UnitCheckAbilCmdState(ammoShip,reload,c_cmdStateIsAutoCast));
    flag("manual",UnitIssueOrder(ammoShip,OrderSetAutoCast(reload,false),c_orderQueueReplace));
    Wait(0.5,c_timeGame);
    flag("autoNow",UnitCheckAbilCmdState(ammoShip,reload,c_cmdStateIsAutoCast));
    ammoPower();
    rec("sy0",ammoSyrex());
    rec("syLeft0",ammoLeft("TrainAmmoReloadLBT",28));
    dummy=ammoDummy(PointWithOffset(UnitGetPosition(ammoShip),9.0,-2.0),"Battleship");
    Wait(0.5,c_timeGame);
    flag("syAttack",UnitIssueOrder(ammoShip,OrderTargetingUnit(AbilityCommand("attack",0),dummy),c_orderQueueReplace));
    for(i=0;i<48;i+=1){
        Wait(0.125,c_timeGame);
        if(ammoSyrex()>peak){peak=ammoSyrex();}
    }
    rec("syPeak",peak);
    rec("syHits",ammoSyrexHits);
    rec("syDmg10",ammoSyrexDmg);
    rec("sySpent",ammoSyrex());
    rec("syLeft1",ammoLeft("TrainAmmoReloadLBT",28));
    if(dummy!=null && UnitIsAlive(dummy)){UnitRemove(dummy);}
    UnitIssueOrder(ammoShip,Order(AbilityCommand("stop",0)),c_orderQueueReplace);
    Wait(1.0,c_timeGame);
    ammoBuy("syLoad","TrainAmmoReloadLBT",28);
    rec("syEnd",ammoSyrex());
    rec("syLeft2",ammoLeft("TrainAmmoReloadLBT",28));
    BankSave(ammoLog);
    Wait(9.0,c_timeGame);
    // A different stationary target outside the normal 14-range auto gun.
    dummy=ammoDummy(PointWithOffset(UnitGetPosition(ammoShip),18.0,-9.0),"Battleship");
    Wait(0.5,c_timeGame);
    ammoPower();
    loc=UnitGetPosition(dummy);
    hp=ammoStat(dummy,c_unitPropLife);
    o=OrderTargetingPoint(hurricane,loc);
    flag("hValid",UnitOrderIsValid(ammoShip,o));
    flag("hShot",UnitIssueOrder(ammoShip,o,c_orderQueueReplace));
    Wait(8.0,c_timeGame);
    rec("hAfter",ammoLeft("HurricaneMissilePodsLBT",0));
    rec("hLost",hp-ammoStat(dummy,c_unitPropLife));
    rec("hHits",ammoStormHits);
    rec("hDmg10",ammoStormDmg);
    if(dummy!=null && UnitIsAlive(dummy)){UnitRemove(dummy);}
    ammoBuy("hAgain","TrainAmmoReloadLBT",2);
    rec("hRestored",ammoLeft("HurricaneMissilePodsLBT",0));
    rec("cd",FixedToInt(UnitGetCooldown(ammoShip,"HeavyNuke")));
    BankSave(ammoLog);
    // Wait out the full real launch cooldown. Do not call UnitClearCooldowns.
    for(i=0;i<315;i+=1){
        if(!UnitCheckAbilCmdState(ammoShip,emp,c_cmdStateCooldown) && UnitGetCooldown(ammoShip,"HeavyNuke")<=0.0){break;}
        Wait(1.0,c_timeGame);
    }
    rec("waited",i);
    rec("endCD",FixedToInt(UnitGetCooldown(ammoShip,"HeavyNuke")));
    if(!UnitIsAlive(ammoShip)){rec("died",1);BankSave(ammoLog);return true;}
    // Use a robotic shielded target for the actual shield-damage payload.
    dummy=ammoDummy(PointWithOffset(UnitGetPosition(ammoShip),7.0,-4.0),"ShadowMotherShips");
    Wait(0.5,c_timeGame);
    loc=UnitGetPosition(dummy);
    rec("target",UnitGetOwner(dummy));
    rec("range",FixedToInt(DistanceBetweenPoints(loc,UnitGetPosition(ammoShip))));
    hp=ammoStat(dummy,c_unitPropLife);
    rec("empHp",hp);
    rec("empShields",ammoStat(dummy,c_unitPropShields));
    rec("field0",UnitBehaviorCount(dummy,"EMField"));
    ammoPower();
    // The real client reports AbilityData.target = Unit, unlike Hurricane.
    o=OrderTargetingUnit(emp,dummy);
    flag("empShow",!UnitCheckAbilCmdState(ammoShip,emp,c_cmdStateHidden));
    flag("empValid",UnitOrderIsValid(ammoShip,o));
    flag("empShot",UnitIssueOrder(ammoShip,o,c_orderQueueReplace));
    BankSave(ammoLog);
    for(i=0;i<400;i+=1){
        Wait(0.0625,c_timeGame);
        t=UnitCount("TerranEMShockwaveCruiseMissile",1,RegionEntireMap(),UnitFilter(0,0,0,0),0);
        if(t>stage){stage=t;}
        if(UnitBehaviorCount(dummy,"EMField")>0){ready+=1;}
        if(i==48){
            rec("empAfter",ammoLeft("EMShockwaveCruiseMissile",0));
            rec("shotCD",FixedToInt(UnitGetCooldown(ammoShip,"HeavyNuke")));
        }
    }
    rec("missile",stage);
    rec("fieldTicks",ready);
    rec("empHits",ammoEmpHits);
    rec("empElectronicHits",ammoElectronicHits);
    rec("empElectronicDmg10",ammoElectronicDmg);
    rec("empDmg10",ammoEmpDmg);
    rec("empLost",hp-ammoStat(dummy,c_unitPropLife));
    BankSave(ammoLog);
    ammoBuy("empAgain","TrainAmmoReloadLBT",4);
    rec("empRestored",ammoLeft("EMShockwaveCruiseMissile",0));
    rec("done",1);
    BankSave(ammoLog);
    return true;
}
'''
if __name__ == '__main__':
    ar=src()
    ch=build(ar)
    ammo.verify(ch,ar)
    laboratory(sys.argv[1],probe(ch.pop(code),body,38),ar,ch)
