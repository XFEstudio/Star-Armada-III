"""D06 offline fixture. Read loops 624,672,736,816,928,3968,4016,4064.

Minerals/1000 and gas/1000 encode respective ship's unit-scope ammunition
pool + 100, supply cap is 10 + 5*corruptor magazine count + carrier count.
"""
_BODY=br'''
void SA3_MechReport(unit a,unit b) {
    string key="MechBroodlordHangarA";
    int ca=FixedToInt(UnitAbilityChargeInfo(a,AbilityCommand(key,0),c_unitAbilChargeCountLeft));
    int cb=FixedToInt(UnitAbilityChargeInfo(b,AbilityCommand(key,0),c_unitAbilChargeCountLeft));
    int na=UnitMagazineCount(a,key);
    int nb=UnitMagazineCount(b,key);
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,(100+ca)*1000);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,(100+cb)*1000);
    PlayerModifyPropertyInt(1,c_playerPropSuppliesMade,c_playerPropOperSetTo,10+na*5+nb);
}
bool SA3_MechProbe(bool tc, bool ra) {
    unit a;
    unit b;
    string key="MechBroodlordHangarA";
    if (!ra) { return true; }
    if (GameIsOnline() || !sa3SoloStart) { return false; }
    a=UnitGroupUnit(UnitCreate(1,"CorruptorMecha",c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,1,Point(42.0,205.0),0.0),1);
    b=UnitGroupUnit(UnitCreate(1,"BroodlordMech",c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,1,Point(64.0,212.0),0.0),1);
    TechTreeUpgradeAddLevel(1,"AbilityBuyBroodlings",1);
    TechTreeUpgradeAddLevel(1,"AbilityBuyMakeMechScrap",1);
    TechTreeUpgradeAddLevel(1,"ZergALLExponetionalUpgrade2",4);
    Wait(6.0,c_timeGame);
    UnitSetPropertyFixed(a,c_unitPropEnergy,2350.0);
    UnitSetPropertyFixed(b,c_unitPropEnergy,3250.0);
    SA3_MechReport(a,b);
    Wait(3.0,c_timeGame);
    UnitAddChargeUsed(a,"MechRecycle",-10.0);
    UnitAddChargeUsed(b,"MechRecycle",-10.0);
    SA3_MechReport(a,b);
    Wait(4.0,c_timeGame);
    UnitIssueOrder(a,Order(AbilityCommand(key,0)),c_orderQueueReplace);
    Wait(0.5,c_timeGame);
    SA3_MechReport(a,b);
    Wait(4.5,c_timeGame);
    UnitIssueOrder(b,Order(AbilityCommand(key,0)),c_orderQueueReplace);
    Wait(0.5,c_timeGame);
    SA3_MechReport(a,b);
    Wait(6.0,c_timeGame);
    SA3_MechReport(a,b);
    // Test the normal scrap button once its 210 second starting cooldown
    // has elapsed. Never call UnitMagazineArm or spawn the resulting unit.
    Wait(189.5,c_timeGame);
    UnitIssueOrder(a,Order(AbilityCommand("MechRecycleCharge",0)),c_orderQueueReplace);
    UnitIssueOrder(b,Order(AbilityCommand("MechRecycleCharge",0)),c_orderQueueReplace);
    Wait(0.5,c_timeGame);
    SA3_MechReport(a,b);
    Wait(3.5,c_timeGame);
    UnitIssueOrder(a,Order(AbilityCommand(key,0)),c_orderQueueReplace);
    UnitIssueOrder(b,Order(AbilityCommand(key,0)),c_orderQueueReplace);
    Wait(0.5,c_timeGame);
    SA3_MechReport(a,b);
    Wait(3.0,c_timeGame);
    SA3_MechReport(a,b);
    return true;
}
'''

def inject(sc:bytes)->bytes:
    entry=b'void SA3_Initialize(){'
    hook=b'IllIlll1();'
    assert sc.count(entry)==sc.count(hook)==1 and b'SA3_MechProbe' not in sc
    i=sc.index(entry)
    return sc[:i]+_BODY+sc[i:].replace(hook,hook+b' TriggerAddEventTimeElapsed(TriggerCreate("SA3_MechProbe"),32.0,c_timeGame);',1)
