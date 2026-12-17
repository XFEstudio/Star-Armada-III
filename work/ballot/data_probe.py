"""Temporary, local-only SC2 API test for the D04–D08 questions.

No changes to the playable map. Inject this fragment ONLY in a test copy.
Check loops 560/608/656/736/800/864/928/1100/1760, in_game, one local player, -vote Terran.
The probe simulates the upgrade calls and does not test the lobby/training
prerequisites for BlackOpsBaseDeployer or BlackOpsRaven.
"""

_BODY = br'''
void SA3_DReport(int minerals, int gas, int supply) {
    PlayerModifyPropertyInt(1, c_playerPropMinerals, c_playerPropOperSetTo, minerals);
    PlayerModifyPropertyInt(1, c_playerPropVespene, c_playerPropOperSetTo, gas);
    PlayerModifyPropertyInt(1, c_playerPropSuppliesMade, c_playerPropOperSetTo, supply);
}
unit SA3_DUnit(string id, fixed x, fixed y) {
    return UnitGroupUnit(UnitCreate(1, id, c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth, 1, Point(x,y), 0.0), 1);
}
int SA3_DLevels() {
    return 64*TechTreeUpgradeCount(1,"PLAYERAFK180SPAWNERSpecial",c_techCountCompleteOnly)
        + 16*TechTreeUpgradeCount(1,"LOCKFLAGSHIPBOB",c_techCountCompleteOnly)
        + 4*TechTreeUpgradeCount(1,"ANTICHEESEBASE",c_techCountCompleteOnly)
        + TechTreeUpgradeCount(1,"FlagshipSelected",c_techCountCompleteOnly);
}
void SA3_DApply() {
    l111llIll(1,"PLAYERAFK180SPAWNERSpecial",1);
    l111llIll(1,"LOCKFLAGSHIPBOB",1);
    l111llIll(1,"ANTICHEESEBASE",1);
    l111llIll(1,"FlagshipSelected",1);
}
fixed SA3_DCat(int tableId, string key, string field) {
    return StringToFixed(CatalogFieldValueGet(tableId, key, field, 1));
}
void SA3_BCatalog() {
    fixed rate = SA3_DCat(c_gameCatalogUnit,"InfestedMobileShipyard","EnergyRegenRate");
    fixed shields = SA3_DCat(c_gameCatalogUnit,"ServitorSpawn","ShieldsMax");
    fixed hp = SA3_DCat(c_gameCatalogUnit,"PurifierSupportDrone","LifeMax");
    fixed startHp = SA3_DCat(c_gameCatalogUnit,"PurifierSupportDrone","LifeStart");
    fixed level = SA3_DCat(c_gameCatalogUnit,"PurifierSupportDrone","LifeArmorLevel");
    fixed ghostRange = SA3_DCat(c_gameCatalogWeapon,"LaunchPriateWraithHC1A","Range");
    fixed tipRange = SA3_DCat(c_gameCatalogWeapon,"DummCollapseTYP","Range");
    fixed actualRange = SA3_DCat(c_gameCatalogAbil,"CollapseTYP","Range[0]");
    fixed fighterRange = SA3_DCat(c_gameCatalogWeapon,"AntiMaterMissilesReaper","Range");
    TechTreeUpgradeAddLevel(1,"ZergALLLinearUpgrade9",1);
    TechTreeUpgradeAddLevel(1,"ProtossALLLinearUpgrade8",1);
    TechTreeUpgradeAddLevel(1,"ProtossALLLinearUpgrade6",1);
    TechTreeUpgradeAddLevel(1,"TerranALLExponentialUpgrade3",1);
    TechTreeUpgradeAddLevel(1,"ProtossALLExponetionalUpgrade3",1);
    Wait(0.5,c_timeGame);
    rate = SA3_DCat(c_gameCatalogUnit,"InfestedMobileShipyard","EnergyRegenRate") - rate;
    shields = SA3_DCat(c_gameCatalogUnit,"ServitorSpawn","ShieldsMax") - shields;
    hp = SA3_DCat(c_gameCatalogUnit,"PurifierSupportDrone","LifeMax") - hp;
    startHp = SA3_DCat(c_gameCatalogUnit,"PurifierSupportDrone","LifeStart") - startHp;
    level = SA3_DCat(c_gameCatalogUnit,"PurifierSupportDrone","LifeArmorLevel") - level;
    actualRange = SA3_DCat(c_gameCatalogAbil,"CollapseTYP","Range[0]") - actualRange;
    ghostRange = SA3_DCat(c_gameCatalogWeapon,"LaunchPriateWraithHC1A","Range") - ghostRange;
    tipRange = SA3_DCat(c_gameCatalogWeapon,"DummCollapseTYP","Range") - tipRange;
    fighterRange = SA3_DCat(c_gameCatalogWeapon,"AntiMaterMissilesReaper","Range") - fighterRange;
    SA3_DReport(FixedToInt(rate*1000)*1000,FixedToInt(shields)*1000,FixedToInt(hp));
    Wait(4.0,c_timeGame);
    SA3_DReport(FixedToInt(startHp)*1000,FixedToInt(level)*1000,FixedToInt(actualRange));
    Wait(4.0,c_timeGame);
    SA3_DReport(FixedToInt(ghostRange)*1000,FixedToInt(tipRange)*1000,FixedToInt(fighterRange*100));
}
bool SA3_DataProbe(bool tc, bool ra) {
    unit raven;
    unit dock;
    unit slave;
    unit forge;
    unit bship;
    unit corr;
    int before;
    int bits = 0;
    int other = 0;
    int hull;
    fixed regen;
    int armor;
    int dc;
    bool ok;
    if (!ra) { return true; }
    if (GameIsOnline() || !sa3SoloStart) { return false; }
    before = SA3_DLevels();
    SA3_DApply();
    Wait(1.0,c_timeGame);
    SA3_DReport(1000*SA3_DLevels(),1000*(before+1),11);
    Wait(3.0,c_timeGame);
    SA3_DApply();
    Wait(0.5,c_timeGame);
    SA3_DReport(1000*SA3_DLevels(),1000*(before+1),12);
    Wait(2.0,c_timeGame);
    raven = SA3_DUnit("BlackOpsRaven",51.0,201.0);
    Wait(0.5,c_timeGame);
    hull = UnitGetPropertyInt(raven,c_unitPropShieldsMax,true);
    regen = UnitGetPropertyFixed(raven,c_unitPropShieldsRegen,true);
    armor = UnitGetPropertyInt(raven,c_unitPropShieldArmor,true);
    TechTreeUpgradeAddLevel(1,"TerranBOPAbilityCloakSystemOptimisation",1);
    Wait(0.5,c_timeGame);
    hull = UnitGetPropertyInt(raven,c_unitPropShieldsMax,true)-hull;
    regen = UnitGetPropertyFixed(raven,c_unitPropShieldsRegen,true)-regen;
    armor = UnitGetPropertyInt(raven,c_unitPropShieldArmor,true)-armor;
    SA3_DReport(100*hull,1000*FixedToInt(regen),20+armor);
    UIDisplayMessage(PlayerGroupAll(),c_messageAreaSubtitle,StringToText("D05 delta ") + IntToText(hull) + StringToText("  ") + FixedToText(regen,2) + StringToText("  ") + IntToText(armor));
    Wait(2.5,c_timeGame);
    dock = SA3_DUnit("InfestedMobileShipyard",44.0,202.0);
    corr = SA3_DUnit("CorruptorMecha",50.0,206.0);
    bship = SA3_DUnit("BroodlordMech",56.0,208.0);
    slave = SA3_DUnit("Servitor",52.0,212.0);
    forge = SA3_DUnit("SummonerLFCP",48.0,196.0);
    Wait(0.5,c_timeGame);
    if (UnitAbilityExists(dock,"FightlaucherDisable")) { bits+=1; }
    if (UnitAbilityExists(dock,"InfestedMobileShipyardTrain")) { bits+=2; }
    if (UnitAbilityExists(corr,"BroodlordHangarB")) { bits+=4; }
    if (UnitAbilityExists(bship,"BroodlordHangarB")) { bits+=8; }
    if (UnitAbilityExists(slave,"JettisonResourcesProtoss")) { bits+=16; }
    if (UnitAbilityExists(forge,"JettisonResourcesProtossSmall")) { bits+=32; }
    if (UnitAbilityExists(slave,"TrainResourceManagementAndJettisonNeutral")) { bits+=64; }
    if (UnitAbilityExists(forge,"TrainResourceManagementAndJettisonNeutral")) { bits+=128; }
    if (UnitAbilityExists(corr,"MechBroodlordHangarA")) { other+=1; }
    if (UnitAbilityExists(bship,"MechBroodlordHangarA")) { other+=2; }
    if (UnitIsAlive(raven) && UnitIsAlive(dock) && UnitIsAlive(slave) && UnitIsAlive(forge) && UnitIsAlive(corr) && UnitIsAlive(bship)) { other+=4; }
    if (UnitAbilityExists(dock,"StarportHangerA")) { other+=8; }
    if (UnitAbilityExists(dock,"FightlaucherDisable")) {
        if (UnitIssueOrder(dock, Order(AbilityCommand("FightlaucherDisable",0)), c_orderQueueReplace)) { other+=16; }
    }
    // Reproduce the prerequisite for InfestedLiberator02. This does NOT
    // bypass that train order or the validation of the deployable's queue.
    UnitBehaviorAdd(dock,"FleetEngineeringMode",dock,1);
    Wait(0.5,c_timeGame);
    if (UnitBehaviorCount(dock,"FightLauncherDisable") > 0) { other+=32; }
    if (UnitBehaviorCount(dock,"FleetEngineeringMode") > 0) { other+=128; }
    SA3_DReport(15000,15000,29);
    ok = UnitIssueOrder(dock, Order(AbilityCommand("InfestedMobileShipyardTrain",1)), c_orderQueueReplace);
    if (ok) { other+=64; }
    Wait(1.0,c_timeGame);
    SA3_DReport(1000*bits,1000*other,30);
    UIDisplayMessage(PlayerGroupAll(),c_messageAreaSubtitle,StringToText("D06-08 ") + IntToText(bits) + StringToText("  ") + IntToText(other));
    Wait(4.0,c_timeGame);
    SA3_BCatalog();
    Wait(5.5,c_timeGame);
    dc=UnitCount("InfestedLiberator",1,RegionEntireMap(),UnitFilter(0,0,0,0),0);
    SA3_DReport(1000*(dc+1),1000*other,31);
    Wait(44.0,c_timeGame);
    dc=UnitCount("InfestedLiberator",1,RegionEntireMap(),UnitFilter(0,0,0,0),0);
    SA3_DReport(1000*(dc+1),1000*other,32);
    return true;
}
'''

def inject(sc: bytes) -> bytes:
    hook=b'void SA3_Initialize(){'
    init=b'IllIlll1();'
    if sc.count(hook)!=1 or sc.count(init)!=1 or b'SA3_DataProbe' in sc:
        raise ValueError('Unexpected script entry point')
    i=sc.index(hook)
    return sc[:i]+_BODY+sc[i:].replace(init,init+b' TriggerAddEventTimeElapsed(TriggerCreate("SA3_DataProbe"),32.0,c_timeGame);',1)
