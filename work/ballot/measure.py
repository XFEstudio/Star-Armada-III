from ballot.base import *
ar=src()
sc=ar.read_file(code)
s=br'''
unit sa3Dummy;
int sa3Hits;
bank sa3Temp;
bool SA3_CheckDamage(bool c, bool a) {
    string ix;
    if (!a || EventUnit()!=sa3Dummy) { return false; }
    sa3Hits+=1;
    ix=IntToString(sa3Hits);
    BankValueSetFromInt(sa3Temp,"check","source"+ix,EventUnitDamageSourcePlayer());
    BankValueSetFromFixed(sa3Temp,"check","amount"+ix,EventUnitDamageAmount());
    BankValueSetFromFixed(sa3Temp,"check","absorb"+ix,EventUnitDamageAbsorbed());
    BankValueSetFromFixed(sa3Temp,"check","attempt"+ix,EventUnitDamageAttemptedVitals());
    BankSave(sa3Temp);
    return true;
}
bool SA3_BallotTest(bool c,bool a) {
    unit attacker;
    trigger trace;
    point pt=Point(40,40);
    sa3Temp=InputManager[1].l1lIlIlI;
    BankValueSetFromInt(sa3Temp,"check","start",1);
    BankSave(sa3Temp);
    trace=TriggerCreate("SA3_CheckDamage");
    TriggerAddEventUnitDamaged(trace,null,c_unitDamageTypeAny,c_unitDamageEither,null);
    UnitCreate(1,"Marine",c_unitCreateIgnorePlacement,1,Point(50,50),0.0);
    attacker=UnitLastCreated();
    UnitCreate(1,"FlagshipDock",c_unitCreateIgnorePlacement,14,pt,0.0);
    sa3Dummy=UnitLastCreated();
    DefaultResourceRegeneration.lII1l1lI[2][1]=sa3Dummy;
    TriggerEnable(III1Ill1,true);
    UnitSetState(sa3Dummy,c_unitStateInvulnerable,false);
    Wait(0.2,c_timeGame);
    BankValueSetFromFixed(sa3Temp,"check","lifeBefore",UnitGetPropertyFixed(sa3Dummy,c_unitPropLife,c_unitPropCurrent));
    UnitDamage(attacker,"HeavyGaussBatteryDamage",sa3Dummy,130.0);
    Wait(0.25,c_timeGame);
    BankValueSetFromFixed(sa3Temp,"check","lifeAfter",UnitGetPropertyFixed(sa3Dummy,c_unitPropLife,c_unitPropCurrent));
    BankValueSetFromFixed(sa3Temp,"check","tracked",KeSystemTime.IlII1lI[0][14][1]+KeSystemTime.IlII1lI[1][14][1]);
    BankSave(sa3Temp);
    TriggerEnable(III1Ill1,false);
    UnitDamage(null,"HeavyGaussBatteryDamage",sa3Dummy,120.0);
    Wait(0.25,c_timeGame);
    BankValueSetFromInt(sa3Temp,"check","end",sa3Hits);
    BankSave(sa3Temp);
    return true;
}
'''
laboratory(sys.argv[1],probe(sc,s,32),ar)
