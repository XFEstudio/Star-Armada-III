"""Local only. Exercise an unmodified candidate's panels and movement."""
from fleet.integrate import *
from fleet.hulls import get
from xml.etree import ElementTree as ET
body=br'''
bank panelProof;
void note(string name,int n){BankValueSetFromInt(panelProof,"Test",name,n);}
bool SA3_BallotTest(bool tc,bool run){
    int panel;
    int i;
    unit s;
    int available=0;
    if(!run || GameIsOnline() || !sa3SoloStart){return true;}
    panelProof=InputManager[1].l1lIlIlI;
    UnitIssueOrder(SA3_TrialBase(1),Order(AbilityCommand("SA3TestYard",@INDEX@)),c_orderQueueAddToEnd);
    Wait(@WAIT@,c_timeGame);
    s=SA3_TrialHull[1];
    if(s==null){return false;}
    note("id",SA3_TrialChoice[1]);
    UnitClearSelection(1);
    UnitSelect(s,1,true);
    panel=DialogControlHookupStandard(c_triggerControlTypeCommandPanel,"UIContainer/ConsoleUIContainer/CommandPanel");
    Wait(6.0,c_timeGame);
    if(SA3_TrialChoice[1]==9){
        UnitSetPosition(s,Point(174.0,145.0),false);
        CameraPan(1,UnitGetPosition(s),0.0,0.0,0.0,false);
        Wait(52.0,c_timeGame);
        note("cd",FixedToInt(UnitGetCooldown(s,"MicroWarpPulseALLA")));
        UnitIssueOrder(s,OrderTargetingPoint(AbilityCommand("move",0),Point(174.0,205.0)),c_orderQueueReplace);
        Wait(1.5,c_timeGame);
        note("speed",FixedToInt(100.0*UnitGetPropertyFixed(s,c_unitPropMovementSpeedCurrent,c_unitPropCurrent)));
        if(UnitOrderIsValid(s,Order(AbilityCommand("MicroWarpPulseA",0)))){note("ready",1);}
        UnitIssueOrder(s,Order(AbilityCommand("MicroWarpPulseA",0)),c_orderQueueReplace);
        Wait(1.5,c_timeGame);
        note("warp",UnitBehaviorCount(s,"MicroWarpPulseAbilityA"));
        note("fast",FixedToInt(100.0*UnitGetPropertyFixed(s,c_unitPropMovementSpeedCurrent,c_unitPropCurrent)));
        Wait(3.0,c_timeGame);
        UnitIssueOrder(s,Order(AbilityCommand("MicroWarpPulseA",1)),c_orderQueueReplace);
        Wait(0.5,c_timeGame);
        note("after",UnitBehaviorCount(s,"MicroWarpPulseAbilityA"));
    }else{
        libNtve_gf_SetDialogItemSubmenu(panel,"0002",PlayerGroupSingle(1));
        Wait(5.0,c_timeGame);
        libNtve_gf_SetDialogItemSubmenu(panel,"@RES@",PlayerGroupSingle(1));
        for(i=0;i<8;i+=1){
            if(!UnitCheckAbilCmdState(s,AbilityCommand("TrainResourceManagementAndJettisonNeutral",i),c_cmdStateHidden)){available+=1;}
        }
        note("convertedButtons",available);
        Wait(8.0,c_timeGame);
        libNtve_gf_SetDialogItemSubmenu(panel,"0009",PlayerGroupSingle(1));
        Wait(9.0,c_timeGame);
    }
    note("done",1);
    BankSave(panelProof);
    return true;
}
'''
if __name__=='__main__':
    ar=mpyq.MPQArchive(str(folder/sys.argv[2]/dst))
    n=int(sys.argv[3])
    assert n in (9,10)
    res=ET.fromstring(get({},ar,'Unit')).find("*[@id='Malignancy']/CardLayouts[@CardId='0002']/LayoutButtons[@Face='NeutralSubMenuResourceManagement']").get("SubmenuCardId")
    script=body.replace(b'@INDEX@',str(n-1).encode()).replace(b'@RES@',res.encode()).replace(b'@WAIT@',b'22.0' if n==9 else b'27.0')
    laboratory(sys.argv[1],probe(ar.read_file(code),script,38),ar,{})
