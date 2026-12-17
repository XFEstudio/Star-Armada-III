"""Isolated F09 volley comparison. This module never starts a client.

Build with ebony_gun_test.py EbonyGunA [candidate_folder], then externally
use FLEET_ACTIONS=64:-tf yes and play.py EbonyGunA 608 816 864 928 992 1120 1248 1488.
The bank's pre/post A and B counts refer to paired effects on one target,
not six pulses. Damage and energy values suffixed X100 use hundredths.
"""
from fleet.integrate import *

body = br'''
bank gunBank;
unit gunShip;
unit gunTarget;
string gunPhase;
int gunA;
int gunB;
int gunOld;
int gunNew;
int gunOther;
fixed gunDamageA;
fixed gunDamageB;
fixed gunDamageOther;
void gunRec(string k,int n){BankValueSetFromInt(gunBank,"Test",k,n);}
int gunHundredths(fixed x){
    // Avoid overflowing Galaxy fixed when other effects drain >5242 shield.
    int whole=FixedToInt(x);
    return whole*100+FixedToInt((x-IntToFixed(whole))*100.0);
}
void gunFlag(string k,bool b){if(b){gunRec(k,1);}else{gunRec(k,0);}}
fixed gunStat(unit u,int k){return UnitGetPropertyFixed(u,k,c_unitPropCurrent);}
void gunRefill(unit u,int k,int max){UnitSetPropertyFixed(u,k,gunStat(u,max));}
bool gunHit(bool tc,bool run){
    string e;
    fixed d;
    if(!run || GameIsOnline() || gunPhase==""){return true;}
    e=EventUnitDamageEffect();
    d=EventUnitDamageAmount();
    if(EventUnitDamageSourceUnit()!=gunShip || EventUnitDamageSourcePlayer()!=1){
        gunOther+=1;
        gunDamageOther+=d;
        return true;
    }
    if(e=="PsiDrainStreamDamage" || e=="SA3PsiDrainStreamDamage"){
        gunA+=1;
        gunDamageA+=d;
        gunRec(gunPhase+"A"+IntToString(gunA)+"X100",FixedToInt(d*100.0));
    }else if(e=="PsiDrainStreamDamageB" || e=="SA3PsiDrainStreamDamageB"){
        gunB+=1;
        gunDamageB+=d;
        gunRec(gunPhase+"B"+IntToString(gunB)+"X100",FixedToInt(d*100.0));
    }else{
        gunOther+=1;
        gunDamageOther+=d;
        return true;
    }
    if(e=="PsiDrainStreamDamage" || e=="PsiDrainStreamDamageB"){gunOld+=1;}
    else{gunNew+=1;}
    return true;
}
void gunVolley(string key,point loc,point aim){
    int i;
    fixed e;
    fixed prev;
    fixed drop=0.0;
    fixed shields;
    gunA=0;
    gunB=0;
    gunOld=0;
    gunNew=0;
    gunOther=0;
    gunDamageA=0.0;
    gunDamageB=0.0;
    gunDamageOther=0.0;
    UnitSetPosition(gunTarget,aim,false);
    gunRefill(gunTarget,c_unitPropLife,c_unitPropLifeMax);
    gunRefill(gunTarget,c_unitPropShields,c_unitPropShieldsMax);
    gunRefill(gunTarget,c_unitPropEnergy,c_unitPropEnergyMax);
    shields=gunStat(gunTarget,c_unitPropShields);
    gunRec(key+"Tech",TechTreeUpgradeCount(1,"HybridALLAbilityElectrivore",c_techCountCompleteOnly));
    gunRec(key+"Pilot",TechTreeUpgradeCount(1,"SA3EbonyRift",c_techCountCompleteOnly));
    gunRec(key+"Shield",FixedToInt(shields));
    gunFlag(key+"Alive",UnitIsAlive(gunTarget));
    for(i=1;i<=UnitWeaponCount(gunShip);i+=1){
        if(UnitWeaponGet(gunShip,i)=="PsiDrainStreamHWRH"){
            gunRec(key+"Index",i);
            gunFlag(key+"Enabled",UnitWeaponIsEnabled(gunShip,i));
            gunRec(key+"CdX100",FixedToInt(UnitWeaponPeriodRemaining(gunShip,i)*100.0));
        }
    }
    // No weapon order, cooldown or unlock override. ContinuousScan fires
    // naturally on entering range. Sample before the first +5 energy tick.
    UnitSetPropertyFixed(gunShip,c_unitPropEnergyRegen,0.0);
    gunRefill(gunShip,c_unitPropEnergy,c_unitPropEnergyMax);
    prev=gunStat(gunShip,c_unitPropEnergy);
    gunRec(key+"StartX100",FixedToInt(prev*100.0));
    gunRec(key+"RegenX100",FixedToInt(gunStat(gunShip,c_unitPropEnergyRegen)*100.0));
    gunPhase=key;
    UnitSetFacing(gunShip,0.0,0.0);
    UnitSetPosition(gunShip,loc,false);
    // Include over a second of margin after pulse 3 (frame ~12), stop
    // before any long-range missile called in by the newly visible target.
    for(i=1;i<=30;i+=1){
        Wait(0.0625,c_timeGame);
        UnitSetPosition(gunTarget,aim,false);
        e=gunStat(gunShip,c_unitPropEnergy);
        if(prev-e>drop){
            drop=prev-e;
            gunRec(key+"Frame",i);
            gunRec(key+"BeforeX100",FixedToInt(prev*100.0));
            gunRec(key+"AfterX100",FixedToInt(e*100.0));
        }
        prev=e;
    }
    gunPhase="";
    gunRec(key+"CostX100",FixedToInt(drop*100.0));
    gunRec(key+"A",gunA);
    gunRec(key+"B",gunB);
    gunRec(key+"BaseHits",gunOld);
    gunRec(key+"BoostHits",gunNew);
    gunRec(key+"DamageAX100",FixedToInt(gunDamageA*100.0));
    gunRec(key+"DamageBX100",FixedToInt(gunDamageB*100.0));
    gunRec(key+"DamageX100",FixedToInt((gunDamageA+gunDamageB)*100.0));
    gunRec(key+"Other",gunOther);
    gunRec(key+"OtherX100",gunHundredths(gunDamageOther));
    gunRec(key+"ShieldLossX100",gunHundredths(shields-gunStat(gunTarget,c_unitPropShields)));
    BankSave(gunBank);
}
bool SA3_BallotTest(bool tc,bool run){
    unit home=SA3_TrialBase(1);
    point dock;
    // Far from either fleet's automated bombardment platforms.
    point loc=Point(174.0,145.0);
    point aim=PointWithOffset(loc,6.0,0.0);
    int i;
    int m;
    int g;
    order buy=Order(AbilityCommand("SA3Buy09",3));
    if(!run || GameIsOnline() || !sa3SoloStart || home==null){return true;}
    gunBank=InputManager[1].l1lIlIlI;
    gunFlag("vote",SA3_TestFleetOn);
    gunFlag("build",UnitIssueOrder(home,Order(AbilityCommand("SA3TestYard",8)),c_orderQueueAddToEnd));
    BankSave(gunBank);
    Wait(23.0,c_timeGame);
    gunShip=SA3_TrialHull[1];
    if(gunShip==null || !UnitIsAlive(gunShip) || UnitGetType(gunShip)!="EbonyTerror"){return true;}
    gunRec("choice",SA3_TrialChoice[1]);
    gunFlag("hostile",!PlayerGetAlliance(1,c_allianceIdPassive,14));
    dock=UnitGetPosition(gunShip);
    UnitSetState(gunShip,c_unitStateMoveSuppressed,true);
    // Isolate weapon damage from the nearby caster's periodic area damage.
    UnitBehaviorRemove(gunShip,"PsiPressureAuraBase",1);
    // Eliminate ongoing regen, but retain the normal delayed energy refund.
    UnitSetPropertyFixed(gunShip,c_unitPropEnergyRegen,0.0);
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,40000);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,40000);
    gunTarget=UnitGroupUnit(UnitCreate(1,"TempestArmada",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,14,aim,180.0),1);
    if(gunTarget==null){return true;}
    UnitBehaviorRemove(gunTarget,"Construction",1);
    UnitSetState(gunTarget,c_unitStateMoveSuppressed,true);
    for(i=1;i<=UnitWeaponCount(gunTarget);i+=1){UnitWeaponSetPeriodRemaining(gunTarget,i,120.0);}
    TriggerAddEventUnitDamaged(TriggerCreate("gunHit"),UnitRefFromUnit(gunTarget),c_unitDamageTypeAny,c_unitDamageEither,null);
    Wait(1.0,c_timeGame);
    gunVolley("pre",loc,aim);
    UnitSetPosition(gunShip,dock,false);
    Wait(2.375,c_timeGame);
    UnitSetPropertyFixed(gunShip,c_unitPropEnergyRegen,0.0);
    gunRefill(gunShip,c_unitPropEnergy,c_unitPropEnergyMax);
    m=PlayerGetPropertyInt(1,c_playerPropMinerals);
    g=PlayerGetPropertyInt(1,c_playerPropVespene);
    gunFlag("atBase",UnitBehaviorEnabled(gunShip,"BaseUpgradeEffect"));
    gunFlag("ready",UnitOrderIsValid(gunShip,buy));
    gunFlag("buy",UnitIssueOrder(gunShip,buy,c_orderQueueReplace));
    Wait(0.1875,c_timeGame);
    gunRec("paidM",m-PlayerGetPropertyInt(1,c_playerPropMinerals));
    gunRec("paidG",g-PlayerGetPropertyInt(1,c_playerPropVespene));
    gunRec("paidE",FixedToInt(gunStat(gunShip,c_unitPropEnergyMax)-gunStat(gunShip,c_unitPropEnergy)));
    BankSave(gunBank);
    Wait(3.8125,c_timeGame);
    gunVolley("post",loc,aim);
    gunRec("done",1);
    BankSave(gunBank);
    return true;
}
'''

if __name__ == '__main__':
    if len(sys.argv)>2:
        ar=mpyq.MPQArchive(str(folder/sys.argv[2]/dst))
        laboratory(sys.argv[1],probe(ar.read_file(code),body,38),ar,{})
    else:
        ar=src()
        ch=build(ar)
        laboratory(sys.argv[1],probe(ch.pop(code),body,38),ar,ch)
