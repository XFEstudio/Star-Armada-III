"""Isolated EMP lab. Only the initial 180 s readiness delay is skipped."""
from fleet.integrate import *
from fleet.hulls import path,block
s=br'''
bank sa3Proof;
unit SA3_spawn(string k,int p,fixed x,fixed y){
    unit u=UnitGroupUnit(UnitCreate(1,k,c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,p,Point(x,y),0.0),1);
    UnitBehaviorRemove(u,"Construction",1);
    UnitSetPropertyFixed(u,c_unitPropLife,UnitGetPropertyFixed(u,c_unitPropLifeMax,c_unitPropCurrent));
    UnitSetPropertyFixed(u,c_unitPropEnergy,UnitGetPropertyFixed(u,c_unitPropEnergyMax,c_unitPropCurrent));
    return u;
}
void rec(string k,int n){BankValueSetFromInt(sa3Proof,"Test",k,n);}
bool SA3_BallotTest(bool tc,bool run){
    unit base;
    unit own;
    unit mod;
    unit enemy;
    unit robot;
    unit friend;
    int i;
    int a=0;
    int b=0;
    int c=0;
    int d=0;
    int e=0;
    int f=0;
    int g=0;
    int h=0;
    if(!run || GameIsOnline()){return true;}
    sa3Proof=InputManager[1].l1lIlIlI;
    base=UnitGroupUnit(UnitGroup("StarBase",13,RegionEntireMap(),UnitFilter(0,0,0,0),1),1);
    own=UnitGroupUnit(UnitGroup("StarBase",14,RegionEntireMap(),UnitFilter(0,0,0,0),1),1);
    mod=SA3_spawn("ElectroMagneticResonanceFieldEmitterModule",1,44.0,210.0);
    enemy=SA3_spawn("AdvancedScienceVessel",14,93.0,218.0);
    robot=SA3_spawn("ShadowMirage",14,95.0,226.0);
    friend=SA3_spawn("AdvancedScienceVessel",1,71.0,182.0);
    UnitSetState(enemy,c_unitStateMoveSuppressed,true);
    UnitSetState(robot,c_unitStateMoveSuppressed,true);
    UnitSetState(friend,c_unitStateMoveSuppressed,true);
    Wait(8.0,c_timeGame);
    rec("before",UnitBehaviorCount(enemy,"ElectroMagneticFieldGeneratorMechanicalImp")+UnitBehaviorCount(robot,"ElectroMagneticFieldGeneratorRoboticImp"));
    rec("energy0",FixedToInt(UnitGetPropertyFixed(mod,c_unitPropEnergy,c_unitPropCurrent)));
    if(UnitIssueOrder(mod,Order(AbilityCommand("ElectroMagneticFieldSwitch",0)),c_orderQueueReplace)){rec("ordered",1);}
    Wait(0.25,c_timeGame);
    rec("on",UnitBehaviorCount(mod,"ElectroMagneticResonanceFieldActiveBehavior"));
    if(UnitBehaviorCount(mod,"ElectroMagneticResonanceFieldActiveBehavior")==0){
        UnitBehaviorAdd(mod,"ElectroMagneticResonanceFieldActiveBehavior",mod,1);
        rec("forced",1);
    }
    for(i=1;i<=24;i+=1){
        Wait(1.0,c_timeGame);
        if(UnitBehaviorEnabled(base,"LargeElectroMagneticFieldGeneratorBASE")){a+=1;}
        if(UnitBehaviorEnabled(own,"LargeElectroMagneticFieldGeneratorBASE")){b+=1;}
        if(UnitBehaviorCount(enemy,"ElectroMagneticFieldGeneratorMechanicalImp")>0){c+=1;}
        if(UnitBehaviorCount(robot,"ElectroMagneticFieldGeneratorRoboticImp")>0){d+=1;}
        if(UnitBehaviorCount(friend,"ElectroMagneticFieldGeneratorMechanicalImp")>0){e+=1;}
        if(UnitBehaviorCount(mod,"ElectroMagneticResonanceFieldActiveBehavior")>0){f+=1;}
        if(UnitBehaviorCount(base,"ElectroMagneticResonanceFieldActive")>0){g+=1;}
        if(UnitBehaviorCount(own,"ElectroMagneticResonanceFieldActive")>0){h+=1;}
        UnitSetPropertyFixed(enemy,c_unitPropLife,14000.0);
        UnitSetPropertyFixed(robot,c_unitPropLife,6000.0);
        if(i==10){rec("energy10",FixedToInt(UnitGetPropertyFixed(mod,c_unitPropEnergy,c_unitPropCurrent)));}
        rec("i",i);rec("ally",a);rec("own",b);rec("impM",c);rec("impR",d);rec("impF",e);rec("module",f);
        rec("onAlly",g);rec("onOwn",h);rec("energy",FixedToInt(UnitGetPropertyFixed(mod,c_unitPropEnergy,c_unitPropCurrent)));
        BankSave(sa3Proof);
    }
    if(UnitIsAlive(enemy) && UnitIsAlive(robot) && UnitIsAlive(friend)){rec("alive",1);}
    UnitIssueOrder(mod,Order(AbilityCommand("ElectroMagneticFieldSwitch",1)),c_orderQueueReplace);
    Wait(8.0,c_timeGame);
    rec("off",UnitBehaviorCount(mod,"ElectroMagneticResonanceFieldActiveBehavior"));
    rec("link",UnitBehaviorCount(base,"ElectroMagneticResonanceFieldActive"));
    rec("after",UnitBehaviorCount(enemy,"ElectroMagneticFieldGeneratorMechanicalImp")+UnitBehaviorCount(robot,"ElectroMagneticFieldGeneratorRoboticImp"));
    rec("done",1);BankSave(sa3Proof);
    return true;
}
'''
if __name__=='__main__':
 ar=src();ch=build(ar)
 if '--real' in sys.argv:
  start=s.index(b'    mod=SA3_spawn('); end=s.index(b'    enemy=SA3_spawn(')
  s=s[:start]+br"""
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,1250);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,1250);
    if(UnitIssueOrder(SA3_TrialBase(1),Order(AbilityCommand("TrainCommanderStructures",6)),c_orderQueueReplace)){rec("builtOrder",1);}
    Wait(3.0,c_timeGame);
    mod=UnitGroupUnit(UnitGroup("ElectroMagneticResonanceFieldEmitterModule",1,RegionEntireMap(),UnitFilter(0,0,0,0),1),1);
    if(mod==null){rec("missing",1);BankSave(sa3Proof);return true;}
    rec("distance",FixedToInt(DistanceBetweenPoints(UnitGetPosition(mod),UnitGetPosition(base))));
    BankSave(sa3Proof);
    Wait(181.0,c_timeGame);
    if(UnitIsAlive(mod)){rec("moduleReady",1);UnitClearSelection(1);UnitSelect(mod,1,true);}
""" + s[end:]
 else:
  k=path('Abil');a=block(ch[k],'CAbilBehavior','ElectroMagneticFieldSwitch')
  ch[k]=once(ch[k],a,once(a,b'TimeStart="180"',b'TimeStart="0"'))
 laboratory(sys.argv[1],probe(ch.pop(code),s,33),ar,ch)
