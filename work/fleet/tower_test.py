"""Build a single-player S008 lab copy. No game launch or production writes.

Run with one human, -vote Terran. Observe at loops 570, 602, 634, 666,
698, 730, 762, 794, 832. Read the isolated SA3Fleet<label> bank.
"""
import sys
from fleet.base import src,code,probe,laboratory
from fleet import integrate,tower

BODY=br'''
bank sa3TowerBank;
unit sa3TowerFocus;
string sa3TowerCase;
void SA3_TLog(string key,int n){
    BankValueSetFromInt(sa3TowerBank,"Tower",sa3TowerCase+key,n);
}
unit SA3_TSpawn(string id,int owner,fixed offset){
    return UnitGroupUnit(UnitCreate(1,id,c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,owner,Point(76.0+offset,186.0),0.0),1);
}
bool SA3_TWatch(bool tc,bool run){
    if(!run || sa3TowerFocus==null || EventUnit()!=sa3TowerFocus){return true;}
    SA3_TLog("death",EventUnitDamageSourcePlayer());
    SA3_TLog("victim",EventPlayer());
    SA3_TLog("suicide",StringLength(EventUnitDamageEffect()));
    return true;
}
void SA3_TCase(string tag,string kind,unit attacker,int victim,int scenario){
    unit tower=SA3_TSpawn(kind,victim,1.0);
    unit other;
    int ore;
    int gas;
    int custom;
    int kills;
    int deaths;
    int streak;
    int bankKills;
    fixed start;
    sa3TowerFocus=tower;
    sa3TowerCase=tag;
    Wait(0.5,c_timeGame);
    SA3_TLog("owner",UnitGetOwner(tower));
    SA3_TLog("ore",UnitGetPropertyInt(tower,c_unitPropBountyMinerals,true));
    SA3_TLog("gas",UnitGetPropertyInt(tower,c_unitPropBountyVespene,true));
    SA3_TLog("custom",UnitGetPropertyInt(tower,c_unitPropBountyCustom,true));
    if(scenario==0){
        UnitSetPropertyFixed(tower,c_unitPropShields,0.0);
        UnitSetPropertyFixed(tower,c_unitPropLife,10.0);
    }
    ore=PlayerGetPropertyInt(1,c_playerPropMinerals);
    gas=PlayerGetPropertyInt(1,c_playerPropVespene);
    custom=PlayerGetPropertyInt(1,c_playerPropCustom);
    kills=DefaultParticleGravity[1].musicLoop;
    deaths=DefaultParticleGravity[victim].powerState;
    bankKills=InputManager[1].musicLoop;
    streak=KeSystemTime.lIlIll11[1];
    start=GameGetMissionTime();
    if(scenario!=3){UnitCreateEffectUnit(attacker,"SA3Burst",tower);}
    if(scenario==1 || scenario==4 || scenario==5){Wait(0.0625,c_timeGame);}
    if(scenario==2){Wait(0.125,c_timeGame);}
    if(scenario==4){
        SA3_TowerRemember(tower,1,0.0);
        SA3_TowerRemember(tower,victim,150.0);
        SA3_TowerRemember(tower,13,150.0);
        SA3_TowerRemember(tower,14,150.0);
        SA3_TowerRemember(tower,0,150.0);
    }
    if(scenario==5){
        other=SA3_TSpawn(kind,victim,12.0);
        SA3_TLog("other",SA3_TowerRecent(other,16));
        UnitRemove(other);
    }
    SA3_TLog("age",FixedToInt(10000.0*(GameGetMissionTime()-start)));
    SA3_TLog("source",FixedToInt(UnitGetCustomValue(tower,6)));
    SA3_TLog("would",SA3_TowerRecent(tower,16));
    SA3_TLog("preserve",SA3_TowerRecent(tower,2));
    if(scenario!=0){UnitKill(tower);}
    Wait(1.0,c_timeGame);
    SA3_TLog("oreDelta",PlayerGetPropertyInt(1,c_playerPropMinerals)-ore);
    SA3_TLog("gasDelta",PlayerGetPropertyInt(1,c_playerPropVespene)-gas);
    SA3_TLog("customDelta",PlayerGetPropertyInt(1,c_playerPropCustom)-custom);
    SA3_TLog("kills",DefaultParticleGravity[1].musicLoop-kills);
    SA3_TLog("deaths",DefaultParticleGravity[victim].powerState-deaths);
    SA3_TLog("bank",InputManager[1].musicLoop-bankKills);
    SA3_TLog("streak",KeSystemTime.lIlIll11[1]-streak);
    if(UnitIsAlive(tower)){SA3_TLog("alive",1);UnitRemove(tower);}
    sa3TowerFocus=null;
    BankSave(sa3TowerBank);
    Wait(0.375,c_timeGame);
}
bool SA3_BallotTest(bool tc,bool run){
    int enemy=14;
    unit caster;
    unit friend;
    if(!run || GameIsOnline() || !sa3SoloStart){return true;}
    if(PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.I11111ll[2],1)){enemy=13;}
    sa3TowerBank=InputManager[1].l1lIlIlI;
    sa3TowerCase="Init";
    TriggerAddEventUnitDied(TriggerCreate("SA3_TWatch"),null);
    caster=SA3_TSpawn("ResourceContainerProtoss",1,-28.0);
    if(SA3_TowerEnemy(enemy,1)){SA3_TLog("enemy",enemy);}
    if(PlayerGetState(enemy,c_playerStateGivesBounty)){SA3_TLog("bounty",1);}
    friend=SA3_TSpawn("MissileWeaponPlatform",27-enemy,-9.0);
    SA3_TowerRemember(friend,1,200.0);
    SA3_TLog("ally",SA3_TowerRecent(friend,16));
    UnitRemove(friend);
    BankSave(sa3TowerBank);
    SA3_TCase("Direct","MissileWeaponPlatform",caster,enemy,0);
    SA3_TCase("Recent","MissileWeaponPlatform",caster,enemy,1);
    SA3_TCase("Late","MissileWeaponPlatform",caster,enemy,2);
    SA3_TCase("Never","MissileWeaponPlatform",caster,enemy,3);
    SA3_TCase("Beam","NullSpaceBeamPlatform",caster,enemy,4);
    SA3_TCase("Void","VoidThrasherArmada",caster,enemy,5);
    SA3_TCase("Other","HeavyBattlecruiser",caster,enemy,1);
    SA3_TCase("Same","MissileWeaponPlatform",caster,enemy,6);
    sa3TowerCase="Init";
    SA3_TLog("done",1);
    BankSave(sa3TowerBank);
    return true;
}
'''

