"""Offline S006 probe. Generates an isolated test map only when given its label.

Use the normal one-player test runner and pass the test-ship vote at loop 64.
The production handler never receives a test command or a settable player ID.
"""
from __future__ import annotations

import re
import sys

from fleet import base, integrate, leaver, registry, tower

# Simulate disconnected slot 1 after building a real F06 in a solo match.
# Stand-in slots exercise the original permission checks and native alliance
# writes without joining a network game or changing the victory roster.
def simulated(sc):
    def edit(a, b):
        nonlocal sc
        a, b = a.encode(), b.encode()
        if sc.count(a) != 1:
            raise ValueError(a)
        sc = sc.replace(a, b)

    edit('a=PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.I11111ll[1],p);\n    b=PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.I11111ll[2],p);',
         'a=p==1 || p==2 || p==3 || p==4 || p==5;\n    b=p==5 || p==7;')
    edit('bool SA3_LeaveGone(int p){', 'bool SA3_LeaveGone(int p){\n    if(p==1 || p==3){return SA3_LeaveSeen[p];}')
    edit('bool SA3_LeavePresent(int p){', 'bool SA3_LeavePresent(int p){\n    if(p>=1 && p<=12){return p==2 || p==3 || p==5 || p==7 || p==8;}')
    edit('bool SA3_Pilot(int p){', 'bool SA3_Pilot(int p){\n    if(p==1 && SA3_LeaveSeen[p]){return false;}')
    return sc


