"""S006. Leave unit ownership, upgrades, currencies and team result logic intact."""
from __future__ import annotations

import re

# In the voting-fixes source this follows the original leave-rating call.
# Match the exact two old property writes, never an unrelated lock or payout.
_LEAVE = re.compile(
    rb'(?P<rating>lI1I1l1I\(l1llll1I\(\)\);)'
    rb'l111llIll\(l1llll1I\(\),"LOCKINACTIVEPLAYER",[^;]+;'
    rb'(?:l11IllII\(l1llll1I\(\),Il11I1ll\[[^;]+;){2}(?=return\s+true;)'
)
_HOOK = b'll11l1III(); IllIlll1();'
_BOOT = b'void SA3_Initialize(){'
_DECL = b'bool\nl1IIllI1I(bool'

_BODY = r'''
// SA3_S006. Only the engine's PlayerLeft event can mark a departing slot.
// Team membership is the final randomized/party roster, not the lobby seat.
bool[16] SA3_LeaveSeen;
bool[16][16] SA3_LeaveLinked;
bool SA3_LeaveWatching = false;
bool SA3_TrialRebuild(int p,int i);

int SA3_LeaveTeam(int p){
    bool a;
    bool b;
    if(p<1 || p>12){return 0;}
    a=PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.I11111ll[1],p);
    b=PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.I11111ll[2],p);
    if(a==b){return 0;}
    if(a){return 1;}
    return 2;
}
bool SA3_LeaveGone(int p){
    return PlayerStatus(p)==c_playerStatusLeft;
}
bool SA3_LeavePresent(int p){
    return PlayerType(p)==c_playerTypeUser && PlayerStatus(p)==c_playerStatusActive;
}
bool SA3_LeaveEligible(int owner,int pilot){
    int team;
    if(owner<1 || owner>12 || pilot<1 || pilot>12 || owner==pilot){return false;}
    if(!SA3_LeaveSeen[owner] || !SA3_LeaveGone(owner) || !SA3_LeavePresent(pilot)){return false;}
    if(SA3_LeaveSeen[pilot] || MmLowCommitThreshold.Il11llIl){return false;}
    team=SA3_LeaveTeam(owner);
    return team!=0 && team==SA3_LeaveTeam(pilot);
}
void SA3_LeaveMessage(int p,string message){
    UIDisplayMessage(PlayerGroupSingle(p),c_messageAreaSubtitle,StringToText(message));
}
void SA3_LeaveRefresh(int owner){
    int q;
    bool grant;
    string info;
    for(q=1;q<=12;q+=1){
        if(q==owner){continue;}
        grant=SA3_LeaveEligible(owner,q);
        if(grant==SA3_LeaveLinked[owner][q]){continue;}
        // Direction matters. No ally grants access back to the departed owner.
        // Native spending uses one owner's wallet, including future income.
        PlayerSetAlliance(owner,c_allianceIdControl,q,grant);
        PlayerSetAlliance(owner,c_allianceIdSpend,q,grant);
        if(grant){
            PlayerSetAlliance(owner,c_allianceIdVision,q,true);
            info=IntToString(owner)+" 号队友已离线。可控制其舰船和基地，共用其资源。";
            info=info+"普通舰在原基地重建，测试舰可输入 -rb "+IntToString(owner)+" 重建。";
            SA3_LeaveMessage(q,info);
        }
        SA3_LeaveLinked[owner][q]=grant;
    }
}
void SA3_LeaveNotify(int p){
    if(p<1 || p>12 || MmLowCommitThreshold.Il11llIl || SA3_LeaveSeen[p]){return;}
    SA3_LeaveSeen[p]=true;
    SA3_LeaveWatching=true;
    SA3_LeaveRefresh(p);
}
// A leave event can precede the status transition or roster assignment.
// Re-check only marked owners, and stop issuing changes when the game ends.
bool SA3_LeaveTick(bool testConds,bool runActions){
    int p;
    if(!runActions || !SA3_LeaveWatching || MmLowCommitThreshold.Il11llIl){return true;}
    for(p=1;p<=12;p+=1){
        if(SA3_LeaveSeen[p]){SA3_LeaveRefresh(p);}
    }
    return true;
}
bool SA3_LeaveRebuild(int who,int owner){
    int index;
    if(!SA3_LeaveEligible(owner,who)){return false;}
    if(!SA3_LeaveLinked[owner][who]){return false;}
    if(!PlayerGetAlliance(owner,c_allianceIdControl,who) || !PlayerGetAlliance(owner,c_allianceIdSpend,who)){return false;}
    index=SA3_TrialChoice[owner];
    if(index<1 || index>15){return false;}
    return SA3_TrialRebuild(owner,index);
}
bool SA3_LeaveCommand(bool testConds,bool runActions){
    int owner;
    int who;
    string s;
    if(!runActions){return true;}
    who=EventPlayer();
    if(who<1 || who>12 || !SA3_LeavePresent(who)){return true;}
    s=EventChatMessage(false);
    for(owner=1;owner<=12;owner+=1){
        if(s=="-rb "+IntToString(owner)){
            if(SA3_LeaveRebuild(who,owner)){
                SA3_LeaveMessage(who,"已在离线队友的基地下达原测试舰重建指令。");
            }else{
                SA3_LeaveMessage(who,"无法重建。请核对离线队友编号、测试舰状态、基地队列和剩余命数。");
            }
            return true;
        }
    }
    return true;
}
void SA3_LeaveInit(){
    TriggerAddEventTimePeriodic(TriggerCreate("SA3_LeaveTick"),1.0,c_timeGame);
    TriggerAddEventChatMessage(TriggerCreate("SA3_LeaveCommand"),c_playerAny,"-rb ",false);
}
// End SA3_S006.
'''.encode('utf8')


def apply(raw: bytes) -> bytes:
    if b'SA3_LeaveNotify' in raw or b'SA3_TrialChoice[' not in raw:
        raise ValueError('Expected exactly one call after registry.apply')
    for anchor in (_DECL, _HOOK, _BOOT, b'"LOCKINACTIVEPLAYER"', b'"l1IIllI1I"'):
        if raw.count(anchor) != 1:
            raise ValueError(f'Unexpected S006 target {anchor!r}')
    patched, count = _LEAVE.subn(
        lambda m: m['rating'] + b'SA3_LeaveNotify(EventPlayer());', raw)
    if count != 1 or patched.count(b'lI1I1l1I(l1llll1I());') != 1:
        raise ValueError('Expected original leave settlement and exactly two wallet resets')
    patched = patched.replace(_DECL, b'void SA3_LeaveNotify(int p);' + _DECL, 1)
    patched = patched.replace(_BOOT, _BODY + _BOOT, 1)
    return patched.replace(_HOOK, _HOOK + b' SA3_LeaveInit();', 1)
