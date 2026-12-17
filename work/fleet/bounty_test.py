"""Offline bounty regression. No production map edits or client launch.

Build with bounty_test.py BountyA [candidate_folder]. Run play.py BountyA
608 624 640 656 672 704 736 with FLEET_ACTIONS=64:-tf yes. Verify with
bounty_test.py --verify BountyA. Slot 17 is a regular Minotaur control.
"""
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from fleet.integrate import src, build, code, folder, dst, mpyq, laboratory, probe
from fleet.hulls import get
from fleet.commons import HULLS

KINDS = (*HULLS, 'MinotaurBattlecruiser')
PHASES = {
    # Time, streak, death protection, tutorial protection.
    'base': (0, 0, 0, 0),
    'time': (1, 0, 0, 0),
    'streak': (0, 1, 0, 0),
    'death': (0, 0, 1, 0),
    'noob': (0, 0, 0, 1),
    'max': (19, 3, 0, 0),
    'mix': (19, 3, 1, 1),
    'reset': (0, 0, 0, 0),
    'kill': (1, 1, 0, 0),
}

BODY = br'''
bank bountyBank;
int bountyVictim;
unit[18] subjects;
int[18] baseOre;
int[18] baseGas;
int bountyErrors;
int bountySamples;
void bountyLog(string k,int v){BankValueSetFromInt(bountyBank,"Bounty",k,v);}
void bountyCheck(string k,int actual,int expected){
    bountyLog(k,actual);
    if(actual!=expected){bountyErrors+=1;}
}
unit bountySpawn(string kind,int p,point loc){
    unit u=UnitGroupUnit(UnitCreate(1,kind,c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,p,loc,0.0),1);
    int j;
    if(u!=null){
        UnitSetState(u,c_unitStateMoveSuppressed,true);
        for(j=1;j<=UnitWeaponCount(u);j+=1){UnitWeaponSetPeriodRemaining(u,j,120.0);}
    }
    return u;
}
void bountyAdd(int i,string kind,int m,int g){
    // Use a nonparticipant team owner so 17 simultaneous catalog specimens
    // cannot trigger the one-flagship training lock or player race changes.
    subjects[i]=bountySpawn(kind,bountyVictim,Point(130.0+IntToFixed(i%5)*10.0,140.0+IntToFixed(i/5)*10.0));
    baseOre[i]=m;
    baseGas[i]=g;
}
int bountyLevel(string tech){return TechTreeUpgradeCount(bountyVictim,tech,c_techCountCompleteOnly);}
void bountySet(string tech,int n){
    if(bountyLevel(tech)!=n){TechTreeUpgradeAddLevel(bountyVictim,tech,n-bountyLevel(tech));}
}
void bountyPhase(string tag,int t,int s,int d,int b){
    int i;
    int scale=2+t+s-2*d-2*b;
    string k;
    unit u;
    bountySet("PlayerBountyLevel",t);
    bountySet("PlayerBountyKillStreakLevel",s);
    bountySet("PlayerBountyDeath",d);
    bountySet("PlayerBountyNoob",b);
    Wait(0.25,c_timeGame);
    bountyCheck(tag+"T",bountyLevel("PlayerBountyLevel"),t);
    bountyCheck(tag+"S",bountyLevel("PlayerBountyKillStreakLevel"),s);
    bountyCheck(tag+"D",bountyLevel("PlayerBountyDeath"),d);
    bountyCheck(tag+"B",bountyLevel("PlayerBountyNoob"),b);
    for(i=1;i<=17;i+=1){
        k=tag+IntToString(i);
        u=subjects[i];
        if(u==null || !UnitIsAlive(u) || UnitGetOwner(u)!=bountyVictim){
            bountyErrors+=1;
            bountyLog(k+"Invalid",1);
        }else{
            bountyCheck(k+"M",UnitGetPropertyInt(u,c_unitPropBountyMinerals,true),baseOre[i]*scale/2);
            bountyCheck(k+"G",UnitGetPropertyInt(u,c_unitPropBountyVespene,true),baseGas[i]*scale/2);
            bountySamples+=2;
        }
    }
}
bool bountyDeath(bool tc,bool run){
    if(run && EventUnit()==subjects[2]){
        bountyLog("credited",EventUnitDamageSourcePlayer());
        bountyLog("deadOwner",EventPlayer());
    }
    return true;
}
bool SA3_BallotTest(bool tc,bool run){
    int beforeM;
    int beforeG;
    unit caster;
    unit target;
    if(!run || GameIsOnline() || !sa3SoloStart){return true;}
    bountyBank=InputManager[1].l1lIlIlI;
    bountyVictim=14;
    if(PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.I11111ll[2],1)){bountyVictim=13;}
    bountyLog("owner",bountyVictim);
    if(SA3_TestFleetOn){bountyLog("voted",1);}
    if(PlayerGetState(bountyVictim,c_playerStateGivesBounty)){bountyLog("givesBounty",1);}
    if(SA3_TowerEnemy(bountyVictim,1)){bountyLog("hostile",1);}
    @SPAWN@
    Wait(0.5,c_timeGame);
    @PHASES@
    bountyLog("errors",bountyErrors);
    bountyLog("samples",bountySamples);
    BankSave(bountyBank);
    target=subjects[2];
    if(target==null || !UnitIsAlive(target)){return true;}
    caster=bountySpawn("ResourceContainerProtoss",1,Point(76.0,186.0));
    if(caster==null){return true;}
    TriggerAddEventUnitDied(TriggerCreate("bountyDeath"),UnitRefFromUnit(target));
    Wait(0.375,c_timeGame);
    // Measure the immediate engine transfer separately from passive income.
    // No direct property changes to either player's currencies or kill count.
    UnitSetPropertyFixed(target,c_unitPropShields,0.0);
    UnitSetPropertyFixed(target,c_unitPropLife,10.0);
    beforeM=PlayerGetPropertyInt(1,c_playerPropMinerals);
    beforeG=PlayerGetPropertyInt(1,c_playerPropVespene);
    UnitCreateEffectUnit(caster,"SA3Burst",target);
    bountyLog("instantM",PlayerGetPropertyInt(1,c_playerPropMinerals)-beforeM);
    bountyLog("instantG",PlayerGetPropertyInt(1,c_playerPropVespene)-beforeG);
    Wait(0.0625,c_timeGame);
    bountyLog("paidM",PlayerGetPropertyInt(1,c_playerPropMinerals)-beforeM);
    bountyLog("paidG",PlayerGetPropertyInt(1,c_playerPropVespene)-beforeG);
    if(!UnitIsAlive(target)){bountyLog("dead",1);}
    bountyLog("done",1);
    BankSave(bountyBank);
    return true;
}
'''


