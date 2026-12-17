"""S008: credit a narrowly timed base-tower accident in the original death handler.

The game's three targetable tower bodies are heroic. The two underlying
magazine holders (NullSpaceBeamPlatformBase / VoidThrasherBASE) are not
scored bodies. Their original team bounty handler is left entirely intact.
"""
_LIB=br'''
// The shipped map never reads or writes custom values 6 or 7. Both live on
// the actual damage target; other towers and respawns have separate storage.
bool SA3_TowerBody(unit tower){
    string kind=UnitGetType(tower);
    return kind=="MissileWeaponPlatform" || kind=="NullSpaceBeamPlatform" || kind=="VoidThrasherArmada";
}
bool SA3_TowerEnemy(int owner,int attacker){
    if(attacker<1 || attacker>12 || owner<1 || owner>14 || owner==attacker){return false;}
    if(PlayerType(attacker)!=c_playerTypeUser || PlayerStatus(attacker)!=c_playerStatusActive){return false;}
    return !PlayerGetAlliance(attacker,c_allianceIdPassive,owner) && !PlayerGetAlliance(owner,c_allianceIdPassive,attacker);
}
void SA3_TowerRemember(unit tower,int p,fixed amount){
    int owner;
    if(amount<=0.0 || p<1 || p>12 || tower==null || !SA3_TowerBody(tower)){return;}
    owner=UnitGetOwner(tower);
    if(!SA3_TowerEnemy(owner,p)){return;}
    UnitSetCustomValue(tower,6,IntToFixed(owner*16+p));
    UnitSetCustomValue(tower,7,GameGetMissionTime());
}
bool SA3_TowerDamage(bool check,bool run){
    if(run){SA3_TowerRemember(EventUnit(),EventUnitDamageSourcePlayer(),EventUnitDamageAmount());}
    return true;
}
int SA3_TowerRecent(unit tower,int original){
    fixed age;
    int owner;
    int source;
    // Trust an existing player slot even after disconnect or shared control.
    // The engine may already have paid that slot. Never issue a second reward.
    if(original>=1 && original<=12){return original;}
    if(tower==null || !SA3_TowerBody(tower)){return original;}
    owner=UnitGetOwner(tower);
    source=FixedToInt(UnitGetCustomValue(tower,6))-owner*16;
    if(!SA3_TowerEnemy(owner,source)){return original;}
    age=GameGetMissionTime()-UnitGetCustomValue(tower,7);
    if(age<0.0 || age>0.1){return original;}
    return source;
}
int SA3_TowerKiller(unit tower,int original){
    int source=SA3_TowerRecent(tower,original);
    if(source!=original){
        UnitSetCustomValue(tower,6,0.0);
        // The engine awards KillResource only to its own credited player.
        // This separate payment is the missing personal bounty and is only
        // made for a replacement. The pre-existing team payout is untouched.
        PlayerModifyPropertyInt(source,c_playerPropMinerals,c_playerPropOperAdd,UnitGetPropertyInt(tower,c_unitPropBountyMinerals,true));
        PlayerModifyPropertyInt(source,c_playerPropVespene,c_playerPropOperAdd,UnitGetPropertyInt(tower,c_unitPropBountyVespene,true));
        PlayerModifyPropertyInt(source,c_playerPropCustom,c_playerPropOperAdd,UnitGetPropertyInt(tower,c_unitPropBountyCustom,true));
    }
    return source;
}
'''

def _once(src,a,b):
    if src.count(a)!=1:
        raise ValueError('Unexpected tower hook '+repr(a))
    return src.replace(a,b,1)

def apply(raw:bytes)->bytes:
    if b'SA3_TowerKiller(' in raw:
        raise ValueError('S008 already installed')
    start=raw.index(b'bool\nIIl1I1l(bool')
    end=raw.index(b'Il111Il1(){l11I1llll=',start)
    fn=raw[start:end]
    native=b'SePrivilegeObjectAuditAlarm()'  # libNtve_gf_KillingPlayer
    assert fn.count(native)==10 and fn.count(b'"PlayerBountyKillStreakLevel"')==8
    assert fn.count(b'IlllIll(llI11lII,ll1llllll,II1l());')==2
    fn=_once(fn,b'IlllI1I;l1111IlI=II1l();',b'IlllI1I;int sa3TowerPlayer;l1111IlI=II1l();')
    # Cache one resolved player before any wait. Existing local ll1llllll
    # still drives score, assists, messages and the unknown-source branch.
    fn=fn.replace(native,b'sa3TowerPlayer')
    marker=b'true;}physicalAddress=techDependency;'
    fn=_once(fn,marker,marker+b'sa3TowerPlayer=SA3_TowerKiller(l1111IlI,'+native+b');if(sa3TowerPlayer!='+native+b'){l1I111I1=sa3TowerPlayer;}')
    hook=b'll11l1III(); IllIlll1();'
    register=b' TriggerAddEventUnitDamaged(TriggerCreate("SA3_TowerDamage"),null,c_unitDamageTypeAny,c_unitDamageEither,null);'
    # The report's old cached amounts belong to the victim's flagship. NPC
    # towers do not have a flagship. Read the same bounty as the game uses
    # for both direct and replacement tower kills, without editing assists.
    result=raw[:start]+fn+raw[end:]
    pay_start=result.index(b'void\nIlllIll(int\nIlIl1I11,int\nI11l1lll,unit IIlIl1lI){')
    pay_end=result.index(b'\nl1lI1l11(int',pay_start)
    reward=result[pay_start:pay_end]
    paid=(b'IlI11ll1=I1IIIl(DefaultParticleGravity[llI11lII].keyHandle);sa3RewardMinerals=IlI11ll1;'
          b'IlI11ll1=I1IIIl(DefaultParticleGravity[llI11lII].ll1I111);')
    display=(b'if(SA3_TowerBody(IIlIl1lI)){sa3RewardMinerals=UnitGetPropertyInt(IIlIl1lI,c_unitPropBountyMinerals,true);'
             b'IlI11ll1=UnitGetPropertyInt(IIlIl1lI,c_unitPropBountyVespene,true);}else{'+paid+b'}')
    reward=_once(reward,paid,display)
    return _once(result[:pay_start]+_LIB+reward+result[pay_end:],hook,hook+register)
