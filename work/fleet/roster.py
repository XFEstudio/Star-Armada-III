"""Offline roster matrix. From the workspace root run roster.py Matrix1 [start] [end].

One isolated lab copy and bank per label, one fresh match per ship, one client.
No screenshot or foreground input. The lab trigger is never part of build().
"""
from pathlib import Path
import argparse
import json
import math
import os
import re
import sys
import time
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'work'), str(ROOT / '.deps')]
GAME_HZ = 16
ORDER_AT = 38
TIMING_TOLERANCE = 4  # command dispatch and polling may span a few game loops

PROBE = br'''
int sa3ProbeIndex=0;
bank sa3MatrixBank;
string sa3MatrixSection;
void SA3_MatrixInt(string k,int v){
    BankValueSetFromInt(sa3MatrixBank,sa3MatrixSection,k,v);
}
void SA3_MatrixFlag(string k,bool flag){
    if(flag){SA3_MatrixInt(k,1);}else{SA3_MatrixInt(k,0);}
}
int SA3_MatrixTick(){
    return FixedToInt(GameGetMissionTime()*16.0);
}
// Poll registration every simulation tick, not just at the expected finish.
// A premature completion (e.g. a sandbox speedup) must also fail the check.
unit SA3_MatrixWait(unit old,int started,int expected,string phase){
    unit current;
    int elapsed;
    while(true){
        current=SA3_TrialHull[1];
        elapsed=SA3_MatrixTick()-started;
        if(current!=null && current!=old && UnitIsAlive(current)){
            SA3_MatrixInt(phase+"Ticks",elapsed);
            return current;
        }
        if(elapsed>expected+160){
            SA3_MatrixInt(phase+"Ticks",-1);
            BankSave(sa3MatrixBank);
            return null;
        }
        Wait(0.0625,c_timeGame);
    }
    return null;
}
bool SA3_MatrixRegistered(unit ship){
    int team;
    int slot;
    for(team=1;team<=2;team+=1){
        for(slot=1;slot<=6;slot+=1){
            if(AsymmetricKeyAlgorithm.Il1l111I[team][slot]==1 && DefaultResourceRegeneration.lII1l1lI[team][slot]==ship){return true;}
        }
    }
    return false;
}
void SA3_MatrixRebuild(unit old,int i,int expected){
    unit dock;
    unit rebuilt;
    int started;
    int n;
    abilcmd ability=AbilityCommand("SA3TestYard",i-1);
    order cmd=Order(ability);
    if(!UnitIsAlive(old)){return;}
    SA3_MatrixInt("killLoop",SA3_MatrixTick());
    UnitKill(old);
    Wait(2.0,c_timeGame);
    SA3_MatrixFlag("dead",!UnitIsAlive(old));
    BankSave(sa3MatrixBank);
    // Keep the death handler, life cost, selector lock and real queue intact.
    // Waiting for a death lock to clear is separate from time in production.
    for(n=0;n<300;n+=1){
        dock=SA3_TrialBase(1);
        if(dock!=null && UnitIsAlive(dock) && UnitOrderIsValid(dock,cmd)){break;}
        Wait(0.25,c_timeGame);
    }
    SA3_MatrixFlag("rebuildValid",n<300);
    if(n>=300){return;}
    SA3_MatrixFlag("rebuildMenu",!UnitCheckAbilCmdState(dock,ability,c_cmdStateHidden));
    SA3_MatrixFlag("rebuildSelect",SA3_TrialCanSelect(1,i));
    SA3_MatrixInt("beforeRebuildLives",PlayerGetPropertyInt(1,c_playerPropCustom));
    started=SA3_MatrixTick();
    SA3_MatrixInt("rebuildLoop",started);
    SA3_MatrixFlag("rebuildOrdered",UnitIssueOrder(dock,cmd,c_orderQueueAddToEnd));
    Wait(0.5,c_timeGame);
    SA3_MatrixFlag("rebuildQueued",UnitQueueItemGet(dock,1,1)!="");
    SA3_MatrixInt("rebuildLives",PlayerGetPropertyInt(1,c_playerPropCustom));
    BankSave(sa3MatrixBank);
    rebuilt=SA3_MatrixWait(old,started,expected,"rebuild");
    if(rebuilt==null){return;}
    Wait(1.0,c_timeGame);
    SA3_MatrixFlag("newHull",rebuilt!=old && UnitIsAlive(rebuilt) && UnitGetOwner(rebuilt)==1 && UnitGetType(rebuilt)==SA3_TrialType(i));
    SA3_MatrixFlag("rebuildRegistered",SA3_MatrixRegistered(rebuilt) && SA3_TrialChoice[1]==i);
    SA3_MatrixFlag("rebuildDuplicate",SA3_TrialCanSelect(1,i));
    SA3_MatrixInt("endLives",PlayerGetPropertyInt(1,c_playerPropCustom));
}
bool SA3_ProbeChat(bool tc,bool run){
    int n;
    string msg;
    if(!run || GameIsOnline() || EventPlayer()!=1){return true;}
    msg=EventChatMessage(false);
    for(n=1;n<=15;n+=1){
        if(msg=="-probe "+IntToString(n)){sa3ProbeIndex=n;}
    }
    return true;
}
bool SA3_BallotTest(bool tc,bool run){
    int i=sa3ProbeIndex;
    int n;
    int started;
    int expected;
    int alternatives=0;
    int panel;
    int gold;
    int gas;
    int visible=0;
    unit ship;
    unit dock;
    order cmd;
    if(!run || GameIsOnline()){return true;}
    sa3MatrixBank=InputManager[1].l1lIlIlI;
    sa3MatrixSection="Roster"+IntToString(i);
    SA3_MatrixInt("index",i);
    SA3_MatrixFlag("solo",sa3SoloStart);
    SA3_MatrixInt("ballot",sa3FleetVote[1]);
    SA3_MatrixFlag("vote",SA3_TestFleetOn);
    SA3_MatrixInt("unlock",TechTreeUpgradeCount(1,"SA3TrialAccess",c_techCountCompleteOnly));
    dock=SA3_TrialBase(1);
    SA3_MatrixFlag("base",dock!=null);
    BankSave(sa3MatrixBank);
    if(i<1 || i>15 || dock==null || !sa3SoloStart){return true;}
    cmd=Order(AbilityCommand("SA3TestYard",i-1));
    SA3_MatrixFlag("has",UnitAbilityExists(dock,"SA3TestYard"));
    SA3_MatrixFlag("allowed",TechTreeAbilityIsAllowed(1,AbilityCommand("SA3TestYard",i-1)));
    SA3_MatrixInt("lives",PlayerGetPropertyInt(1,c_playerPropCustom));
    SA3_MatrixFlag("menu",!UnitCheckAbilCmdState(dock,AbilityCommand("SA3TestYard",i-1),c_cmdStateHidden));
    SA3_MatrixFlag("valid",UnitOrderIsValid(dock,cmd));
    SA3_MatrixFlag("select",SA3_TrialCanSelect(1,i));
    expected=SA3_MatrixExpected(i);
    SA3_MatrixInt("expectedTicks",expected);
    started=SA3_MatrixTick();
    SA3_MatrixInt("buildLoop",started);
    SA3_MatrixFlag("ordered",UnitIssueOrder(dock,cmd,c_orderQueueAddToEnd));
    Wait(0.5,c_timeGame);
    SA3_MatrixInt("after",PlayerGetPropertyInt(1,c_playerPropCustom));
    SA3_MatrixFlag("queued",UnitQueueItemGet(dock,1,1)!="");
    SA3_MatrixFlag("queueDuplicate",SA3_TrialCanSelect(1,i));
    BankSave(sa3MatrixBank);
    ship=SA3_MatrixWait(null,started,expected,"build");
    Wait(2.5,c_timeGame);
    SA3_MatrixInt("choice",SA3_TrialChoice[1]);
    SA3_MatrixInt("selected",TechTreeUpgradeCount(1,"FlagshipSelected",c_techCountCompleteOnly));
    SA3_MatrixInt("lock",TechTreeUpgradeCount(1,"LOCKFLAGSHIPSA3Trial",c_techCountCompleteOnly));
    SA3_MatrixFlag("hashed",HashIterationCount[1]!="");
    SA3_MatrixFlag("alive",ship!=null && UnitIsAlive(ship));
    if(ship!=null){
        SA3_MatrixFlag("type",UnitGetType(ship)==SA3_TrialType(i));
        SA3_MatrixInt("owner",UnitGetOwner(ship));
    }
    SA3_MatrixFlag("registered",ship!=null && SA3_MatrixRegistered(ship));
    SA3_MatrixFlag("possibleDuplicate",SA3_TrialCanSelect(1,i));
    for(n=1;n<=15;n+=1){
        if(n!=i && SA3_TrialCanSelect(1,n)){alternatives+=1;}
    }
    SA3_MatrixInt("switch",alternatives);
    BankSave(sa3MatrixBank);
    if(ship!=null && UnitIsAlive(ship)){
        SA3_MatrixFlag("duplicateOrder",SA3_TrialOrder(1,i));
        SA3_MatrixFlag("switchOrder",SA3_TrialOrder(1,(i%15)+1));
        SA3_MatrixFlag("upgrade",SA3_TestLevel(i,ship));
        SA3_MatrixInt("beforeHP",sa3ResearchBefore);
        SA3_MatrixInt("afterHP",sa3ResearchAfter);
        SA3_MatrixFlag("stillAlive",UnitIsAlive(ship));
        SA3_MatrixInt("finalLives",PlayerGetPropertyInt(1,c_playerPropCustom));
        panel=DialogControlHookupStandard(c_triggerControlTypeCommandPanel,"UIContainer/ConsoleUIContainer/CommandPanel");
        UnitClearSelection(1);
        UnitSelect(ship,1,true);
        Wait(1.0,c_timeGame);
        libNtve_gf_SetDialogItemSubmenu(panel,"0002",PlayerGroupSingle(1));
        Wait(3.0,c_timeGame);
        libNtve_gf_SetDialogItemSubmenu(panel,SA3_ResourcePage(i),PlayerGroupSingle(1));
        for(n=0;n<8;n+=1){
            if(!UnitCheckAbilCmdState(ship,AbilityCommand("TrainResourceManagementAndJettisonNeutral",n),c_cmdStateHidden)){visible+=1;}
        }
        SA3_MatrixInt("conversions",visible);
        SA3_MatrixFlag("noSwap",!UnitOrderIsValid(dock,Order(AbilityCommand("SA3TestYard",i%15))));
        SA3_MatrixFlag("stop",UnitAbilityExists(ship,"HoldFireWeaponsFree"));
        if(i==1 || i==8){
            SA3_MatrixFlag("cocoon",UnitBehaviorCount(ship,"Cocoon")>0);
            if(i==1){UnitIssueOrder(ship,Order(AbilityCommand("CocoonMassive",1)),c_orderQueueReplace);}
            else{UnitIssueOrder(ship,Order(AbilityCommand("CocoonLarge",1)),c_orderQueueReplace);}
        }
        Wait(5.0,c_timeGame);
        SA3_MatrixFlag("awake",UnitBehaviorCount(ship,"Cocoon")==0);
        UnitIssueOrder(ship,Order(AbilityCommand("HoldFireWeaponsFree",0)),c_orderQueueAddToEnd);
        Wait(4.0,c_timeGame);
        SA3_MatrixFlag("holding",UnitBehaviorCount(ship,"HoldFireAutomaticWeapons")>0);
        UnitIssueOrder(ship,Order(AbilityCommand("HoldFireWeaponsFree",1)),c_orderQueueAddToEnd);
        Wait(22.0,c_timeGame);
        SA3_MatrixFlag("resumed",UnitBehaviorCount(ship,"HoldFireAutomaticWeapons")==0);
        UnitSetPropertyFixed(ship,c_unitPropEnergy,UnitGetPropertyFixed(ship,c_unitPropEnergyMax,true));
        gold=PlayerGetPropertyInt(1,c_playerPropMinerals);
        gas=PlayerGetPropertyInt(1,c_playerPropVespene);
        cmd=Order(AbilityCommand("TrainResourceManagementAndJettisonNeutral",0));
        SA3_MatrixFlag("canExchange",UnitOrderIsValid(ship,cmd));
        SA3_MatrixFlag("exchange",UnitIssueOrder(ship,cmd,c_orderQueueAddToEnd));
        Wait(0.5,c_timeGame);
        SA3_MatrixInt("mineralCost",gold-PlayerGetPropertyInt(1,c_playerPropMinerals));
        Wait(12.0,c_timeGame);
        SA3_MatrixInt("gasGain",PlayerGetPropertyInt(1,c_playerPropVespene)-gas);
        BankSave(sa3MatrixBank);
        SA3_CheckStores(ship,i);
        SA3_MatrixRebuild(ship,i,expected);
    }
    SA3_MatrixInt("doneLoop",SA3_MatrixTick());
    SA3_MatrixInt("done",1);
    BankSave(sa3MatrixBank);
    return true;
}
'''


