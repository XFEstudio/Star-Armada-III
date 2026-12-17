from ballot.base import *
from ballot import combat,datafix
ar=src()
sc=combat.apply(ar.read_file(code))
s=br'''
bank sa3Proof;
unit sa3Dummy;
unit sa3Attacker;
void sa3Lab(string key,int val){
    BankValueSetFromInt(sa3Proof,"check",key,val);
    BankSave(sa3Proof);
}
void sa3Case(string ix,int k,fixed recent,fixed old,fixed other){
    int m=PlayerGetPropertyInt(1,c_playerPropMinerals);
    int g=PlayerGetPropertyInt(1,c_playerPropVespene);
    SA3_ClearHits(2);
    KeSystemTime.IlII1lI[30][2][1]=old;
    SA3_RecordHit(2,1,recent);
    SA3_RecordHit(2,3,other);
    if(k==3){IlllIll(2,k,sa3Dummy);}
    if(k==14){l1lI1l11(2,k,sa3Dummy);}
    if(k==15){ExportPublicKey(2,k,sa3Dummy);}
    sa3Lab("m"+ix,PlayerGetPropertyInt(1,c_playerPropMinerals)-m);
    sa3Lab("g"+ix,PlayerGetPropertyInt(1,c_playerPropVespene)-g);
    sa3Lab("live"+ix,DefaultParticleGravity[1].ll1l1llIl);
    sa3Lab("saved"+ix,InputManager[1].ll1l1llIl);
}
void sa3Kill(int j){
    unit v;
    UnitCreate(1,"BroodlordMech",c_unitCreateIgnorePlacement,j,Point(36,45),0.0);
    v=UnitLastCreated();
    DefaultResourceRegeneration.lII1l1lI[2][j]=v;
    UnitSetState(v,c_unitStateInvulnerable,false);
    UnitDamage(sa3Attacker,"HeavyGaussBatteryDamage",v,30000.0);
}
bool SA3_BallotTest(bool c,bool a){
    int j;
    sa3Proof=InputManager[1].l1lIlIlI;
    sa3Lab("start",1);
    UnitCreate(1,"Marine",c_unitCreateIgnorePlacement,1,Point(50,50),0.0);
    sa3Attacker=UnitLastCreated();
    UnitCreate(1,"FlagshipDock",c_unitCreateIgnorePlacement,14,Point(40,40),0.0);
    sa3Dummy=UnitLastCreated();
    DefaultResourceRegeneration.lII1l1lI[2][1]=sa3Dummy;
    UnitSetState(sa3Dummy,c_unitStateInvulnerable,false);
    Wait(0.2,c_timeGame);
    UnitDamage(sa3Attacker,"HeavyGaussBatteryDamage",sa3Dummy,130.0);
    Wait(0.25,c_timeGame);
    sa3Lab("tracked",FixedToInt(KeSystemTime.IlII1lI[0][14][1]+KeSystemTime.IlII1lI[1][14][1]));
    SA3_RecordHit(2,16,100.0);
    SA3_RecordHit(16,2,100.0);
    sa3Lab("badslot",FixedToInt(KeSystemTime.IlII1lI[0][3][0]));
    sa3Lab("noDamage",FixedToInt(SA3_Percent(50.0,0.0)));
    for(j=1;j<=14;j+=1){
        if(j!=2){PlayerSetAlliance(2,c_allianceIdPassive,j,false);PlayerSetAlliance(j,c_allianceIdPassive,2,false);}
    }
    DefaultParticleGravity[2].keyHandle=1000.0;
    DefaultParticleGravity[2].ll1I111=800.0;
    sa3StatsMatch=true;
    sa3StatsValid[1]=true;
    sa3Case("empty",14,0.0,0.0,0.0);
    sa3Case("none",15,0.0,0.0,0.0);
    sa3Case("old",3,0.0,9000.0,9000.0);
    sa3Case("new",3,9000.0,0.0,9000.0);
    sa3Case("limit",3,5.0,0.0,95.0);
    sa3Case("above",3,6.0,0.0,94.0);
    sa3Case("npc",14,6.0,0.0,94.0);
    sa3Case("env",15,6.0,0.0,94.0);
    sa3Lab("bank",BankValueGetAsInt(sa3Proof,"Player","Assists"));
    sa3StatsMatch=false;
    SA3_ClearHits(2);
    sa3Kill(2);
    Wait(0.125,c_timeGame);
    sa3Lab("streak1",KeSystemTime.lIlIll11[1]);
    sa3Kill(3);
    Wait(1.5,c_timeGame);
    sa3Lab("streak2",KeSystemTime.lIlIll11[1]);
    sa3Lab("cleared",FixedToInt(KeSystemTime.IlII1lI[0][2][1]+KeSystemTime.IlII1lI[1][2][1]));
    if(!SA3_ContinueStreak(4)){sa3Lab("first",1);}
    Wait(0.125,c_timeGame);
    if(SA3_ContinueStreak(4)){sa3Lab("second",1);}
    SA3_RecordHit(5,1,400.0);
    Wait(2.05,c_timeGame);
    sa3Lab("ticker",FixedToInt(KeSystemTime.IlII1lI[1][5][1]+KeSystemTime.IlII1lI[2][5][1]));
    return true;
}
'''
laboratory(sys.argv[1],probe(sc,s,32),ar,datafix.apply(ar))