def create(label,candidate=None):
    if candidate:
        ar=integrate.mpyq.MPQArchive(str(integrate.folder/candidate/integrate.dst))
        ch={code:ar.read_file(code)}
    else:
        ar=src()
        ch=integrate.build(ar)
    script=ch.pop(code)
    if b'int SA3_TowerKiller(' not in script:
        script=tower.apply(script)
    # Record the player's resolved ID at the existing scoring path, separately
    # from the engine's unmodified event source. Keep this branch test-only.
    marker=b'sa3TowerPlayer=SA3_TowerKiller(l1111IlI,SePrivilegeObjectAuditAlarm());'
    assert script.count(marker)==1
    script=script.replace(b'bool SA3_TowerBody(unit tower){',b'unit sa3TowerProofTarget;\nint sa3TowerProofPlayer;\nbool SA3_TowerBody(unit tower){',1)
    script=script.replace(marker,marker+b'if(l1111IlI==sa3TowerProofTarget){sa3TowerProofPlayer=sa3TowerPlayer;}',1)
    body=BODY.replace(b'sa3TowerFocus=tower;',b'sa3TowerFocus=tower;sa3TowerProofTarget=tower;sa3TowerProofPlayer=-99;')
    body=body.replace(b'SA3_TLog("kills",',b'SA3_TLog("resolved",sa3TowerProofPlayer);SA3_TLog("kills",')
    laboratory(label,probe(script,body,34),ar,ch)

if __name__=='__main__':
    create(*sys.argv[1:])
