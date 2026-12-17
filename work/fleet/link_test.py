"""Fault injection runs only in a separate offline diagnostics map."""
import sys
from fleet.base import code,folder,laboratory,mpyq,probe,dst

TEST=br'''
bank ProbeBook;
void SignalNote(string stage,int n){
    BankValueSetFromInt(ProbeBook,"Signals",stage,n);
}
void SignalSample(string stage){
    int p;
    for(p=1;p<=2;p+=1){
        SignalNote(stage+"State"+IntToString(p),SA3_LinkState[p]);
        SignalNote(stage+"Reply"+IntToString(p),SA3_LinkEcho[p]);
        SignalNote(stage+"Row"+IntToString(p),SA3_LinkRow[p]);
        if(DialogControlIsVisible(SA3_LinkPilot[1],p)){SignalNote(stage+"Top"+IntToString(p),1);}
        if(DialogControlIsVisible(SA3_LinkPilot[2],p)){SignalNote(stage+"Bottom"+IntToString(p),1);}
    }
    SignalNote(stage+"Sent",SA3_LinkTick);
    BankSave(ProbeBook);
}
bool OfflineLinkTest(bool c,bool run){
    if(!run || GameIsOnline() || sa3SoloStart){return true;}
    ProbeBook=InputManager[1].l1lIlIlI;
    SignalSample("Initial");
    Wait(1.0,c_timeGame);
    SA3_LinkFlip(1);
    SignalSample("Opened");
    Wait(2.0,c_timeGame);
    SA3_LinkFlip(1);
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
    laboratory(label,probe(s,TEST,36,"OfflineLinkTest"),ar)


def verify(label):
    from xml.etree import ElementTree as ET
    from pathlib import Path
    b=Path.home()/"Documents/StarCraft II/Banks"/("SA3Fleet"+label+".SC2Bank")
    d={k.get("name"):int(k.find("Value").get("int"))for k in ET.parse(b).findall('.//Section[@name="Signals"]/Key')}
    for stage,second in zip(("Initial","Opened","Late","Silent","Recovered","Unknown","Final"),(2,2,3,4,2,5,2)):
        print(stage,[d[stage+k] for k in ("State1","State2","Row1","Row2","Reply1","Reply2","Sent")],
              [d.get(stage+k,0) for k in ("Top1","Top2","Bottom1","Bottom2")])
        assert d[stage+"State1"]==2 and d[stage+"State2"]==second
        assert d[stage+"Row1"]==(2 if second in (3,4) else 1)
        for p in ("1","2"):
            opened=(stage=="Opened" and p=="1")
            assert bool(d.get(stage+"Top"+p))==(opened or second in (3,4))
            assert bool(d.get(stage+"Bottom"+p))==opened
    return d


if __name__=="__main__":
    if sys.argv[1]=="--verify":verify(sys.argv[2])
    else:create(*sys.argv[1:])
