"""Local F15 research and zero-life rebuild check. Does not start SC2.

carrier_test.py CarrierA [candidate_folder] builds the isolated copy.
For play.py set FLEET_ACTIONS=64:-tf yes. Suggested observation loops:
608 632 1552 1600 1648 1712 1808 2496 (queue only), then 6600 7360
for the completed reconstruction. The script never skips a build delay.
"""
from fleet.integrate import *

body=br'''
bank pccBank;
void pccRec(string k,int n){BankValueSetFromInt(pccBank,"Test",k,n);}
void pccFlag(string k,bool v){if(v){pccRec(k,1);}else{pccRec(k,0);}}
int pccLives(){return PlayerGetPropertyInt(1,c_playerPropCustom);}
void pccQueue(unit home,string key){
    pccRec(key+"Lives",pccLives());
    pccRec(key+"Count",UnitQueueItemCount(home,1));
    pccFlag(key+"Queued",UnitQueueItemGet(home,1,1)!="");
    if(UnitQueueItemGet(home,1,1)!=""){
        pccRec(key+"Total",FixedToInt(UnitQueueItemTime(home,c_unitQueueTimeTotal,1)));
        pccRec(key+"ElapsedX10",FixedToInt(10.0*UnitQueueItemTime(home,c_unitQueueTimeElapsed,1)));
        pccRec(key+"RemainingX10",FixedToInt(10.0*UnitQueueItemTime(home,c_unitQueueTimeRemaining,1)));
    }
    BankSave(pccBank);
}
bool SA3_BallotTest(bool tc,bool run){
    unit home=SA3_TrialBase(1);
    unit ship;
    unit rebuilt;
    abilcmd buildCmd=AbilityCommand("SA3TestYard",14);
    abilcmd techCmd=AbilityCommand("AbilityBuyPCC",4);
    int i;
    int m;
    int g;
    int lives;
    int bountyM;
    int bountyG;
    bool accepted=false;
    if(!run || GameIsOnline() || !sa3SoloStart || home==null){return true;}
    pccBank=InputManager[1].l1lIlIlI;
    pccFlag("vote",SA3_TestFleetOn);
    pccRec("initialLives",pccLives());
    pccFlag("build",UnitIssueOrder(home,Order(buildCmd),c_orderQueueAddToEnd));
    Wait(0.5,c_timeGame);
    pccQueue(home,"first");
    Wait(58.5,c_timeGame);
    pccQueue(home,"beforeBirth");
    Wait(3.0,c_timeGame);
    ship=SA3_TrialHull[1];
    pccRec("choice",SA3_TrialChoice[1]);
    pccFlag("alive",ship!=null && UnitIsAlive(ship) && UnitGetType(ship)=="CommandCarrier");
    BankSave(pccBank);
    if(ship==null || !UnitIsAlive(ship) || UnitGetType(ship)!="CommandCarrier"){return true;}
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,40000);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,40000);
    TechTreeUpgradeAddLevel(1,"ProtossALLLinearUpgrade10",25);
    Wait(0.75,c_timeGame);
    UnitSetPropertyFixed(ship,c_unitPropEnergy,UnitGetPropertyFixed(ship,c_unitPropEnergyMax,c_unitPropCurrent));
    pccRec("reactor",TechTreeUpgradeCount(1,"ProtossALLLinearUpgrade10",c_techCountCompleteOnly));
    pccRec("energy",FixedToInt(UnitGetPropertyFixed(ship,c_unitPropEnergy,c_unitPropCurrent)));
    pccRec("techBefore",TechTreeUpgradeCount(1,"ProtossDCMAbilityQuantumCyberImmortality",c_techCountCompleteOnly));
    pccFlag("atBase",UnitBehaviorEnabled(ship,"BaseUpgradeEffect"));
    pccFlag("visible",!UnitCheckAbilCmdState(ship,techCmd,c_cmdStateHidden));
    pccFlag("ready",UnitOrderIsValid(ship,Order(techCmd)));
    bountyM=UnitGetPropertyInt(ship,c_unitPropBountyMinerals,true);
    bountyG=UnitGetPropertyInt(ship,c_unitPropBountyVespene,true);
    pccRec("preM",bountyM);
    pccRec("preG",bountyG);
    m=PlayerGetPropertyInt(1,c_playerPropMinerals);
    g=PlayerGetPropertyInt(1,c_playerPropVespene);
    lives=pccLives();
    pccFlag("buy",UnitIssueOrder(ship,Order(techCmd),c_orderQueueReplace));
    Wait(0.1875,c_timeGame);
    pccRec("paidM",m-PlayerGetPropertyInt(1,c_playerPropMinerals));
    pccRec("paidG",g-PlayerGetPropertyInt(1,c_playerPropVespene));
    pccRec("paidLives",lives-pccLives());
    Wait(2.0625,c_timeGame);
    pccRec("tech",TechTreeUpgradeCount(1,"ProtossDCMAbilityQuantumCyberImmortality",c_techCountCompleteOnly));
    m=UnitGetPropertyInt(ship,c_unitPropBountyMinerals,true);
    g=UnitGetPropertyInt(ship,c_unitPropBountyVespene,true);
    pccRec("postM",m);
    pccRec("postG",g);
    pccRec("deltaM",m-bountyM);
    pccRec("deltaG",g-bountyG);
    pccFlag("duplicate",UnitOrderIsValid(home,Order(buildCmd)));
    BankSave(pccBank);
    UnitKill(ship);
    Wait(2.0,c_timeGame);
    pccFlag("dead",!UnitIsAlive(ship));
    pccRec("afterDeath",pccLives());
    PlayerModifyPropertyInt(1,c_playerPropCustom,c_playerPropOperSetTo,0);
    Wait(0.25,c_timeGame);
    pccQueue(home,"dead");
    pccFlag("otherHull",UnitOrderIsValid(home,Order(AbilityCommand("SA3TestYard",13))));
    pccFlag("visibleDead",!UnitCheckAbilCmdState(home,buildCmd,c_cmdStateHidden));
    for(i=0;i<=45;i+=1){
        if(UnitOrderIsValid(home,Order(buildCmd))){break;}
        Wait(1.0,c_timeGame);
    }
    pccRec("wait",i);
    pccFlag("valid",UnitOrderIsValid(home,Order(buildCmd)));
    pccRec("beforeOrder",pccLives());
    if(pccLives()==0){
        accepted=UnitIssueOrder(home,Order(buildCmd),c_orderQueueAddToEnd);
    }
    pccFlag("accepted",accepted);
    Wait(0.5,c_timeGame);
    pccQueue(home,"rebuild");
    Wait(3.0,c_timeGame);
    pccQueue(home,"progress");
    if(!accepted || UnitQueueItemGet(home,1,1)==""){return true;}
    Wait(295.5,c_timeGame);
    pccQueue(home,"late");
    Wait(3.0,c_timeGame);
    rebuilt=SA3_TrialHull[1];
    pccFlag("rebuilt",rebuilt!=null && rebuilt!=ship && UnitIsAlive(rebuilt) && UnitGetType(rebuilt)=="CommandCarrier");
    pccRec("complete",TechTreeUnitCount(1,"CommandCarrier",c_techCountCompleteOnly));
    pccRec("done",1);
    pccQueue(home,"end");
    return true;
}
'''

if __name__=='__main__':
    if len(sys.argv)>2:
        ar=mpyq.MPQArchive(str(folder/sys.argv[2]/dst))
        laboratory(sys.argv[1],probe(ar.read_file(code),body,38),ar,{})
    else:
        ar=src()
        ch=build(ar)
        laboratory(sys.argv[1],probe(ch.pop(code),body,38),ar,ch)
