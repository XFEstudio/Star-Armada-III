from fleet.integrate import *
s=br'''
bank sa3Proof;
void rec(string k,int n){BankValueSetFromInt(sa3Proof,"Test",k,n);BankSave(sa3Proof);}
int val(unit u,int prop){return FixedToInt(UnitGetPropertyFixed(u,prop,c_unitPropCurrent));}
bool SA3_BallotTest(bool tc,bool run){
    unit ship;
    unit target;
    int prev;
    int i;
    if(!run || GameIsOnline()){return true;}
    sa3Proof=InputManager[1].l1lIlIlI;
    if(SA3_TrialOrder(1,10)){rec("start",1);}
    Wait(26.0,c_timeGame);
    ship=SA3_TrialHull[1];
    if(ship==null || !UnitIsAlive(ship)){return false;}
    UnitSetPosition(ship,Point(66.0,208.0),false);
    target=UnitGroupUnit(UnitCreate(1,"ShadowMirage",c_unitCreateIgnoreBirth | c_unitCreateIgnorePlacement,2,Point(70.0,208.0),0.0),1);
    UnitSetState(target,c_unitStatePaused,true);
    DefaultResourceRegeneration.lII1l1lI[2][6]=target;
    PlayerSetAlliance(1,c_allianceIdPassive,2,true);
    PlayerSetAlliance(2,c_allianceIdPassive,1,true);
    UnitSetPropertyFixed(target,c_unitPropShields,2000.0);
    UnitSetPropertyFixed(target,c_unitPropEnergy,100.0);
    prev=val(target,c_unitPropShields);
    SA3_FleetAura(ship,1,false);
    rec("shield",val(target,c_unitPropShields)-prev);
    rec("energy",val(target,c_unitPropEnergy)-100);
    SA3_FleetAura(ship,10,false);
    rec("ally",val(target,c_unitPropShields)-prev);
    PlayerSetAlliance(1,c_allianceIdPassive,2,false);
    PlayerSetAlliance(2,c_allianceIdPassive,1,false);
    prev=val(target,c_unitPropShields);
    SA3_FleetAura(ship,7,false);
    rec("spore",prev-val(target,c_unitPropShields));
    prev=val(target,c_unitPropShields);
    SA3_FleetAura(ship,10,false);
    rec("acid",prev-val(target,c_unitPropShields));
    UnitSetPosition(target,Point(101.0,208.0),false);
    prev=val(target,c_unitPropShields);
    SA3_FleetAura(ship,7,false);
    rec("far",prev-val(target,c_unitPropShields));
    UnitSetPosition(target,Point(70.0,208.0),false);
    rec("pre",val(target,c_unitPropShields));
    UnitKill(ship);
    Wait(0.125,c_timeGame);
    rec("post",val(target,c_unitPropShields));
    UnitRemove(target);
    DefaultResourceRegeneration.lII1l1lI[2][6]=null;
    Wait(2.0,c_timeGame);
    rec("left",PlayerGetPropertyInt(1,c_playerPropCustom));
    if(SA3_TrialCanSelect(1,11)){rec("bad",1);}
    for(i=1;i<=45;i+=1){
        if(SA3_TrialOrder(1,10)){rec("order",i);break;}
        Wait(1.0,c_timeGame);
    }
    Wait(27.0,c_timeGame);
    if(UnitIsAlive(SA3_TrialHull[1]) && SA3_TrialHull[1]!=ship){rec("rebuilt",1);}
    rec("end",PlayerGetPropertyInt(1,c_playerPropCustom));
    return true;
}
'''
ar=src();ch=build(ar)
laboratory(sys.argv[1],probe(ch.pop(code),s,38),ar,ch)
