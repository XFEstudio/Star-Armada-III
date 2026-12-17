"""Offline layout and sorting test using 12 synthetic names, one client."""
from fleet.base import code, dst, folder, laboratory, mpyq, probe
import sys

STATES=br'''
void LinkRowsSample(string phase){
    bank book=InputManager[1].l1lIlIlI;
    int i;
    int names=0;
    int badges=0;
    int panel=0;
    if(DialogIsVisible(SA3_LinkDialog,1)){panel=1;}
    for(i=1;i<=12;i+=1){
        if(DialogControlIsVisible(SA3_LinkPilot[i],1)){names+=1<<(i-1);}
        if(DialogControlIsVisible(SA3_LinkBadge[i],1)){badges+=1<<(i-1);}
        BankValueSetFromInt(book,"Layout",phase+"Row"+IntToString(i),SA3_LinkRow[i]);
        BankValueSetFromInt(book,"Layout",phase+"State"+IntToString(i),SA3_LinkState[i]);
    }
    BankValueSetFromInt(book,"Layout",phase+"Slots",SA3_LinkSlots);
    BankValueSetFromInt(book,"Layout",phase+"Panel",panel);
    BankValueSetFromInt(book,"Layout",phase+"Names",names);
    BankValueSetFromInt(book,"Layout",phase+"Badges",badges);
    BankSave(book);
}
bool LinkRowsTest(bool tc,bool run){
    int i;
    if(!run || GameIsOnline() || !sa3SoloStart){return true;}
    TriggerEnable(SA3_LinkTimer,false);
    TriggerEnable(SA3_LinkEvent,false);
    for(i=1;i<=12;i+=1){SA3_LinkEcho[i]=SA3_LinkTick;}
    SA3_LinkEcho[3]-=3;
    SA3_LinkEcho[12]-=10;
    SA3_LinkEcho[8]=0;
    SA3_LinkRefresh();
    LinkRowsSample("Mixed");
    Wait(4.0,c_timeGame);
    SA3_LinkRefresh();
    LinkRowsSample("Steady");
    Wait(3.0,c_timeGame);
    for(i=1;i<=12;i+=1){SA3_LinkEcho[i]=SA3_LinkTick-5;}
    SA3_LinkRefresh();
    LinkRowsSample("All");
    Wait(3.0,c_timeGame);
    for(i=1;i<=12;i+=1){SA3_LinkEcho[i]=SA3_LinkTick;}
    SA3_LinkRefresh();
    LinkRowsSample("Clear");
    return true;
}
'''


def build(label,candidate):
    ar=mpyq.MPQArchive(str(folder/candidate/dst))
    s=ar.read_file(code)
    start=s.index(b"bool SA3_LinkHuman(")
    end=s.index(b"void SA3_LinkAccept(",start)
    names='''text SampleName(int p){
    if(p==12){return StringToText("银河舰队十二号测试舰长");}
    if(p==3){return StringToText("测试舰长");}
    return StringToText("Pilot "+IntToString(p));
}
bool SA3_LinkHuman(int p){return p>0 && p<=12;}
'''
    s=s[:start]+names.encode()+s[end:]
    a,b=s.index(b"void SA3_LinkRefresh()"),s.index(b"bool SA3_LinkBeat(")
    assert s[a:b].count(b"PlayerName(p)")==1
    s=s[:a]+s[a:b].replace(b"PlayerName(p)",b"SampleName(p)")+s[b:]
    laboratory(label,probe(s,STATES,36,"LinkRowsTest"),ar)

def verify(label):
    from pathlib import Path
    from xml.etree import ElementTree as ET
    path=Path.home()/"Documents/StarCraft II/Banks"/("SA3Fleet"+label+".SC2Bank")
    d={k.get("name"):int(k.find("Value").get("int")) for k in ET.parse(path).findall('.//Section[@name="Layout"]/Key')}
    players=range(1,13)
    mixed={12:4,3:3,8:5}
    for phase,states in (("Mixed",mixed),("Steady",mixed),("All",dict.fromkeys(players,3)),("Clear",{})):
        order=[p for status in (4,3,5) for p in players if states.get(p)==status]
        visible=(1<<len(order))-1
        rows=[d[phase+"Row"+str(i)] for i in players]
        assert d[phase+"Slots"]==12 and d[phase+"Panel"]==int(bool(order))
        assert d[phase+"Names"]==d[phase+"Badges"]==visible,phase
        assert rows==order+[0]*(12-len(order)),(phase,rows)
        assert all(d[phase+"State"+str(i)]==states.get(i,2) for i in players),phase
        print(phase,order,visible)
    return d


if __name__=="__main__":
    if sys.argv[1]=="--verify":verify(sys.argv[2])
    else:build(*sys.argv[1:])
