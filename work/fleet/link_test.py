"""Fault injection runs only in a separate offline diagnostics map."""
import sys
from fleet.base import code,folder,laboratory,mpyq,probe,dst

TEST=br'''
bank ProbeBook;
void SignalNote(string stage,int n){
    BankValueSetFromInt(ProbeBook,"Signals",stage,n);
}
int SignalVisible(bool showing){
    if(showing){return 1;}
    return 0;
}
void SignalSample(string stage){
    int p;
    SignalNote(stage+"Slots",SA3_LinkSlots);
    for(p=1;p<=2;p+=1){
        SignalNote(stage+"State"+IntToString(p),SA3_LinkState[p]);
        SignalNote(stage+"Reply"+IntToString(p),SA3_LinkEcho[p]);
        SignalNote(stage+"Row"+IntToString(p),SA3_LinkRow[p]);
        SignalNote(stage+"Panel"+IntToString(p),SignalVisible(DialogIsVisible(SA3_LinkDialog,p)));
        SignalNote(stage+"Top"+IntToString(p),SignalVisible(DialogControlIsVisible(SA3_LinkPilot[1],p)));
        SignalNote(stage+"Bottom"+IntToString(p),SignalVisible(DialogControlIsVisible(SA3_LinkPilot[2],p)));
        SignalNote(stage+"BadgeTop"+IntToString(p),SignalVisible(DialogControlIsVisible(SA3_LinkBadge[1],p)));
        SignalNote(stage+"BadgeBottom"+IntToString(p),SignalVisible(DialogControlIsVisible(SA3_LinkBadge[2],p)));
    }
    SignalNote(stage+"Sent",SA3_LinkTick);
    BankSave(ProbeBook);
}
bool OfflineLinkTest(bool c,bool run){
    int p;
    int[3] startup;
    if(!run || GameIsOnline() || sa3SoloStart){return true;}
    // Between initialization (15 s) and the first heartbeat (15.5 s).
    Wait(0.25,c_timeGame);
    for(p=1;p<=2;p+=1){
        if(SA3_LinkSlots==2 && SA3_LinkState[p]==1 && SA3_LinkRow[p]==0 &&
           !DialogIsVisible(SA3_LinkDialog,p) &&
           !DialogControlIsVisible(SA3_LinkPilot[1],p) && !DialogControlIsVisible(SA3_LinkPilot[2],p) &&
           !DialogControlIsVisible(SA3_LinkBadge[1],p) && !DialogControlIsVisible(SA3_LinkBadge[2],p)){
            startup[p]=1;
        }
    }
    // Keep all original capture offsets relative to the 36 s baseline.
    Wait(20.75,c_timeGame);
    ProbeBook=InputManager[1].l1lIlIlI;
    for(p=1;p<=2;p+=1){SignalNote("StartupHidden"+IntToString(p),startup[p]);}
    SignalSample("Initial");
    Wait(1.0,c_timeGame);
    SignalSample("Steady");
    Wait(2.0,c_timeGame);
    stopTestReply=true;
    Wait(2.0,c_timeGame);
    SignalSample("Late");
    Wait(2.5,c_timeGame);
    SignalSample("Silent");
    Wait(1.5,c_timeGame);
    stopTestReply=false;
    Wait(1.5,c_timeGame);
    SignalSample("Recovered");
    stopTestReply=true;
    SA3_LinkEcho[2]=0;
    Wait(1.0,c_timeGame);
    SignalSample("Unknown");
    stopTestReply=false;
    Wait(1.5,c_timeGame);
    SignalSample("Final");
    return true;
}
'''


def create(label,candidate):
    ar=mpyq.MPQArchive(str(folder/candidate/dst))
    s=ar.read_file(code)
    k=b"void SA3_LinkAccept(int p,int tick){"
    assert s.count(k)==1
    s=s.replace(k,b"bool stopTestReply=false;\n"+k+b"if(p==2 && stopTestReply){return;}")
    laboratory(label,probe(s,TEST,15,"OfflineLinkTest"),ar)


def verify(label):
    from xml.etree import ElementTree as ET
    from pathlib import Path
    b=Path.home()/"Documents/StarCraft II/Banks"/("SA3Fleet"+label+".SC2Bank")
    d={k.get("name"):int(k.find("Value").get("int"))for k in ET.parse(b).findall('.//Section[@name="Signals"]/Key')}
    assert d["StartupHidden1"]==d["StartupHidden2"]==1
    for stage,second in zip(("Initial","Steady","Late","Silent","Recovered","Unknown","Final"),(2,2,3,4,2,5,2)):
        print(stage,[d[stage+k] for k in ("State1","State2","Row1","Row2","Reply1","Reply2","Sent")],
              [d[stage+k] for k in ("Top1","Top2","Bottom1","Bottom2","BadgeTop1","BadgeTop2","BadgeBottom1","BadgeBottom2")])
        assert d[stage+"Slots"]==2
        assert d[stage+"State1"]==2 and d[stage+"State2"]==second
        alert=second in (4,3,5)
        assert d[stage+"Row1"]==(2 if alert else 0) and d[stage+"Row2"]==0
        for p in ("1","2"):
            for key in ("Panel","Top","BadgeTop"):
                assert d[stage+key+p]==int(alert),(stage,key,p)
            for key in ("Bottom","BadgeBottom"):
                assert d[stage+key+p]==0,(stage,key,p)
    return d


if __name__=="__main__":
    if sys.argv[1]=="--verify":verify(sys.argv[2])
    else:create(*sys.argv[1:])
