"""Observe SC2's per-participant UI callback and time primitives in an offline test copy."""
from pathlib import Path
from fleet.base import code,folder,laboratory,mpyq,probe,dst
import sys

BODY = br'''
int BenchEdit;
int BenchSecond;
int[16] seen;
int[16] seen2;
int[16] lastSeq;
int[16] minAge;
int[16] maxAge;
int beat;
bool BenchReport(bool check, bool run) {
    int p=EventPlayer();
    int seq;
    int age;
    if(!run || p<1 || p>12){return true;}
    if(EventDialogControl()==BenchSecond){seen2[p]+=1;return true;}
    seq=StringToInt(DialogControlGetPropertyAsString(BenchEdit,c_triggerControlPropertyEditText,p));
    age=beat-seq;
    if(seen[p]==0 || age<minAge[p]){minAge[p]=age;}
    if(age>maxAge[p]){maxAge[p]=age;}
    seen[p]+=1;
    lastSeq[p]=seq;
    return true;
}
bool BenchEcho(bool tc,bool run){
    trigger echo;
    int p;
    int d;
    int i;
    bank b;
    unitgroup group;
    unit u;
    int count;
    bool[1024] changed;
    fixed before;
    if(!run || GameIsOnline()){return true;}
    b=InputManager[1].l1lIlIlI;
    BankValueSetFromInt(b,"Clock","pow20",Pow2I(20));
    BankValueSetFromInt(b,"Clock","pow23",Pow2I(23));
    BankValueSetFromInt(b,"Clock","active",PlayerGroupCount(PlayerGroupActive()));
    BankSave(b);
    DialogCreate(1,1,c_anchorTopLeft,0,-90,true);
    d=DialogLastCreated();
    DialogControlCreate(d,c_triggerControlTypeEditBox);BenchEdit=DialogControlLastCreated();
    DialogCreate(1,1,c_anchorTopLeft,0,-90,true);
    d=DialogLastCreated();
    DialogSetImageVisible(d,false);
    DialogControlCreate(d,c_triggerControlTypeEditBox);BenchSecond=DialogControlLastCreated();
    DialogSetVisible(d,PlayerGroupAll(),true);
    echo=TriggerCreate("BenchReport");
    TriggerAddEventDialogControl(echo,c_playerAny,BenchEdit,c_triggerControlEventTypeTextChanged);
    TriggerAddEventDialogControl(echo,c_playerAny,BenchSecond,c_triggerControlEventTypeTextChanged);
    for(beat=1;beat<=160;beat+=1){
        if(beat%4==0){
            DialogControlSetPropertyAsString(BenchEdit,c_triggerControlPropertyEditText,PlayerGroupActive(),IntToString(beat));
            DialogControlSetPropertyAsString(BenchSecond,c_triggerControlPropertyEditText,PlayerGroupActive(),IntToString(beat));
        }
        Wait(0.0625,c_timeGame);
    }
    for(p=1;p<=2;p+=1){
        BankValueSetFromInt(b,"Clock","seen"+IntToString(p),seen[p]);
        BankValueSetFromInt(b,"Clock","secondary"+IntToString(p),seen2[p]);
        BankValueSetFromInt(b,"Clock","seq"+IntToString(p),lastSeq[p]);
        BankValueSetFromInt(b,"Clock","min"+IntToString(p),minAge[p]);
        BankValueSetFromInt(b,"Clock","max"+IntToString(p),maxAge[p]);
        BankValueSetFromInt(b,"Clock","box"+IntToString(p),StringToInt(DialogControlGetPropertyAsString(BenchEdit,c_triggerControlPropertyEditText,p)));
    }
    BankSave(b);
    // One short, deterministic experiment, not a switch or an adaptive system.
    group=UnitGroup(null,c_playerAny,RegionEntireMap(),UnitFilter(0,0,0,0),0);
    for(i=1;i<=UnitGroupCount(group,c_unitCountAll);i+=1){
        u=UnitGroupUnit(group,i);
        if(i<1024 && !UnitTestState(u,c_unitStatePaused)){changed[i]=true;UnitSetState(u,c_unitStatePaused,true);count+=1;}
    }
    before=GameGetMissionTime();
    GameSetMissionTimePaused(true);
    GameSetGlobalTimeScale(0.0003);
    BankValueSetFromInt(b,"Clock","pausedUnits",count);
    BankValueSetFromInt(b,"Clock","scaleX10000",FixedToInt(GameGetGlobalTimeScale()*10000.0));
    BankSave(b);
    Wait(0.75,c_timeReal);
    BankValueSetFromInt(b,"Clock","pauseElapsedX100",FixedToInt((GameGetMissionTime()-before)*100.0));
    GameSetGlobalTimeScale(1.0);
    GameSetMissionTimePaused(false);
    for(i=1;i<=UnitGroupCount(group,c_unitCountAll);i+=1){if(i<1024 && changed[i]){UnitSetState(UnitGroupUnit(group,i),c_unitStatePaused,false);}}
    before=GameGetMissionTime();
    Wait(0.75,c_timeReal);
    BankValueSetFromInt(b,"Clock","normalElapsedX100",FixedToInt((GameGetMissionTime()-before)*100.0));
    BankValueSetFromInt(b,"Clock","scaleAfterX10000",FixedToInt(GameGetGlobalTimeScale()*10000.0));
    BankSave(b);
    return true;
}
'''

def build(label):
    ar=mpyq.MPQArchive(str(folder/'BattleH'/dst))
    laboratory(label,probe(ar.read_file(code),BODY,36,'BenchEcho'),ar)

if __name__=='__main__':build(sys.argv[1])
