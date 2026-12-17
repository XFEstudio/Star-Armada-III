"""Offline-only scoreboard tests against actual controls on the local client."""
from fleet.base import code, dst, folder, laboratory, mpyq, probe
from fleet.fleet_hud import instrument
import sys

BODY=br'''
bank PerfHudBank;
int PerfHudChecks=0;
int PerfHudErrors=0;
void PerfRecord(string key,int v){
    BankValueSetFromInt(PerfHudBank,"Checks",key,v);
}
void PerfAssert(bool ok){
    PerfHudChecks+=1;
    if(!ok){PerfHudErrors+=1;}
}
void PerfRead(int control,fixed cap,fixed value){
    PerfAssert(DialogControlGetPropertyAsFixed(control,c_triggerControlPropertyMaxValue,1)==cap);
    PerfAssert(DialogControlGetPropertyAsFixed(control,c_triggerControlPropertyValue,1)==value);
}
void PerfRound(unit ship){
    int t;
    int s;
    int k;
    for(t=1;t<=2;t+=1){
        for(s=1;s<=6;s+=1){DefaultResourceRegeneration.lII1l1lI[t][s]=ship;}
    }
    lII11I1I();
    I11ll11l();
    for(t=1;t<=2;t+=1){
        for(s=1;s<=6;s+=1){
            if(ship!=null){
                PerfRead(DefaultResourceRegeneration.llIllI[t][s],UnitGetPropertyFixed(ship,c_unitPropShieldsMax,true),UnitGetPropertyFixed(ship,c_unitPropShields,true));
                PerfRead(DefaultResourceRegeneration.frameRate[t][s],UnitGetPropertyFixed(ship,c_unitPropLifeMax,true),UnitGetPropertyFixed(ship,c_unitPropLife,true));
                for(k=1;k<=3;k+=1){
                    PerfAssert(DialogControlIsVisible(DefaultResourceRegeneration.l1I1l1l1l[t][s][k],1)==(UnitGetPropertyFixed(ship,c_unitPropShieldsPercent,true)>25*k));
                }
            }else{
                PerfRead(DefaultResourceRegeneration.llIllI[t][s],1.0,0.0);
                PerfRead(DefaultResourceRegeneration.frameRate[t][s],1.0,0.0);
            }
        }
    }
}
int Writes(){return SA3_HudMaxWrites+SA3_HudValueWrites+SA3_HudLayerWrites;}
bool SA3_PanelCheck(bool tc,bool run){
    unit a;
    unit b;
    int i;
    int last;
    if(!run || GameIsOnline() || !sa3SoloStart){return true;}
    PerfHudBank=InputManager[1].l1lIlIlI;
    a=UnitGroupUnit(UnitCreate(1,"KhalaiCarrier",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,13,Point(83,180),0),1);
    b=UnitGroupUnit(UnitCreate(1,"NullSpaceBeamPlatform",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,14,Point(190,82),0),1);
    Wait(0.25,c_timeGame);
    PerfRound(a);
    last=Writes();
    PerfRound(a);
    PerfRecord("unchanged",Writes()-last);
    for(i=0;i<=4;i+=1){
        UnitSetPropertyFixed(a,c_unitPropShields,1250.0*IntToFixed(i));
        UnitSetPropertyFixed(a,c_unitPropLife,8750.0-IntToFixed(i)*800.0);
        PerfRound(a);
        if(i<4){
            UnitSetPropertyFixed(a,c_unitPropShields,1250.0*IntToFixed(i)+20.0);
            PerfRound(a);
        }
    }
    PerfRound(b);
    PerfRound(null);
    PerfRound(a);
    PerfRound(null);
    PerfRecord("checks",PerfHudChecks);
    PerfRecord("errors",PerfHudErrors);
    PerfRecord("shieldA",FixedToInt(UnitGetPropertyFixed(a,c_unitPropShieldsMax,true)));
    PerfRecord("shieldB",FixedToInt(UnitGetPropertyFixed(b,c_unitPropShieldsMax,true)));
    BankSave(PerfHudBank);
    return true;
}
'''


def create(label, source):
    ar=mpyq.MPQArchive(str(source/dst))
    laboratory(label,probe(instrument(ar.read_file(code)),BODY,38,'SA3_PanelCheck'),ar)


if __name__=='__main__':
    from pathlib import Path
    create(sys.argv[1],Path(sys.argv[2]))