def bases(ar, changes):
    units = {u.get('id'): u for u in ET.fromstring(get(changes, ar, 'Unit'))}
    return {kind: tuple(int(units[kind].find(f'KillResource[@index="{res}"]').get('value'))
                        for res in ('Minerals','Vespene')) for kind in KINDS}


def create(label, candidate=None):
    if candidate:
        ar = mpyq.MPQArchive(str(folder / candidate / dst))
        changes = {}
        script = ar.read_file(code)
    else:
        ar = src()
        changes = build(ar)
        script = changes.pop(code)
    prices = bases(ar, changes)
    spawn = '\n'.join(f'bountyAdd({i},"{kind}",{m},{g});'
                      for i, (kind, (m, g)) in enumerate(prices.items(), 1))
    phases = '\n'.join(f'bountyPhase("{key}",{t},{s},{d},{b});'
                       for key, (t,s,d,b) in PHASES.items())
    body = BODY.replace(b'@SPAWN@', spawn.encode()).replace(b'@PHASES@', phases.encode())
    laboratory(label, probe(script, body, 38), ar, changes)


def verify(label):
    bank = Path.home() / 'Documents/StarCraft II/Banks' / f'SA3Fleet{label}.SC2Bank'
    values = {k.get('name'): int(k.find('Value').get('int'))
              for k in ET.parse(bank).findall('.//Section[@name="Bounty"]/Key')}
    ar = mpyq.MPQArchive(str(folder / label / dst))
    prices = bases(ar, {})
    ar.file.close()
    # SC2 reports GivesBounty false for the AI team slot even when the engine
    # awards the complete KillResource value. Check both balance snapshots.
    expected = {'done':1, 'errors':0, 'samples':len(prices)*len(PHASES)*2,
                'voted':1, 'hostile':1, 'credited':1, 'dead':1}
    for tag, levels in PHASES.items():
        t, s, d, b = levels
        expected.update({tag + k: n for k, n in zip('TSDB', levels)})
        for i, (m,g) in enumerate(prices.values(), 1):
            for k, base in [('M',m),('G',g)]:
                expected[f'{tag}{i}{k}'] = base * (2+t+s-2*d-2*b)//2
    expected['deadOwner'] = values['owner']
    for k in 'MG':
        expected['instant'+k] = expected['kill2'+k]
        expected['paid'+k] = expected['kill2'+k]
    for i, kind in enumerate(prices, 1):
        print(i, kind, *(f"{tag}={values.get(tag+str(i)+'M')}/{values.get(tag+str(i)+'G')}" for tag in PHASES))
    print('F02 payout', {k:values.get(k) for k in ('credited','instantM','instantG','paidM','paidG','dead')})
    print('AI GivesBounty flag:', values.get('givesBounty', 0))
    errors = {k:(values.get(k),n) for k,n in expected.items() if values.get(k)!=n}
    if errors:
        raise AssertionError(errors)
    print('Verified:', values['samples'], 'bounty values, real F02 kill credited to player 1')


if __name__ == '__main__':
    if sys.argv[1] == '--verify':
        verify(sys.argv[2])
    else:
        create(*sys.argv[1:])
