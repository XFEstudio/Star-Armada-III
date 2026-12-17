"""Offline layout and sorting test using 12 synthetic names, one client."""
from fleet.base import code, dst, folder, laboratory, mpyq, probe
import sys

STATES=br'''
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
    SA3_LinkFlip(1);
    Wait(4.0,c_timeGame);
    SA3_LinkFlip(1);
    Wait(3.0,c_timeGame);
    for(i=1;i<=12;i+=1){SA3_LinkEcho[i]=SA3_LinkTick-5;}
    SA3_LinkRefresh();
    Wait(3.0,c_timeGame);
    for(i=1;i<=12;i+=1){SA3_LinkEcho[i]=SA3_LinkTick;}
    SA3_LinkRefresh();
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

if __name__=="__main__":build(*sys.argv[1:])
