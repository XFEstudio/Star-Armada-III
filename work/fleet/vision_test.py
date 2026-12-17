"""Isolated local vision assay. Real F07 order, followed by a transfer test per hull."""
from fleet.integrate import *
from fleet.base import *
body=br"""
bank sa3Proof;
void sightRec(string key,int n){BankValueSetFromInt(sa3Proof,"Test",key,n);}
bool SA3_BallotTest(bool c,bool a){
    int i;
    int k;
    int pass;
    int visible;
    int scan;
    int farCount;
    unit ship;
    unit dummy;
    string kind;
    point loc;
    point target;
    string key;
    if(!a || GameIsOnline() || !sa3SoloStart){return true;}
    sa3Proof=InputManager[1].l1lIlIlI;
    if(!UnitIssueOrder(SA3_TrialBase(1),Order(AbilityCommand("SA3TestYard",6)),c_orderQueueAddToEnd)){return false;}
    Wait(42.0,c_timeGame);
    ship=SA3_TrialHull[1];
    sightRec("choice",SA3_TrialChoice[1]);
    for(k=0;k<16;k+=1){
        i=k;
        if(k==0){i=7;}
        if(k==7){i=16;}
        key="F"+IntToString(i);
        if(i==16){kind="AdvancedAssimillatorDrone";}else{kind=SA3_TrialType(i);}
        loc=Point(90.0,158.0);
        for(scan=0;scan<20;scan+=1){
            loc=Point(74.0+IntToFixed(scan%5)*26.0,82.0+IntToFixed(scan/5)*24.0);
            target=PointWithOffset(loc,8.0,0.0);
            if(!VisIsVisibleForPlayer(1,loc) && !VisIsVisibleForPlayer(1,target)){break;}
        }
        sightRec(key+"scan",scan);
        if(k==0){
            CameraPan(1,loc,0.0,0.0,0.0,false);
            Wait(1.0,c_timeGame);
            UnitSetPosition(ship,loc,false);
        }else{
            ship=UnitGroupUnit(UnitCreate(1,kind,c_unitCreateIgnoreBirth | c_unitCreateIgnorePlacement,1,loc,0.0),1);
        }
        UnitSetState(ship,c_unitStateMoveSuppressed,true);
        UnitSetState(ship,c_unitStateInvulnerable,true);
        dummy=UnitGroupUnit(UnitCreate(1,"HeavyBattlecruiser",c_unitCreateIgnoreBirth | c_unitCreateIgnorePlacement,14,target,0.0),1);
        UnitSetState(dummy,c_unitStateMoveSuppressed,true);
        UnitSetState(dummy,c_unitStateInvulnerable,true);
        Wait(1.0,c_timeGame);
        visible=0;
        farCount=0;
        for(pass=0;pass<16;pass+=1){
            if(VisIsVisibleForPlayer(1,UnitGetPosition(dummy))){visible+=1;}
            if(VisIsVisibleForPlayer(1,PointWithOffset(loc,14.0,0.0))){farCount+=1;}
            Wait(0.125,c_timeGame);
        }
        sightRec(key+"vis",visible);
        sightRec(key+"far",farCount);
        if(k==0){Wait(1.0,c_timeGame);}
        UnitRemove(dummy);
        UnitRemove(ship);
        Wait(1.5,c_timeGame);
        if(VisIsVisibleForPlayer(1,target)){sightRec(key+"after",1);}else{sightRec(key+"after",0);}
        BankSave(sa3Proof);
    }
    sightRec("done",1);
    BankSave(sa3Proof);
    return true;
}
"""
if __name__=='__main__':
 ar=mpyq.MPQArchive(str(folder/sys.argv[2]/dst))
 laboratory(sys.argv[1],probe(ar.read_file(code),body,38),ar,{})