def add_training_times(cases, abilities):
    """Use the actual release train rows, including any late table edits."""
    yard=ET.fromstring(abilities).find("CAbilTrain[@id='SA3TestYard']")
    if yard is None:raise ValueError("SA3TestYard is missing")
    body=['int SA3_MatrixExpected(int i){']
    for i,case in enumerate(cases,1):
        train,=yard.findall(f"InfoArray[@index='Train{i}']")
        unit,=train.findall("Unit")
        if unit.get("value")!=case['unit']:
            raise ValueError(f"Train{i} is not {case['unit']}")
        seconds=float(train.attrib["Time"])
        if not math.isfinite(seconds) or seconds<=0:
            raise ValueError(f"Invalid train time for {case['unit']}: {seconds}")
        ticks=math.ceil(seconds*GAME_HZ)
        case.update(trainSeconds=seconds,expectedTicks=ticks)
        body.append(f'    if(i=={i}){{return {ticks};}}')
    body.append('    return 0;\n}\n')
    return '\n'.join(body).encode('ascii')


def instrument(base, raw, research, extra):
    fixture=base.once(PROBE,b'bool SA3_ProbeChat',extra+b'bool SA3_ProbeChat')
    script=base.probe(raw,research+fixture,ORDER_AT)
    anchor=b'll11l1III(); IllIlll1();'
    events=''.join(' TriggerAddEventChatMessage(TriggerCreate("SA3_ProbeChat"),1,"-probe %d",true);'%n
                   for n in range(1,16)).encode('ascii')
    return base.once(script,anchor,anchor+events)


