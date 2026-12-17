"""F09 offline rift regression, no catalog edits.

Build via rift_test.py RiftA. In an independent client run play.py RiftA
608 816 920 1040 1170 1300 1664 2016 2280 2560 3184 with FLEET_ACTIONS=64:-tf yes.
The fixture replenishes resources before a normal research purchase. Both
deaths are controlled, all rifts and returning flagships must be game-created.
"""
import sys
from fleet.integrate import src,build,code,laboratory,probe

body = br'''
bank sa3RiftLog;
void rec(string key,int n){BankValueSetFromInt(sa3RiftLog,"Test",key,n);}
void flag(string key,bool b){if(b){rec(key,1);}else{rec(key,0);}}
int riftCount(string kind){
    return UnitGroupCount(UnitGroup(kind,1,RegionEntireMap(),UnitFilter(0,0,0,0),0),c_unitCountAlive);
}
unit riftFind(string kind){
    unitgroup group=UnitGroup(kind,1,RegionEntireMap(),UnitFilter(0,0,0,0),0);
    int i;
    unit candidate;
    for(i=1;i<=UnitGroupCount(group,c_unitCountAll);i+=1){
        candidate=UnitGroupUnit(group,i);
        if(candidate!=null && UnitIsAlive(candidate)){return candidate;}
    }
    return null;
}
void riftState(string key){
    unit dock=SA3_TrialBase(1);
    unit live=riftFind("EbonyTerror");
    abilcmd train=AbilityCommand("SA3TestYard",8);
    int team;
    int slot;
    bool registered=false;
    for(team=1;team<=2;team+=1){
        for(slot=1;slot<=6;slot+=1){
            if(AsymmetricKeyAlgorithm.Il1l111I[team][slot]==1 && live!=null && DefaultResourceRegeneration.lII1l1lI[team][slot]==live){registered=true;}
        }
    }
    rec(key+"Hull",riftCount("EbonyTerror"));
    rec(key+"Rift",riftCount("VoidRiftTransitHWRH"));
    rec(key+"Wrong",riftCount("WraithArmada"));
    rec(key+"Choice",SA3_TrialChoice[1]);
    rec(key+"Lives",PlayerGetPropertyInt(1,c_playerPropCustom));
    rec(key+"Lock",TechTreeUpgradeCount(1,"LOCKFLAGSHIPSA3Trial",c_techCountCompleteOnly));
    rec(key+"RiftTech",TechTreeUpgradeCount(1,"SA3EbonyRift",c_techCountCompleteOnly));
    flag(key+"Pilot",live!=null && live==SA3_TrialHull[1]);
    flag(key+"Roster",registered);
    flag(key+"Select",SA3_TrialCanSelect(1,9));
    flag(key+"Yard",UnitOrderIsValid(dock,Order(train)));
    flag(key+"Visible",!UnitCheckAbilCmdState(dock,train,c_cmdStateHidden));
    flag(key+"Other",UnitOrderIsValid(dock,Order(AbilityCommand("SA3TestYard",2))));
    BankSave(sa3RiftLog);
}
bool SA3_BallotTest(bool tc,bool run){
    unit home=SA3_TrialBase(1);
    unit ship;
    unit portal;
    unit revived;
    int m;
    int g;
    int i;
    abilcmd yard=AbilityCommand("SA3TestYard",8);
    abilcmd buy=AbilityCommand("SA3Buy09",1);
    abilcmd call=AbilityCommand("ResurrectWraith",0);
    if(!run || GameIsOnline() || !sa3SoloStart || home==null){return true;}
    sa3RiftLog=InputManager[1].l1lIlIlI;
    flag("voted",SA3_TestFleetOn);
    flag("ordered",UnitIssueOrder(home,Order(yard),c_orderQueueReplace));
    BankSave(sa3RiftLog);
    Wait(23.0,c_timeGame);
    ship=riftFind("EbonyTerror");
    riftState("initial");
    if(ship==null){return true;}
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,10000);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,10000);
    UnitSetPropertyFixed(ship,c_unitPropEnergy,UnitGetPropertyFixed(ship,c_unitPropEnergyMax,c_unitPropCurrent));
    UnitSetPropertyFixed(ship,c_unitPropShields,UnitGetPropertyFixed(ship,c_unitPropShieldsMax,c_unitPropCurrent));
    UnitSetPropertyFixed(ship,c_unitPropLife,UnitGetPropertyFixed(ship,c_unitPropLifeMax,c_unitPropCurrent));
    flag("base",UnitBehaviorEnabled(ship,"BaseUpgradeEffect"));
    flag("buyVisible",!UnitCheckAbilCmdState(ship,buy,c_cmdStateHidden));
    flag("buyValid",UnitOrderIsValid(ship,Order(buy)));
    flag("bought",UnitIssueOrder(ship,Order(buy),c_orderQueueReplace));
    Wait(0.1875,c_timeGame);
    rec("costM",10000-PlayerGetPropertyInt(1,c_playerPropMinerals));
    rec("costG",10000-PlayerGetPropertyInt(1,c_playerPropVespene));
    Wait(2.8125,c_timeGame);
    rec("tech",TechTreeUpgradeCount(1,"HybridALLAbilityVoidEnergySurge",c_techCountCompleteOnly));
    flag("passive",UnitBehaviorEnabled(ship,"DetonationVoidRiftDeathHWRH"));
    BankSave(sa3RiftLog);
    UnitKill(ship);
    Wait(1.0,c_timeGame);
    riftState("dead");
    portal=riftFind("VoidRiftTransitHWRH");
    if(portal==null){return true;}
    flag("hasCall",UnitAbilityExists(portal,"ResurrectWraith"));
    flag("startCD",UnitCheckAbilCmdState(portal,call,c_cmdStateCooldown));
    for(i=0;i<20 && UnitCheckAbilCmdState(portal,call,c_cmdStateCooldown);i+=1){
        Wait(1.0,c_timeGame);
    }
    Wait(1.0,c_timeGame);
    rec("waited",i);
    riftState("ready");
    flag("callVisible",!UnitCheckAbilCmdState(portal,call,c_cmdStateHidden));
    flag("callValid",UnitOrderIsValid(portal,Order(call)));
    m=PlayerGetPropertyInt(1,c_playerPropMinerals);
    g=PlayerGetPropertyInt(1,c_playerPropVespene);
    flag("called",UnitIssueOrder(portal,Order(call),c_orderQueueReplace));
    Wait(0.1875,c_timeGame);
    rec("callM",m-PlayerGetPropertyInt(1,c_playerPropMinerals));
    rec("callG",g-PlayerGetPropertyInt(1,c_playerPropVespene));
    Wait(3.8125,c_timeGame);
    riftState("back");
    revived=riftFind("EbonyTerror");
    if(revived==null || revived==ship || !UnitIsAlive(revived)){return true;}
    flag("newBody",true);
    rec("backTech",TechTreeUpgradeCount(1,"HybridALLAbilityVoidEnergySurge",c_techCountCompleteOnly));
    // Attempt a second F09 purchase while alive. This command can be accepted
    // by the API despite failing validation, so also observe queue and cost.
    flag("dupIssue",UnitIssueOrder(home,Order(yard),c_orderQueueAddToEnd));
    Wait(1.0,c_timeGame);
    flag("dupQueued",UnitQueueItemGet(home,1,1)!="");
    Wait(21.0,c_timeGame);
    riftState("dup");
    if(!UnitIsAlive(revived) || riftCount("EbonyTerror")!=1){return true;}
    // A second death tests the opposite choice: let the 45s portal expire.
    UnitKill(revived);
    Wait(1.0,c_timeGame);
    riftState("second");
    Wait(47.0,c_timeGame);
    riftState("elapsed");
    flag("rebuilt",UnitIssueOrder(home,Order(yard),c_orderQueueReplace));
    Wait(23.0,c_timeGame);
    riftState("final");
    rec("done",1);
    BankSave(sa3RiftLog);
    return true;
}
'''
if __name__ == '__main__':
    ar=src()
    ch=build(ar)
    laboratory(sys.argv[1],probe(ch.pop(code),body,38),ar,ch)
