from fleet.integrate import *
from fleet.economy import TIME_SOURCES
def create(label,index):
 ar=src();ch=build(ar)
 s=br'''
bank sa3Proof;
void sa3Log(string name,int n){
    BankValueSetFromInt(sa3Proof,"Test",name,n);
    BankSave(sa3Proof);
}
bool SA3_BallotTest(bool c,bool a){
    int i=@;
    unit u;
    unit baseDock=SA3_TrialBase(1);
    order cmd=Order(AbilityCommand("SA3TestYard",i-1));
    sa3Proof=InputManager[1].l1lIlIlI;
    sa3Log("at",1);
    if(SA3_TestFleetOn){sa3Log("vote",1);}
    if(baseDock!=null){sa3Log("base",1);}
    if(UnitAbilityExists(baseDock,"SA3TestYard")){sa3Log("has",1);}
    if(TechTreeAbilityIsAllowed(1,AbilityCommand("SA3TestYard",i-1))){sa3Log("allowed",1);}
    sa3Log("unlock",TechTreeUpgradeCount(1,"SA3TrialAccess",c_techCountCompleteOnly));
    sa3Log("lives",PlayerGetPropertyInt(1,c_playerPropCustom));
    if(HashIterationCount[1]!=""){sa3Log("hash",1);}
    if(UnitOrderIsValid(baseDock,cmd)){sa3Log("valid",1);}
    if(SA3_TrialCanSelect(1,i)){sa3Log("select",1);}
    if(SA3_TrialOrder(1,i)){sa3Log("ordered",1);}
    Wait(0.5,c_timeGame);
    sa3Log("after",PlayerGetPropertyInt(1,c_playerPropCustom));
    if(UnitQueueItemGet(baseDock,1,1)!=""){sa3Log("queued",1);}
    Wait(@TIME@,c_timeGame);
    sa3Log("choice",SA3_TrialChoice[1]);
    u=SA3_TrialHull[1];
    if(u!=null && UnitIsAlive(u)){sa3Log("alive",1);}
    sa3Log("selected",TechTreeUpgradeCount(1,"FlagshipSelected",c_techCountCompleteOnly));
    if(SA3_TrialCanSelect(1,i)){sa3Log("possibleDuplicate",1);}
    if(SA3_TrialCanSelect(1,3)){sa3Log("switch",1);}
    sa3Log("done",1);
    return true;
}
'''.replace(b'@TIME@',str(TIME_SOURCES[index-1][2]+2).encode()+b'.0').replace(b'@',str(index).encode())
 laboratory(label,probe(ch.pop(code),s,38),ar,ch)
if __name__=='__main__':create(sys.argv[1],int(sys.argv[2]))