def sample_loops(case,bank,i):
    """Keep the original UI checks relative to launch, then follow the real requeue."""
    tick=ORDER_AT*GAME_HZ
    duration=case['expectedTicks']
    first=tick+duration
    # The utility and conversion cards are opened relative to launch. The
    # first store opens after 50.5s, with at most 6.5s spent per store.
    count=len(case['stores'])
    near_death=first+808+count*104+16
    fixed={0,64,95,320,400,tick,tick+8,first-2,first+4,near_death}
    fixed.update(first+x for x in (32,76,162,576,612,912) if first+x<near_death)
    last=0
    for n in sorted(fixed):
        while n-last>512:
            last+=512
            yield last
        yield n
        last=n
    limit=near_death+duration+GAME_HZ*100
    while last<limit:
        progress={}
        try:
            section=ET.fromstring(bank.read_bytes()).find(f'.//Section[@name="Roster{i}"]')
            if section is not None:
                progress={k.get('name'):int(k.find('Value').get('int')) for k in section.findall('Key')}
        except (OSError,ET.ParseError):
            pass
        if progress.get("done"):return
        n=last+GAME_HZ*2
        if "rebuildLoop" in progress:
            finish=progress["rebuildLoop"]+duration
            for next_tick in (finish-2,finish+4,finish+GAME_HZ*2):
                if next_tick>last:
                    n=min(next_tick,last+512)
                    break
        last=min(n,limit)
        yield last


