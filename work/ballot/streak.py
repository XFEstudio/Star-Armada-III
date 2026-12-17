from ballot.base import *
from ballot import combat,datafix
ar=src()
sc=combat.apply(ar.read_file(code))
s=br'''
bank sa3Proof;
unit sa3Attacker;
void sa3Lab(string key,int val){
    BankValueSetFromInt(sa3Proof,"check",key,val);
    BankSave(sa3Proof);
}
void sa3Kill(int j){
    unit v;
    UnitCreate(1,"BroodlordMech",c_unitCreateIgnorePlacement,j,Point(38+j*8,45),0.0);
    v=UnitLastCreated();
    DefaultResourceRegeneration.lII1l1lI[2][j]=v;
    UnitSetState(v,c_unitStateInvulnerable,false);
    UnitDamage(sa3Attacker,"HeavyGaussBatteryDamage",v,30000.0);
}
bool SA3_BallotTest(bool c,bool a){
    sa3Proof=InputManager[1].l1lIlIlI;
    sa3Lab("start",1);
    UnitCreate(1,"Marine",c_unitCreateIgnorePlacement,1,Point(50,80),0.0);
    sa3Attacker=UnitLastCreated();
    UnitSetState(sa3Attacker,c_unitStateInvulnerable,true);
    if(!SA3_ContinueStreak(4)){sa3Lab("first",1);}
    Wait(0.125,c_timeGame);
    if(SA3_ContinueStreak(4)){sa3Lab("second",1);}
    SA3_RecordHit(5,1,400.0);
    Wait(2.05,c_timeGame);
    sa3Lab("ticker",FixedToInt(KeSystemTime.IlII1lI[1][5][1]+KeSystemTime.IlII1lI[2][5][1]));
    sa3Lab("remaining",FixedToInt(TimerGetRemaining(KeSystemTime.l1ll1IlIl)*100.0));
    sa3Kill(2);
    Wait(0.125,c_timeGame);
    sa3Lab("streak1",KeSystemTime.lIlIll11[1]);
    sa3Lab("arm1",FixedToInt(TimerGetRemaining(KeSystemTime.gameMode[1])));
    sa3Kill(3);
    Wait(0.125,c_timeGame);
    sa3Lab("streak2",KeSystemTime.lIlIll11[1]);
    Wait(1.5,c_timeGame);
    sa3Lab("after",KeSystemTime.lIlIll11[1]);
    sa3Lab("cleared",FixedToInt(KeSystemTime.IlII1lI[0][2][1]+KeSystemTime.IlII1lI[1][2][1]));
    sa3Lab("arm2",FixedToInt(TimerGetRemaining(KeSystemTime.gameMode[1])));
    sa3Lab("upgrade",TechTreeUpgradeCount(1,"PlayerBountyKillStreakLevel",c_techCountCompleteOnly));
    return true;
}
'''
laboratory(sys.argv[1],probe(sc,s,32),ar,datafix.apply(ar))
