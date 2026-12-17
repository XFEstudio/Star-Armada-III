"""Local client fixture. Research costs are paid normally. Accelerate only
the long cooldowns after testing the actual 60s warp warmup."""
from fleet.integrate import *
from xml.etree import ElementTree as ET
from fleet.hulls import get,block
body=br'''
bank ebBank;
unit eb;
void rec(string k,int n){BankValueSetFromInt(ebBank,"Test",k,n);}
void flag(string k,bool ok){if(ok){rec(k,1);}else{rec(k,0);}}
int ebCount(string id){return UnitGroupCount(UnitGroup(id,1,RegionEntireMap(),UnitFilter(0,0,0,0),0),c_unitCountAlive);}
void refill(){
    UnitSetPropertyFixed(eb,c_unitPropLife,UnitGetPropertyFixed(eb,c_unitPropLifeMax,c_unitPropCurrent));
    UnitSetPropertyFixed(eb,c_unitPropShields,UnitGetPropertyFixed(eb,c_unitPropShieldsMax,c_unitPropCurrent));
    UnitSetPropertyFixed(eb,c_unitPropEnergy,UnitGetPropertyFixed(eb,c_unitPropEnergyMax,c_unitPropCurrent));
}
void ask(string key,order o){
    flag(key,UnitOrderIsValid(eb,o));
    UnitIssueOrder(eb,o,c_orderQueueReplace);
}
void buy(int i,string upgrade){
    string key="b"+IntToString(i);
    refill();
    ask(key,Order(AbilityCommand("SA3Buy09",i-1)));
    Wait(0.7,c_timeGame);
    rec(key+"L",TechTreeUpgradeCount(1,upgrade,c_techCountCompleteOnly));
    BankSave(ebBank);
}
void cast(string key,order o){
    refill();
    UnitClearCooldowns(eb,false);
    ask(key,o);
    Wait(1.25,c_timeGame);
    rec(key+"E",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropEnergyMax,c_unitPropCurrent)-UnitGetPropertyFixed(eb,c_unitPropEnergy,c_unitPropCurrent)));
    BankSave(ebBank);
}
bool SA3_BallotTest(bool tc,bool run){
    int i;
    int panel;
    unit obj;
    point loc=Point(74.0,82.0);
    point dest=Point(74.0,143.0);
    point target;
    if(!run || GameIsOnline() || !sa3SoloStart){return true;}
    ebBank=InputManager[1].l1lIlIlI;
    UnitIssueOrder(SA3_TrialBase(1),Order(AbilityCommand("SA3TestYard",8)),c_orderQueueAddToEnd);
    Wait(22.0,c_timeGame);
    eb=SA3_TrialHull[1];
    if(eb==null){return false;}
    UnitClearSelection(1);
    UnitSelect(eb,1,true);
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,95000);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,95000);
    rec("pilot",TechTreeUpgradeCount(1,"SA3EbonyRift",c_techCountCompleteOnly));
    for(i=0;i<4;i+=1){
        refill();
        ask("amp"+IntToString(i),Order(AbilityCommand("ExponentialUpgradesHWRH",2)));
        Wait(32.0,c_timeGame);
    }
    rec("cap",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropEnergyMax,c_unitPropCurrent)));
    @BUY@
    refill();
    ask("makeEscort",Order(AbilityCommand("WraithHangarB",0)));
    Wait(13.0,c_timeGame);
    rec("escMade",UnitMagazineCount(eb,"WraithHangarB"));
    refill();
    ask("makeBomb",Order(AbilityCommand("WraithHangarA",0)));
    panel=DialogControlHookupStandard(c_triggerControlTypeCommandPanel,"UIContainer/ConsoleUIContainer/CommandPanel");
    libNtve_gf_SetDialogItemSubmenu(panel,"0004",PlayerGroupSingle(1));
    Wait(9.0,c_timeGame);
    libNtve_gf_SetDialogItemSubmenu(panel,"0001",PlayerGroupSingle(1));
    UnitSetPosition(eb,loc,false);
    CameraPan(1,loc,0.0,0.0,0.0,false);
    Wait(35.0,c_timeGame);
    rec("bombs",ebCount("PsiDrainBomb"));
    rec("escArmed",UnitMagazineCount(eb,"WraithHangarB"));
    rec("bombArmed",UnitMagazineCount(eb,"WraithHangarA"));
    rec("escort",ebCount("Slayer"));
    rec("warm",FixedToInt(UnitGetCooldown(eb,"MicroWarpPulseALLA")));
    refill();
    ask("move",OrderTargetingPoint(AbilityCommand("move",0),dest));
    Wait(1.5,c_timeGame);
    rec("normal",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropMovementSpeedCurrent,c_unitPropCurrent)*100.0));
    ask("on",Order(AbilityCommand("MicroWarpPulseA",0)));
    Wait(1.0,c_timeGame);
    rec("warp",UnitBehaviorCount(eb,"MicroWarpPulseAbilityA"));
    rec("fast",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropMovementSpeedCurrent,c_unitPropCurrent)*100.0));
    ask("off",Order(AbilityCommand("MicroWarpPulseA",1)));
    Wait(0.5,c_timeGame);
    rec("ended",UnitBehaviorCount(eb,"MicroWarpPulseAbilityA"));
    UnitIssueOrder(eb,Order(AbilityCommand("stop",0)),c_orderQueueReplace);
    BankSave(ebBank);
    Wait(2.0,c_timeGame);
    flag("preBase",UnitBehaviorEnabled(eb,"BaseUpgradeEffect"));
    cast("field",Order(AbilityCommand("SadisticTranscendence",0)));
    flag("fieldBase",UnitBehaviorEnabled(eb,"BaseUpgradeEffect"));
    ask("fieldBuy",Order(AbilityCommand("LinearUpgradesBHWRH",2)));
    Wait(2.0,c_timeGame);
    rec("fieldLevel",TechTreeUpgradeCount(1,"HybridALLLinearUpgrade8",c_techCountCompleteOnly));
    Wait(19.0,c_timeGame);
    loc=UnitGetPosition(eb);
    target=PointWithOffset(loc,8.0,0.0);
    cast("sight",OrderTargetingPoint(AbilityCommand("SightofAmon",0),PointWithOffset(loc,32.0,0.0)));
    Wait(5.5,c_timeGame);
    rec("seen",ebCount("SightofAmon"));
    cast("tunnel",OrderTargetingPoint(AbilityCommand("VoidTunnelOpening",0),PointWithOffset(loc,18.0,0.0)));
    Wait(5.0,c_timeGame);
    rec("portal",ebCount("VoidTunnelTransitA")+ebCount("VoidTunnelTransitB"));
    cast("tear",OrderTargetingPoint(AbilityCommand("VoidTear",0),PointWithOffset(UnitGetPosition(eb),0.0,-12.0)));
    Wait(11.0,c_timeGame);
    rec("summon",ebCount("VoidRiftTransitSLAYER"));
    cast("blast",OrderTargetingPoint(AbilityCommand("HeavyPsiBlastHNEM",0),target));
    Wait(2.0,c_timeGame);
    obj=UnitGroupUnit(UnitCreate(1,"AsteroidSmallType1",c_unitCreateIgnoreBirth|c_unitCreateIgnorePlacement,0,target,0.0),1);
    Wait(1.0,c_timeGame);
    cast("rock",OrderTargetingUnit(AbilityCommand("GreaterTelekineticMove",0),obj));
    Wait(2.5,c_timeGame);
    rec("ownRock",UnitGetOwner(obj));
    rec("rockBuff",UnitBehaviorCount(obj,"GreaterTelekineticMove"));
    Wait(32.0,c_timeGame);
    loc=UnitGetPosition(eb);
    cast("jump",OrderTargetingPoint(AbilityCommand("QuantumLeap",0),PointWithOffset(loc,12.0,0.0)));
    Wait(3.0,c_timeGame);
    rec("distance",FixedToInt(DistanceBetweenPoints(loc,UnitGetPosition(eb))));
    if(@SACRIFICE@){
        cast("sac",Order(AbilityCommand("DarkSacrificeB",0)));
        rec("sacBuff",UnitBehaviorCount(eb,"DarkSacrifice"));
    }else{
        flag("beforeEnd",UnitIsAlive(eb));
        flag("limited",UnitBehaviorEnabled(eb,"BaseAntiUltimateLimiterEffect"));
        cast("end",Order(AbilityCommand("TheEnd",0)));
        rec("endBuff",UnitBehaviorCount(eb,"TheEndDischarge"));
    }
    rec("done",1);
    BankSave(ebBank);
    return true;
}
'''
if __name__=='__main__':
    ar=src()
    ch=build(ar)
    n=ET.fromstring(block(get(ch,ar,'Abil'),'CAbilResearch','SA3Buy09'))
    buy=''.join(f'buy({i},"{e.get("Upgrade")}");' for i,e in enumerate(n.findall('InfoArray'),1))
    fixture=body.replace(b'@BUY@',buy.encode()).replace(b'@SACRIFICE@',b'true' if '--sacrifice' in sys.argv else b'false')
    laboratory(sys.argv[1],probe(ch.pop(code),fixture,38),ar,ch)
