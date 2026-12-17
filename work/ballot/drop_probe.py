"""Offline, single-player D06 and D08 fixture, independent of data_probe.

Give player 1 the researched abilities, energy and ammunition. Use actual
orders, never create the production result. Snapshots at loops
624,656,752,2176,2208,2304,2400,2496,2592. Unit.energy and owner/type/pos in
the raw SC2 API are a second check independent of Galaxy UnitCount.
"""

_BODY = br'''
unit SA3_DropUnit(string key, fixed x, fixed y) {
    return UnitGroupUnit(UnitCreate(1,key,c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,1,Point(x,y),0.0),1);
}
void SA3_DropReport(int status, int step) {
    int babies = UnitCount("MechBroodling",1,RegionEntireMap(),UnitFilter(0,0,0,0),0);
    int drops = UnitCount("ResourceContainerProtoss",1,RegionEntireMap(),UnitFilter(0,0,0,0),0);
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,(100+status)*1000);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,(100+babies*20+drops)*1000);
    PlayerModifyPropertyInt(1,c_playerPropSuppliesMade,c_playerPropOperSetTo,step);
}
bool SA3_DropProbe(bool tc, bool ra) {
    unit corr;
    unit carrier;
    unit small;
    unit large;
    unit smallPlatform;
    unit largePlatform;
    int mask=0;
    string arm="MechBroodlordHangarA";
    string give="TrainResourceManagementAndJettisonNeutral";
    if (!ra) { return true; }
    if (GameIsOnline() || !sa3SoloStart) { return false; }
    corr=SA3_DropUnit("CorruptorMecha",42.0,205.0);
    carrier=SA3_DropUnit("BroodlordMech",56.0,212.0);
    small=SA3_DropUnit("Servitor",62.0,196.0);
    large=SA3_DropUnit("Servitor",74.0,196.0);
    smallPlatform=SA3_DropUnit("LhassirForgeCannonPlatform",62.0,214.0);
    largePlatform=SA3_DropUnit("LhassirForgeCannonPlatform",74.0,214.0);
    TechTreeUpgradeAddLevel(1,"AbilityBuyBroodlings",1);
    TechTreeUpgradeAddLevel(1,"ZergALLExponetionalUpgrade2",1);
    Wait(6.0,c_timeGame);
    UnitAbilityAddChargeUsed(corr,arm,"MechRecycle",-10.0);
    UnitAbilityAddChargeUsed(carrier,arm,"MechRecycle",-10.0);
    UnitSetPropertyFixed(corr,c_unitPropEnergy,1300.0);
    UnitSetPropertyFixed(carrier,c_unitPropEnergy,1750.0);
    SA3_DropReport(mask,40);
    Wait(2.0,c_timeGame);
    if (UnitIssueOrder(corr,Order(AbilityCommand(arm,0)),c_orderQueueReplace)) { mask+=1; }
    Wait(0.5,c_timeGame);
    SA3_DropReport(mask,41);
    Wait(5.5,c_timeGame);
    if (UnitIssueOrder(carrier,Order(AbilityCommand(arm,0)),c_orderQueueReplace)) { mask+=2; }
    Wait(0.5,c_timeGame);
    SA3_DropReport(mask,42);
    // Allow the initial 100 s cooldown and the full 100-charge pool to regenerate.
    Wait(89.0,c_timeGame);
    SA3_DropReport(mask,43);
    Wait(1.5,c_timeGame);
    if (UnitIssueOrder(small,Order(AbilityCommand(give,10)),c_orderQueueReplace)) { mask+=4; }
    Wait(0.5,c_timeGame);
    SA3_DropReport(mask,44);
    Wait(5.5,c_timeGame);
    if (UnitIssueOrder(smallPlatform,Order(AbilityCommand(give,10)),c_orderQueueReplace)) { mask+=8; }
    Wait(0.5,c_timeGame);
    SA3_DropReport(mask,45);
    Wait(5.5,c_timeGame);
    if (UnitIssueOrder(largePlatform,Order(AbilityCommand(give,11)),c_orderQueueReplace)) { mask+=16; }
    Wait(0.5,c_timeGame);
    SA3_DropReport(mask,46);
    // Servitor begins at 800 energy. Train12 requires 3000, so simulate
    // 90 legitimate levels of +25 energy (cap 99) only for the last test.
    TechTreeUpgradeAddLevel(1,"ProtossALLLinearUpgrade10",90);
    Wait(3.5,c_timeGame);
    UnitSetPropertyFixed(large,c_unitPropEnergy,3050.0);
    Wait(2.0,c_timeGame);
    if (UnitIssueOrder(large,Order(AbilityCommand(give,11)),c_orderQueueReplace)) { mask+=32; }
    Wait(0.5,c_timeGame);
    SA3_DropReport(mask,47);
    Wait(6.0,c_timeGame);
    SA3_DropReport(mask,48);
    return true;
}
'''

def inject(sc:bytes)->bytes:
    entry=b'void SA3_Initialize(){'
    hook=b'IllIlll1();'
    assert sc.count(entry)==sc.count(hook)==1 and b'SA3_DropProbe' not in sc
    i=sc.index(entry)
    return sc[:i]+_BODY+sc[i:].replace(hook,hook+b' TriggerAddEventTimeElapsed(TriggerCreate("SA3_DropProbe"),32.0,c_timeGame);',1)