def bank_result(bank, i, dest):
    last={}
    for _ in range(16):
        try:
            raw=bank.read_bytes()
            sections=ET.fromstring(raw)
            section=sections.find('.//Section[@name="Roster%d"]'%i)
            if section is None:
                section=sections.find('.//Section[@name="Roster0"]')
            if section is not None:
                last={k.get('name'):int(k.find('Value').get('int')) for k in section.findall('Key')}
                (dest/'proof.SC2Bank').write_bytes(raw)
                if last.get('done'):break
        except (OSError,ET.ParseError):
            pass
        time.sleep(.08)
    return last


def diagnose(i, case, proof, frames):
    if not proof:return ['没有取得本局探针记录，检查聊天触发、存档和脚本运行日志']
    required=dict(index=i,solo=1,ballot=1,vote=1,menu=1,unlock=1,base=1,has=1,allowed=1,
                  conversions=8,noSwap=1,stop=1,holding=1,resumed=1,awake=1,canExchange=1,exchange=1,
                  valid=1,select=1,ordered=1,queued=1,queueDuplicate=0,choice=i,selected=1,
                  lock=1,hashed=1,alive=1,type=1,owner=1,registered=1,possibleDuplicate=0,
                  switch=0,duplicateOrder=0,switchOrder=0,upgrade=1,stillAlive=1,
                  expectedTicks=case["expectedTicks"],dead=1,rebuildValid=1,rebuildMenu=1,
                  rebuildSelect=1,rebuildOrdered=1,rebuildQueued=1,newHull=1,
                  rebuildRegistered=1,rebuildDuplicate=0,done=1)
    if i in (1,8):required['cocoon']=1
    failures=[f'{k}={proof.get(k)}，预期 {v}' for k,v in required.items() if proof.get(k)!=v]
    if proof.get('lives',0)-proof.get('after',0)!=1 or proof.get('after')!=proof.get('finalLives'):
        failures.append('开工和重复下单后的命数不符合只扣 1 命')
    if proof.get('beforeRebuildLives',0)-proof.get('rebuildLives',0)!=1 or proof.get('rebuildLives')!=proof.get('endLives'):
        failures.append('重建时未准确扣除 1 命')
    for phase,label in [('build','初建'),('rebuild','重建')]:
        elapsed=proof.get(phase+'Ticks',-1)
        if elapsed<0 or abs(elapsed-case['expectedTicks'])>TIMING_TOLERANCE:
            actual='超时或未完成' if elapsed<0 else f'{elapsed/GAME_HZ:g} 秒'
            failures.append(f"{label}耗时 {actual}，预期 {case['trainSeconds']:g} 秒")
    if proof.get('afterHP',0)-proof.get('beforeHP',0)!=case['expectedDelta']:
        failures.append(f"升级生命上限增量不符，预期 +{case['expectedDelta']}")
    if not (490<=proof.get("mineralCost",0)<=500 and 375<=proof.get("gasGain",0)<=397):
        failures.append("实际矿物扣费或瓦斯到账异常")
    from fleet.stores_probe import errors
    failures.extend(errors(case['stores'],proof))
    if not frames or frames[-1]['loop']<proof.get('doneLoop',0) or len(frames[-1]['ships'])!=1:
        failures.append('末帧未发现唯一存活的目标舰')
    elif frames[-1]['ships'][0]['health']<=0:
        failures.append('目标舰生命值为零')
    else:
        first={s['tag'] for f in frames if f['loop']<proof.get('killLoop',0)
               for s in f['ships'] if s['health']>0}
        if len(first)!=1 or frames[-1]['ships'][0]['tag'] in first:
            failures.append('观测记录未确认原舰死亡后出现唯一的新舰')
    return failures


