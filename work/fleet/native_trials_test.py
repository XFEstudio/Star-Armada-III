"""Offline fixtures. Reuse original orders, vote and registration, never publish these copies."""
from fleet.base import code, dst, folder, laboratory, mpyq, probe
from fleet.native_trials import ROUTES
import sys

PROBE = br'''
bank SA3NativeLog;
void nv(string name,int n){BankValueSetFromInt(SA3NativeLog,"Test",name,n);}
void nf(string name,bool on){if(on){nv(name,1);}else{nv(name,0);}}
unit findTrialHull(string id){
    return UnitGroupUnit(UnitGroup(id,1,RegionEntireMap(),UnitFilter(0,0,0,0),1),1);
}
bool canTrainNative(unit h,abilcmd cmd){
    return !UnitCheckAbilCmdState(h,cmd,c_cmdStateHidden) && !UnitCheckAbilCmdState(h,cmd,c_cmdStateDisabled) && UnitOrderIsValid(h,Order(cmd));
}
void nvCards(unit h,string prefix){
    nf(prefix+"EP",canTrainNative(h,AbilityCommand("TrainQuantumGateSec",13)));
    nf(prefix+"HSOA",canTrainNative(h,AbilityCommand("TrainQuantumGateProtossKhalai",6)));
    nf(prefix+"QN",canTrainNative(h,AbilityCommand("TrainHiveNestZergSwarm",10)));
    nf(prefix+"other",canTrainNative(h,AbilityCommand("SA3TestYard",0)));
    nf(prefix+"regular",canTrainNative(h,AbilityCommand("TrainFlagshipDockTerranDominion",1)));
    BankSave(SA3NativeLog);
}
bool SA3_BallotTest(bool tc,bool run){
    unit home=SA3_TrialBase(1);
    unit body;
    int i;
    int n;
    int panel;
    abilcmd cmd=AbilityCommand("@TRAIN@",@INDEX@);
    abilcmd call=AbilityCommand("CallinSpearofAdun",0);
    string hull="@HULL@";
    string key="@LOCK@";
    point loc;
    if(!run || GameIsOnline() || !sa3SoloStart || home==null){return true;}
    SA3NativeLog=InputManager[1].l1lIlIlI;
    nf("yes",SA3_TestFleetOn);
    nvCards(home,"before");
    if(key!="EP"){
        nf("moduleOrder",UnitIssueOrder(home,Order(AbilityCommand("TrainCommanderStructures",1)),c_orderQueueAddToEnd));
        Wait(0.5,c_timeGame);
        nf("moduleQueue",UnitQueueItemGet(home,1,1)!="");
        for(i=0;i<25 && TechTreeUpgradeCount(1,"TEAMCOMMANDER",c_techCountCompleteOnly)==0;i+=1){
            Wait(1.0,c_timeGame);
        }
        nv("moduleTime",i);
        Wait(1.0,c_timeGame);
    }
    nv("commander",TechTreeUpgradeCount(1,"TEAMCOMMANDER",c_techCountCompleteOnly));
    nv("lives",PlayerGetPropertyInt(1,c_playerPropCustom));
    nvCards(home,"open");
    UnitClearSelection(1);
    UnitSelect(home,1,true);
    panel=DialogControlHookupStandard(c_triggerControlTypeCommandPanel,"UIContainer/ConsoleUIContainer/CommandPanel");
    if(key=="EP"){libNtve_gf_SetDialogItemSubmenu(panel,"0007",PlayerGroupSingle(1));}
    else{libNtve_gf_SetDialogItemSubmenu(panel,"0016",PlayerGroupSingle(1));}
    Wait(4.0,c_timeGame);
    nf("ordered",UnitIssueOrder(home,Order(cmd),c_orderQueueAddToEnd));
    Wait(0.5,c_timeGame);
    nf("queued",UnitQueueItemGet(home,1,1)!="");
    if(UnitQueueItemGet(home,1,1)!=""){nv("duration",FixedToInt(UnitQueueItemTime(home,c_unitQueueTimeTotal,1)));}
    nv("paid",PlayerGetPropertyInt(1,c_playerPropCustom));
    BankSave(SA3NativeLog);
    if(!SA3_TestFleetOn){return true;}
    for(i=0;i<70 && findTrialHull(hull)==null;i+=1){Wait(1.0,c_timeGame);}
    body=findTrialHull(hull);
    if(body==null){nv("missing",1);BankSave(SA3NativeLog);return true;}
    Wait(1.0,c_timeGame);
    nv("lock",TechTreeUpgradeCount(1,"LOCKFLAGSHIP"+key,c_techCountCompleteOnly));
    nf("registered",HashIterationCount[1]==key);
    nvCards(home,"live");
    if(key=="HSOA"){
        nf("inBase",canTrainNative(body,call));
        UnitSetPosition(body,Point(108.0,148.0),false);
        UnitClearSelection(1);
        UnitSelect(body,1,true);
        CameraPan(1,UnitGetPosition(body),0.0,0.0,0.0,false);
        Wait(4.0,c_timeGame);
        nf("inSpace",canTrainNative(body,call));
        nv("baseBuff",UnitBehaviorCount(body,"BaseUpgradeEffect"));
        nv("commandBuff",UnitBehaviorCount(body,"NewCommanderControlDisplay"));
        nv("callCD",FixedToInt(UnitGetCooldown(body,"AbilityBuildHSOA")));
        BankSave(SA3NativeLog);
        for(i=0;i<126 && UnitCheckAbilCmdState(body,call,c_cmdStateCooldown);i+=1){Wait(1.0,c_timeGame);}
        nf("call",UnitIssueOrder(body,Order(call),c_orderQueueReplace));
        Wait(1.0,c_timeGame);
        nv("deployed",PlayerGetPropertyInt(1,c_playerPropCustom));
        nf("consumed",!UnitIsAlive(body));
        body=findTrialHull("SpearOfAdun");
        nf("spear",body!=null);
        BankSave(SA3NativeLog);
        if(body==null){return true;}
    }
    nv("selected",TechTreeUpgradeCount(1,"FlagshipSelected",c_techCountCompleteOnly));
    if(key=="EP"){
        nv("damageBefore",FixedToInt(StringToFixed(CatalogFieldValueGet(c_gameCatalogEffect,"PrototypeFlakBatteryDamage","Amount",1))));
        nv("rangeBefore",FixedToInt(StringToFixed(CatalogFieldValueGet(c_gameCatalogWeapon,"PrototypeFlakBattery20","Range",1))));
        nf("attackOrder",UnitIssueOrder(body,Order(AbilityCommand("LinearUpgradesAPEP",1)),c_orderQueueAddToEnd));
        Wait(2.0,c_timeGame);
        nf("sensorsOrder",UnitIssueOrder(body,Order(AbilityCommand("ExponentialUpgradesPHBC",2)),c_orderQueueAddToEnd));
        Wait(2.0,c_timeGame);
        nv("damageAfter",FixedToInt(StringToFixed(CatalogFieldValueGet(c_gameCatalogEffect,"PrototypeFlakBatteryDamage","Amount",1))));
        nv("rangeAfter",FixedToInt(StringToFixed(CatalogFieldValueGet(c_gameCatalogWeapon,"PrototypeFlakBattery20","Range",1))));
        BankSave(SA3NativeLog);
    }
    UnitSetState(body,c_unitStateMoveSuppressed,true);
    loc=Point(112.0,148.0);
    UnitSetPosition(body,loc,false);
    CameraPan(1,loc,0.0,0.0,0.0,false);
    UnitClearSelection(1);
    UnitSelect(body,1,true);
    Wait(2.0,c_timeGame);
    n=0;
    for(i=0;i<16;i+=1){
        if(VisIsVisibleForPlayer(1,PointWithOffset(UnitGetPosition(body),8.0,0.0))){n+=1;}
        Wait(0.125,c_timeGame);
    }
    nv("vision",n);
    nvCards(home,"after");
    UnitKill(body);
    Wait(5.0,c_timeGame);
    nvCards(home,"dead");
    nv("remaining",PlayerGetPropertyInt(1,c_playerPropCustom));
    nf("reordered",UnitIssueOrder(home,Order(cmd),c_orderQueueAddToEnd));
    Wait(1.0,c_timeGame);
    nf("requeued",UnitQueueItemGet(home,1,1)!="");
    BankSave(SA3NativeLog);
    return true;
}
'''


def make(label, base, key, changes=None):
    _, train, index, hull = ROUTES[key]
    body = PROBE
    for name,val in dict(TRAIN=train,INDEX=index-1,HULL=hull,LOCK=key).items():
        body=body.replace(('@'+name+'@').encode(),str(val).encode())
    ar=mpyq.MPQArchive(str(folder/base/dst))
    laboratory(label,probe(ar.read_file(code),body,38),ar,changes or {})


if __name__=='__main__':
    make(*sys.argv[1:])
