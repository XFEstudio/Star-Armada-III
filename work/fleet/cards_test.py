from fleet.integrate import *
from fleet.cards import PAGES
import sys
def create(label,candidate=None):
 if candidate:
  ar=mpyq.MPQArchive(str(folder/candidate/dst))
  ch={code:ar.read_file(code)}
 else:
  ar=src();ch=build(ar)
 pages=[4,12,2,3,7,10,11,13]
 steps=''.join('libNtve_gf_SetDialogItemSubmenu(panel,"%04d",PlayerGroupSingle(1));Wait(2.0,c_timeGame);'%p for p in pages)
 body=br"""
bank sa3Proof;
void rec(string name,int n){BankValueSetFromInt(sa3Proof,"Test",name,n);}
void flag(string key,bool ok){if(ok){rec(key,1);}else{rec(key,0);}}
bool SA3_BallotTest(bool c,bool a){
    unit home=SA3_TrialBase(1);
    unit u;
    int i;
    int panel;
    int avail=0;
    abilcmd cmd=AbilityCommand("TrainFlagshipDockTerranUmojan",2);
    order o=Order(cmd);
    if(!a || GameIsOnline() || !sa3SoloStart || home==null){return true;}
    sa3Proof=InputManager[1].l1lIlIlI;
    UnitClearSelection(1);
    UnitSelect(home,1,true);
    Wait(1.0,c_timeGame);
    panel=DialogControlHookupStandard(c_triggerControlTypeCommandPanel,"UIContainer/ConsoleUIContainer/CommandPanel");
    rec("panel",panel);
    flag("voted",SA3_TestFleetOn);
    rec("access",TechTreeUpgradeCount(1,"SA3TrialAccess",c_techCountCompleteOnly));
    rec("before",TechTreeUpgradeCount(1,"FlagshipSelected",c_techCountQueuedOrBetter));
    flag("native",UnitAbilityExists(home,"TrainFlagshipDockTerranUmojan"));
    flag("hidden",UnitCheckAbilCmdState(home,cmd,c_cmdStateHidden));
    flag("disabled",UnitCheckAbilCmdState(home,cmd,c_cmdStateDisabled));
    flag("valid",UnitOrderIsValid(home,o));
    flag("regular",UnitOrderIsValid(home,Order(AbilityCommand("TrainFlagshipDockTerranDominion",1))));
    rec("lives",PlayerGetPropertyInt(1,c_playerPropCustom));
    for(i=0;i<15;i+=1){
        if(!UnitCheckAbilCmdState(home,AbilityCommand("SA3TestYard",i),c_cmdStateHidden) && UnitOrderIsValid(home,Order(AbilityCommand("SA3TestYard",i)))){avail+=1;}
    }
    rec("ready",avail);
    BankSave(sa3Proof);
    @PAGES@
    flag("ordered",UnitIssueOrder(home,o,c_orderQueueAddToEnd));
    Wait(0.5,c_timeGame);
    rec("after",PlayerGetPropertyInt(1,c_playerPropCustom));
    flag("queued",UnitQueueItemGet(home,1,1)!="");
    if(UnitQueueItemGet(home,1,1)!=""){rec("firstTime",FixedToInt(UnitQueueItemTime(home,c_unitQueueTimeTotal,1)));}
    BankSave(sa3Proof);
    Wait(21.0,c_timeGame);
    rec("lock",TechTreeUpgradeCount(1,"LOCKFLAGSHIPAAD",c_techCountCompleteOnly));
    rec("warp",TechTreeUpgradeCount(1,"TerranALLAbilityWarpDrive",c_techCountCompleteOnly));
    rec("selected",TechTreeUpgradeCount(1,"FlagshipSelected",c_techCountCompleteOnly));
    u=UnitGroupUnit(UnitGroup("AdvancedAssimillatorDrone",1,RegionEntireMap(),UnitFilter(0,0,0,0),1),1);
    flag("alive",u!=null && UnitIsAlive(u));
    flag("duplicate",UnitOrderIsValid(home,o));
    flag("switch",UnitOrderIsValid(home,Order(AbilityCommand("SA3TestYard",2))));
    flag("hashed",HashIterationCount[1]=="AAD");
    BankSave(sa3Proof);
    if(u!=null && UnitIsAlive(u)){
        Wait(3.0,c_timeGame);
        UnitKill(u);
        Wait(3.0,c_timeGame);
        flag("switchDead",UnitOrderIsValid(home,Order(AbilityCommand("SA3TestYard",2))));
        flag("rebuild",UnitOrderIsValid(home,o));
        flag("again",UnitIssueOrder(home,o,c_orderQueueAddToEnd));
        Wait(0.5,c_timeGame);
        if(UnitQueueItemGet(home,1,1)!=""){rec("againTime",FixedToInt(UnitQueueItemTime(home,c_unitQueueTimeTotal,1)));}
        Wait(21.5,c_timeGame);
        rec("end",PlayerGetPropertyInt(1,c_playerPropCustom));
        flag("rebuilt",TechTreeUnitCount(1,"AdvancedAssimillatorDrone",c_techCountCompleteOnly)==1);
    }else if(!SA3_TestFleetOn){
        UnitIssueOrder(home,Order(AbilityCommand("SA3TestYard",9)),c_orderQueueAddToEnd);
        Wait(1.0,c_timeGame);
        flag("blocked",UnitQueueItemGet(home,1,1)=="" && PlayerGetPropertyInt(1,c_playerPropCustom)==5);
        UnitIssueOrder(home,Order(AbilityCommand("TrainFlagshipDockTerranDominion",1)),c_orderQueueAddToEnd);
        Wait(23.0,c_timeGame);
        flag("normalBuilt",TechTreeUnitCount(1,"MinotaurBattlecruiser",c_techCountCompleteOnly)==1);
    }
    rec("done",1);
    BankSave(sa3Proof);
    return true;
}
""".replace(b'@PAGES@',steps.encode())
 laboratory(label,probe(ch.pop(code),body,38),ar,ch)
if __name__=='__main__':create(*sys.argv[1:])
