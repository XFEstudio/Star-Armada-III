"""Target only the active CN 1.2 combat events, before any gameplay actions.

Read-only native queries replace the original typed key/value handoffs. The
memoized values live on this invocation's stack; nothing survives a Wait,
changes the game clock, or branches on a player's frame rate.
"""
import re
from pathlib import Path

# Names checked against the typed dispatch entries in the 1.2 source.
READ = {
    'II1l':'EventUnit', 'l11l1I1':'EventUnitCreatedUnit',
    'l1I11111l':'UnitGetOwner', 'IlI1IlII':'UnitGetType',
    'l111I1I1':'EventUnitDamageEffect', 'l1llll1I':'EventPlayer',
    'lll1II':'UnitFilterMatch', 'llI1lIll':'UnitFilter',
    'lll11I':'UnitTypeTestFlag', 'l1I1ll':'TechTreeUnitCount',
    'SetPaddingMode':'UnitHasBehavior2', 'lIlIlIIl':'AbilityCommand',
    'll1l1I1ll':'UnitCheckAbilCmdState',
}
COND='if(l1I111llI){'
RUN='if(!l111I11I1){return\ntrue;}'


def one(s, src, dst):
    if s.count(src)!=1:
        raise ValueError((src[:42],s.count(src)))
    return s.replace(src,dst)


def direct(s):
    return re.sub(r'\b(\w+)(?=\()',lambda m:READ.get(m[0],m[0]),s)


def death(s, name, n):
    a=s.index(name+'(bool\n')
    b=s.index(RUN,a)+len(RUN)
    old=s[a:b]
    front,checks=old.split(COND)
    declarations,initial=front.split('l1111IlI=II1l();')
    # The native library's killing-unit getter returns EventUnitDamageSourceUnit().
    # A rejected unit never needs killer info. Do not touch later score logic.
    expected=('l1I111I1=l1I11111l(l11I1l1II());inputKey=IlI1IlII(l11I1l1II());'
              'l11llIlI=IlI1IlII(II1l());')
    delayed=('sa3Killer=EventUnitDamageSourceUnit();'
             'l1I111I1=UnitGetOwner(sa3Killer);inputKey=UnitGetType(sa3Killer);')
    if name!='lll1l11lI':
        expected+=('techDependency=l1I11111l(II1l());llI11lII=l1I11111l(II1l());'
                   'll1llllll=l1I11111l(l11I1l1II());')
        delayed+='techDependency=sa3VictimOwner;llI11lII=sa3VictimOwner;ll1llllll=l1I111I1;'
    assert initial==expected
    assert checks.count('IlI1IlII(')==n
    calls=direct(checks).replace('UnitGetType(EventUnit())','l11llIlI')
    calls=calls.replace('UnitGetType(l1111IlI)','l11llIlI').replace('EventUnit()','l1111IlI')
    pre='unit sa3Killer;\n'
    setup='l1111IlI=EventUnit();'
    if name!='lll1l11lI':
        pre+='int sa3VictimOwner;\n'
        setup+='sa3VictimOwner=UnitGetOwner(l1111IlI);'
        calls=one(calls,'UnitGetOwner(l1111IlI)','sa3VictimOwner')
    if 'EventUnitDamageEffect()' in calls:
        assert calls.count('EventUnitDamageEffect()')==6
        pre+='string sa3Cause;\n'
        calls='sa3Cause=EventUnitDamageEffect();'+calls.replace('EventUnitDamageEffect()','sa3Cause')
    # Read the type only after the hero/behavior filters. Preserve the
    # action-only (checkConditions=false) path as well as condition-only calls.
    read_type='l11llIlI=UnitGetType(l1111IlI);'
    if name=='lll1l11lI':
        setup+=read_type
    else:
        q=calls.index('if(!((l11llIlI!=')
        calls=calls[:q]+read_type+calls[q:]
        calls=one(calls,'}'+RUN,'}else{'+read_type+'}'+RUN)
    new=declarations+pre+setup+COND+calls+delayed
    assert re.findall(r'"[^"]*"',new)==re.findall(r'"[^"]*"',old)
    return s[:a]+new+s[b:]