_TEST = r'''
bank sa3LeaveProof;
void SA3_LeaveLog(string name,int n){
    BankValueSetFromInt(sa3LeaveProof,"Test",name,n);
    BankSave(sa3LeaveProof);
}
void SA3_LeaveCheck(string name,bool ok){
    if(ok){SA3_LeaveLog(name,1);}
    else{SA3_LeaveLog(name,0);}
}
bool SA3_BallotTest(bool testConds,bool runActions){
    unit hull;
    unit replacement;
    unit dock;
    order improve;
    int life;
    int mins;
    int gas;
    int count;
    int lives;
    int tries;
    bool backwards;
    bool enemy;
    bool observer;
    bool ordered;
    if(!runActions){return true;}
    sa3LeaveProof=InputManager[1].l1lIlIlI;
    SA3_LeaveCheck("enabled",SA3_TestFleetOn);
    SA3_LeaveCheck("spawn",SA3_TrialOrder(1,6));
    Wait(62.0,c_timeGame);
    hull=SA3_TrialHull[1];
    dock=SA3_TrialBase(1);
    if(hull==null || !UnitIsAlive(hull) || dock==null){SA3_LeaveLog("missing",1);return true;}
    SA3_LeaveCheck("initial",UnitGetOwner(hull)==1 && UnitGetType(hull)=="MayhemCarrier");
    SA3_LeaveCheck("earlyDenial",!SA3_LeaveEligible(1,2) && !SA3_LeaveRebuild(2,1));
    mins=PlayerGetPropertyInt(1,c_playerPropMinerals);
    gas=PlayerGetPropertyInt(1,c_playerPropVespene);
    backwards=PlayerGetAlliance(2,c_allianceIdControl,1);
    enemy=PlayerGetAlliance(1,c_allianceIdControl,7);
    observer=PlayerGetAlliance(1,c_allianceIdControl,4);
    SA3_LeaveNotify(1);
    SA3_LeaveNotify(1);
    SA3_LeaveCheck("originalBalance",mins==PlayerGetPropertyInt(1,c_playerPropMinerals) && gas==PlayerGetPropertyInt(1,c_playerPropVespene));
    SA3_LeaveCheck("walletAvailable",mins>15);
    SA3_LeaveCheck("controlled",PlayerGetAlliance(1,c_allianceIdControl,2) && PlayerGetAlliance(1,c_allianceIdControl,3));
    SA3_LeaveCheck("spending",PlayerGetAlliance(1,c_allianceIdSpend,2) && PlayerGetAlliance(1,c_allianceIdSpend,3));
    SA3_LeaveCheck("visibility",PlayerGetAlliance(1,c_allianceIdVision,2));
    SA3_LeaveCheck("oneWay",backwards==PlayerGetAlliance(2,c_allianceIdControl,1) && !SA3_LeaveLinked[2][1]);
    SA3_LeaveCheck("enemyDenied",enemy==PlayerGetAlliance(1,c_allianceIdControl,7) && !SA3_LeaveLinked[1][7] && !SA3_LeaveEligible(1,7));
    SA3_LeaveCheck("observerDenied",observer==PlayerGetAlliance(1,c_allianceIdControl,4) && !SA3_LeaveEligible(1,4));
    SA3_LeaveCheck("invalidDenied",!SA3_LeaveEligible(1,1) && !SA3_LeaveEligible(1,5) && !SA3_LeaveEligible(1,8) && !SA3_LeaveEligible(0,2) && !SA3_LeaveEligible(1,13));
    SA3_LeaveCheck("noLock",TechTreeUpgradeCount(1,"LOCKINACTIVEPLAYER",c_techCountCompleteOnly)==0);
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperAdd,73);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperAdd,19);
    SA3_LeaveRefresh(1);
    SA3_LeaveRefresh(1);
    SA3_LeaveCheck("incomeOnce",PlayerGetPropertyInt(1,c_playerPropMinerals)==mins+73 && PlayerGetPropertyInt(1,c_playerPropVespene)==gas+19);
    SA3_LeaveCheck("aliveDenied",!SA3_LeaveRebuild(2,1));
    SA3_LeaveCheck("sameOwner",UnitGetOwner(hull)==1 && UnitGetOwner(dock)==1);
    life=FixedToInt(UnitGetPropertyFixed(hull,c_unitPropLifeMax,c_unitPropCurrent));
    count=TechTreeUpgradeCount(1,"TerranALLLinearUpgrade6A",c_techCountCompleteOnly);
    improve=Order(AbilityCommand("LinearUpgradesBHAC",0));
    SA3_LeaveCheck("researchValid",UnitOrderIsValid(hull,improve));
    SA3_LeaveCheck("researchOrdered",UnitIssueOrder(hull,improve,c_orderQueueAddToEnd));
    Wait(5.0,c_timeGame);
    SA3_LeaveLog("researchLevelDelta",TechTreeUpgradeCount(1,"TerranALLLinearUpgrade6A",c_techCountCompleteOnly)-count);
    SA3_LeaveLog("maxLifeDelta",FixedToInt(UnitGetPropertyFixed(hull,c_unitPropLifeMax,c_unitPropCurrent))-life);
    SA3_LeaveNotify(3);
    SA3_LeaveRefresh(1);
    SA3_LeaveCheck("secondDeparture",!SA3_LeaveEligible(1,3) && !PlayerGetAlliance(1,c_allianceIdControl,3) && !PlayerGetAlliance(1,c_allianceIdSpend,3) && PlayerGetAlliance(1,c_allianceIdControl,2));
    UnitKill(hull);
    Wait(2.0,c_timeGame);
    SA3_LeaveCheck("destroyed",!UnitIsAlive(hull));
    SA3_LeaveCheck("enemyNoOrder",!SA3_LeaveRebuild(7,1) && !SA3_LeaveRebuild(4,1) && !SA3_LeaveRebuild(3,1));
    SA3_LeaveCheck("noSwap",!SA3_TrialRebuild(1,3));
    lives=PlayerGetPropertyInt(1,c_playerPropCustom);
    SA3_LeaveLog("beforeLives",lives);
    ordered=false;
    for(tries=0;tries<12;tries+=1){
        if(SA3_LeaveRebuild(2,1)){ordered=true;break;}
        Wait(1.0,c_timeGame);
    }
    SA3_LeaveCheck("rebuildOrder",ordered);
    if(ordered){
        SA3_LeaveCheck("duplicateDenied",!SA3_LeaveRebuild(2,1));
        Wait(0.5,c_timeGame);
        SA3_LeaveLog("livesUsed",lives-PlayerGetPropertyInt(1,c_playerPropCustom));
        Wait(61.5,c_timeGame);
        replacement=SA3_TrialHull[1];
        SA3_LeaveCheck("rebuilt",replacement!=null && replacement!=hull && UnitIsAlive(replacement) && UnitGetOwner(replacement)==1 && UnitGetType(replacement)=="MayhemCarrier");
        if(replacement!=null && UnitIsAlive(replacement)){
            SA3_LeaveLog("rebuiltLifeDelta",FixedToInt(UnitGetPropertyFixed(replacement,c_unitPropLifeMax,c_unitPropCurrent))-life);
        }
    }
    SA3_LeaveLog("done",1);
    return true;
}
'''.encode()