def match(sess,sc,co,talk,mp,bank,dest,i,case):
    dest.mkdir()
    row={**case,'frames':[],'errors':[]}
    created=False
    try:
        g=sc.RequestCreateGame(local_map=sc.LocalMap(map_path=str(mp.resolve())),realtime=False,random_seed=2701)
        g.player_setup.add(type=sc.Participant)
        r=sess.request(create_game=g)
        if r.create_game.HasField('error') or r.error:raise RuntimeError(str(r))
        created=True
        r=sess.request(join_game=sc.RequestJoinGame(race=co.Terran,options=sc.InterfaceOptions(raw=True,score=True),player_name='LocalTest'))
        if r.join_game.HasField('error') or r.error or r.join_game.player_id!=1:raise RuntimeError(str(r))
        data=sess.request(data=sc.RequestData(unit_type_id=True,ability_id=True,upgrade_id=True)).data
        (dest/'data.pb').write_bytes(data.SerializeToString())
        ids={u.unit_id:u.name for u in data.units}
        upgrades={u.upgrade_id:u.name for u in data.upgrades}
        last=0
        actions={64:'-vote Terran',95:'-tf yes',320:f'-probe {i}'}
        capture_at={ORDER_AT*GAME_HZ+case['expectedTicks']+offset for offset in (76,576)}
        for n in sample_loops(case,bank,i):
            if n>last:
                r=sess.request(step=sc.RequestStep(count=n-last))
                if r.error:raise RuntimeError(str(r))
            last=n
            r=sess.request(observation=sc.RequestObservation())
            (dest/f'loop{n:05d}.pb').write_bytes(r.SerializeToString())
            obs=r.observation.observation
            own=[u for u in obs.raw_data.units if u.owner==1]
            ships=[dict(tag=str(u.tag),health=u.health,maxHP=u.health_max)
                   for u in own if ids.get(u.unit_type)==case['unit']]
            row['frames'].append(dict(loop=obs.game_loop,ships=ships,
                units=[ids.get(u.unit_type,str(u.unit_type)) for u in own],
                upgrades=[upgrades.get(k,str(k)) for k in obs.raw_data.player.upgrade_ids],
                minerals=obs.player_common.minerals,vespene=obs.player_common.vespene))
            if obs.game_loop!=n or r.status!=sc.in_game or r.error or r.observation.action_errors or r.observation.player_result:
                raise RuntimeError(f'frame {n}, actual {obs.game_loop}, status {r.status}, errors {list(r.error)} '
                                   f'{list(r.observation.action_errors)}, end {list(r.observation.player_result)}')
            if n in actions:talk(sess,actions[n])
            if n in capture_at and str(i) in os.getenv('CARD_CAPTURE','').split():
                time.sleep(.65)
                capture=ROOT/'work'/'visual'/mp.parent.name/f'screen-{i}-{n}'
                sess.capture_window(capture)
                if json.loads((capture/'capture.json').read_text('utf8'))['status']!='captured':
                    time.sleep(.75)
                    sess.capture_window(capture.with_name(capture.name+'b'))
    except Exception as e:
        row['errors'].append(f'{type(e).__name__}: {e}')
    finally:
        if created:
            try:
                r=sess.request(leave_game=sc.RequestLeaveGame())
                if r.error:row['errors'].append('leave_game '+str(r.error))
            except Exception as e:
                row['errors'].append('leave_game '+str(e))
    row['proof']=bank_result(bank,i,dest)
    for phase in ('build','rebuild'):
        elapsed=row['proof'].get(phase+'Ticks',-1)
        row[phase+'Seconds']=elapsed/GAME_HZ if elapsed>=0 else None
    row['errors']+=diagnose(i,case,row['proof'],row['frames'])
    row['ok']=not row['errors']
    return row


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('label')
    cli.add_argument('start',nargs='?',type=int,default=1)
    cli.add_argument('end',nargs='?',type=int,default=15)
    args=cli.parse_args()
    if not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,23}',args.label) or not 1<=args.start<=args.end<=15:
        cli.error('使用新标签和 1 到 15 的起止编号')
    os.chdir(ROOT)
    from fleet import base,integrate,outfit_probe
    from modes.test_game import Session,sc,co,talk
    target=base.folder/args.label
    bank=Path.home()/'Documents/StarCraft II/Banks'/f'SA3Fleet{args.label}.SC2Bank'
    if target.exists() or bank.exists():cli.error('测试目录或专用存档已存在，请换用新标签')
    ar=base.src()
    try:
        changes=integrate.build(ar)
        cases=outfit_probe.audit(ar,changes)
        from fleet import hulls
        units=ET.fromstring(changes[hulls.path("Unit")])
        pages=[units.find(f"*[@id='{c['unit']}']/CardLayouts[@CardId='0002']/LayoutButtons[@Face='NeutralSubMenuResourceManagement']").get("SubmenuCardId") for c in cases]
        research=integrate.lookup("ResourcePage",pages).encode()+outfit_probe.probe(ar,changes)
        research+=add_training_times(cases,changes[hulls.path('Abil')])
        from fleet.stores_probe import probe
        rows,extra=probe(changes)
        for i,case in enumerate(cases,1):case['stores']=rows[i]
        source=instrument(base,changes.pop(base.code),research,extra)
        base.laboratory(args.label,source,ar,changes)
    finally:
        ar.file.close()
    client=(target/'runtime').resolve()
    client.mkdir()
    session=Session(client)
    rows=[]
    try:
        session.connect()
        for i in range(args.start,args.end+1):
            case=cases[i-1]
            print('START',case['id'],case['unit'],flush=True)
            row=match(session,sc,co,talk,target/base.dst,bank,target/case['id'],i,case)
            rows.append(row)
            temp=target/'roster.tmp'
            temp.write_text(json.dumps(rows,ensure_ascii=False,indent=2),'utf8')
            temp.replace(target/'roster.json')
            print(case['id'],'PASS' if row['ok'] else 'FAIL',row['proof'],row['errors'],flush=True)
            if session.proc.poll() is not None:break
    finally:
        session.close()
    print('PASS',sum(r['ok'] for r in rows),'/',args.end-args.start+1,target/'roster.json')
    return int(len(rows)!=args.end-args.start+1 or any(not r['ok'] for r in rows))


if __name__=='__main__':
    raise SystemExit(main())