def born(s):
    a=s.index('l1I1IIlll(bool\n')
    b=s.index('I1lIll1I(l111I1,',a)
    original=s[a:b]
    front,actions=original.split(RUN)
    checks=direct(front).replace('EventUnitCreatedUnit()','sa3Created')
    checks=one(checks,'IIl1l1II="";l111I1=ll1I1lllI();',
               'unit sa3Created;string sa3ContextType;string sa3CreatedType;\n'
               'IIl1l1II="";sa3Created=EventUnitCreatedUnit();')
    beacon=r'if\(!\(\(TechTreeUnitCount\(EventPlayer\(\),"AdvRetrievalBeacon",[^;{}]+\{return\nfalse;\}'
    first,second=re.findall(beacon,checks)
    from probe import simplify
    assert simplify(first)==simplify(second)
    checks=one(checks,first+second,first+'sa3ContextType=UnitGetType(EventUnit());')
    assert checks.count('UnitGetType(EventUnit())')==71
    checks=checks.replace('UnitGetType(EventUnit())!=','sa3ContextType!=')
    assert checks.count('sa3ContextType!=')==70
    assert actions.count('IlI1IlII(l11l1I1())')==14
    actions='sa3CreatedType=UnitGetType(sa3Created);'+actions.replace('IlI1IlII(l11l1I1())','sa3CreatedType')
    # The temporary group has just one consumer, in the command-module case.
    assert len(re.findall(r'\bl111I1\b',s[a:s.index('void\nl11IIl11I()',a)]))==3
    new=checks+RUN+actions+'l111I1=PlayerGroupEmpty();'
    # Only the duplicate beacon guard may remove a catalog ID.
    literals=re.findall(r'"[^"]*"',original)
    literals.remove('"AdvRetrievalBeacon"')
    assert re.findall(r'"[^"]*"',new)==literals
    return s[:a]+new+s[b:]


def apply(raw):
    s=raw.decode('utf8')
    from trace import aliases
    assert all(aliases.get(k)==v for k,v in READ.items())
    assert aliases['l11I1l1II']=='libNtve_gf_KillingUnit'
    for name,n in [('lll1l11lI',13),('l1IIl11I1',93),('IIl1I1l',100)]:
        s=death(s,name,n)
    s=born(s)
    for name,expression in [('l1IlIIl11','IlI1IlII(II1l())'),('l1IIII1I1','IlI1IlII(l11l1I1())')]:
        p=s.index(name+'(bool\n')
        q=s.index(expression,p)
        assert q-p<210
        s=s[:q]+direct(expression)+s[q+len(expression):]
    s=one(s,'if(run){SA3_TowerRemember(EventUnit(),EventUnitDamageSourcePlayer(),EventUnitDamageAmount());}',
          '''int shooter;
    if(!run){return true;}
    shooter=EventUnitDamageSourcePlayer();
    if(shooter>=1 && shooter<=12){
        SA3_TowerRemember(EventUnit(),shooter,EventUnitDamageAmount());
    }''')
    # There are no preplaced tower bodies or morph-to-tower abilities in
    # this version. Subscribe in the existing creation listener, ahead
    # of its hero-only filter (including the magazine-spawned variants).
    tower=Path(__file__).with_name('battle_towers.galaxy').read_text('utf8')
    marker='int SA3_TowerRecent('
    s=one(s,marker,tower+'\n'+marker)
    hook='sa3Created=EventUnitCreatedUnit();'
    s=one(s,hook,hook+'SA3_AttachTower(sa3Created);')
    s=one(s,' TriggerAddEventUnitDamaged(TriggerCreate("SA3_TowerDamage"),null,c_unitDamageTypeAny,c_unitDamageEither,null);','')
    return s.encode('utf8')