def ordinary():
    """A separate run through the original command card, without a trial grant."""
    def change(script, old, new):
        old, new = old.encode(), new.encode()
        if script.count(old) != 1:
            raise ValueError(old)
        return script.replace(old, new)

    query = 'UnitGroupUnit(UnitGroup("MinotaurBattlecruiser",1,RegionEntireMap(),UnitFilter(0,0,0,0),1),1)'
    order = 'Order(AbilityCommand("TrainFlagshipDockTerranDominion",1))'
    train = f'UnitIssueOrder(SA3_TrialBase(1),{order},c_orderQueueAddToEnd)'
    script = change(_TEST, 'SA3_LeaveCheck("enabled",SA3_TestFleetOn);',
                    'SA3_LeaveCheck("standard",SA3_TrialChoice[1]==0);')
    script = change(script, 'SA3_TrialOrder(1,6)', train)
    script = change(script, 'Wait(62.0,c_timeGame);', 'Wait(22.0,c_timeGame);')
    script = change(script, 'Wait(61.5,c_timeGame);', 'Wait(21.5,c_timeGame);')
    script = change(script, 'if(SA3_LeaveRebuild(2,1)){ordered=true;',
                    f'if(SA3_LeaveEligible(1,2) && UnitOrderIsValid(dock,{order}) && {train}){{ordered=true;')
    script = change(script, '"duplicateDenied",!SA3_LeaveRebuild(2,1)',
                    '"noTrialConversion",!SA3_LeaveRebuild(2,1) && SA3_TrialChoice[1]==0')
    return (script.replace(b'LinearUpgradesBHAC', b'LinearUpgradesBBC')
            .replace(b'MayhemCarrier', b'MinotaurBattlecruiser')
            .replace(b'SA3_TrialHull[1]', query.encode()))


def prepare(normal=False):
    ar = base.src()
    try:
        ch = integrate.build(ar)
        raw = ch.pop(base.code)
        return ar, ch, base.probe(simulated(raw), ordinary() if normal else _TEST, 38)
    except Exception:
        ar.file.close()
        raise


def create(label, normal=False):
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9]{1,24}', label):
        raise ValueError('Use a simple unused test label')
    ar, ch, sc = prepare(normal)
    try:
        base.laboratory(label, sc, ar, ch)
    finally:
        ar.file.close()


def verify():
    ar = base.src()
    try:
        before = tower.apply(registry.apply(ar.read_file(base.code)))
        after = leaver.apply(before)
        assert b'"LOCKINACTIVEPLAYER"' not in after
        assert after.count(b'lI1I1l1I(l1llll1I());SA3_LeaveNotify(EventPlayer());') == 1
        for token in (b'GameOver(', b'MmLowCommitThreshold.Il11llIl=true;', b'PlayerGroupRemove(',
                      b'SA3_FinishStats(', b'SA3_RegisterTrial(', b'l11II1I1(II1I1Ill,'):
            assert after.count(token) == before.count(token), token
        assert b'PlayerModifyProperty' not in leaver._BODY and b'UnitSetOwner' not in leaver._BODY
        assert b'PlayerSetAlliance(q,' not in leaver._BODY
        assert leaver.apply(b'// offset\n' + before) == b'// offset\n' + after
        live = integrate.build(ar)[base.code]
        assert live.count(b'SA3_LeaveInit();') == 1
        assert b'sa3LeaveProof' not in live and b'SA3_BallotTest' not in live
        assert b'SA3_TrialChoice[p]!=i' in live and b'SA3_TrialCanSelect(p,i)' in live
        assert simulated(live) != live
        assert ordinary().count(b'TrainFlagshipDockTerranDominion') == 3
        assert b'MayhemCarrier' not in ordinary()
        print('S006 static checks passed; no client started')
    finally:
        ar.file.close()


if __name__ == '__main__':
    if len(sys.argv) > 1:
        create(sys.argv[1], '--normal' in sys.argv[2:])
    else:
        verify()
