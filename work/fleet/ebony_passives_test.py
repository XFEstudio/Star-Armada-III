"""Local regression for the three defensive passives. Seed four amplification
levels before the normal paid purchases. Inject display stacks to isolate
armor per stack, independently of the movement/combat proc conditions.
"""
from fleet.integrate import *
from fleet.ebony_test import body
ar=mpyq.MPQArchive(str(folder/sys.argv[2]/dst))
s=body.split(b'    for(i=0;i<4;i+=1){')[0]+br"""
    TechTreeUpgradeAddLevel(1,"ZergALLExponetionalUpgrade3",4);
    Wait(2.0,c_timeGame);
    refill();
    flag("grown",UnitBehaviorEnabled(eb,"Growth1"));
    rec("s0",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropMovementSpeed,c_unitPropCurrent)*1000.0));
    buy(1,"HybridALLAbilityMassEffect");
    rec("s1",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropMovementSpeed,c_unitPropCurrent)*1000.0));
    rec("e0",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropEnergyRegen,c_unitPropCurrent)*100.0));
    buy(2,"HybridALLAbilityVoidEnergySurge");
    rec("e1",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropEnergyRegen,c_unitPropCurrent)*100.0));
    buy(3,"HybridALLAbilityDamageAssimilationField");
    refill();
    Wait(0.5,c_timeGame);
    rec("armor0",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropShieldArmor,c_unitPropCurrent)*100.0));
    UnitBehaviorAdd(eb,"DamageAssimilationFieldDisplay",eb,1);
    Wait(1.0,c_timeGame);
    rec("armor1",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropShieldArmor,c_unitPropCurrent)*100.0));
    UnitBehaviorAdd(eb,"DamageAssimilationFieldDisplay",eb,2);
    Wait(1.0,c_timeGame);
    rec("stacks",UnitBehaviorCount(eb,"DamageAssimilationFieldDisplay"));
    rec("armor3",FixedToInt(UnitGetPropertyFixed(eb,c_unitPropShieldArmor,c_unitPropCurrent)*100.0));
    rec("done",1);
    BankSave(ebBank);
    return true;
}
"""
s=s[:s.index(b'    int i;')]+s[s.index(b'    if(!run || GameIsOnline()'):]
laboratory(sys.argv[1],probe(ar.read_file(code),s,38),ar,{})
