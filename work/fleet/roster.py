"""Offline roster matrix. From the workspace root run roster.py Matrix1 [start] [end].

One isolated lab copy and bank per label, one fresh match per ship, one client.
No screenshot or foreground input. The lab trigger is never part of build().
"""
from pathlib import Path
import argparse
import json
import os
import re
import sys
import time
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'work'), str(ROOT / '.deps')]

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
    int team;
    int slot;
    int alternatives=0;
    bool registered=false;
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
    SA3_MatrixFlag("menu",sa3FleetShown[1]);
    SA3_MatrixInt("unlock",TechTreeUpgradeCount(1,"SA3TrialAccess",c_techCountCompleteOnly));
    dock=SA3_TrialBase(1);
    SA3_MatrixFlag("base",dock!=null);
    BankSave(sa3MatrixBank);
    if(i<1 || i>15 || dock==null || !sa3SoloStart){return true;}
    cmd=Order(AbilityCommand("SA3TestYard",i-1));
    SA3_MatrixFlag("has",UnitAbilityExists(dock,"SA3TestYard"));
    SA3_MatrixFlag("allowed",TechTreeAbilityIsAllowed(1,AbilityCommand("SA3TestYard",i-1)));
    SA3_MatrixInt("lives",PlayerGetPropertyInt(1,c_playerPropCustom));
    SA3_MatrixFlag("valid",UnitOrderIsValid(dock,cmd));
    SA3_MatrixFlag("select",SA3_TrialCanSelect(1,i));
    SA3_MatrixFlag("ordered",SA3_TrialOrder(1,i));
    Wait(0.5,c_timeGame);
    SA3_MatrixInt("after",PlayerGetPropertyInt(1,c_playerPropCustom));
    SA3_MatrixFlag("queued",UnitQueueItemGet(dock,1,1)!="");
    SA3_MatrixFlag("queueDuplicate",SA3_TrialCanSelect(1,i));
    BankSave(sa3MatrixBank);
    Wait(12.0,c_timeGame);
    ship=SA3_TrialHull[1];
    SA3_MatrixInt("choice",SA3_TrialChoice[1]);
    SA3_MatrixInt("selected",TechTreeUpgradeCount(1,"FlagshipSelected",c_techCountCompleteOnly));
    SA3_MatrixInt("lock",TechTreeUpgradeCount(1,"LOCKFLAGSHIPSA3Trial",c_techCountCompleteOnly));
    SA3_MatrixFlag("hashed",HashIterationCount[1]!="");
    SA3_MatrixFlag("alive",ship!=null && UnitIsAlive(ship));
    if(ship!=null){
        SA3_MatrixFlag("type",UnitGetType(ship)==SA3_TrialType(i));
        SA3_MatrixInt("owner",UnitGetOwner(ship));
        for(team=1;team<=2;team+=1){
            for(slot=1;slot<=6;slot+=1){
                if(AsymmetricKeyAlgorithm.Il1l111I[team][slot]==1 && DefaultResourceRegeneration.lII1l1lI[team][slot]==ship){registered=true;}
            }
        }
    }
    SA3_MatrixFlag("registered",registered);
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
    }
    SA3_MatrixInt("done",1);
    BankSave(sa3MatrixBank);
    return true;
}
'''


def instrument(base, raw, research):
    script=base.probe(raw,research+PROBE,38)
    anchor=b'll11l1III(); IllIlll1();'
    events=''.join(' TriggerAddEventChatMessage(TriggerCreate("SA3_ProbeChat"),1,"-probe %d",true);'%n
                   for n in range(1,16)).encode('ascii')
    return base.once(script,anchor,anchor+events)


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
                  valid=1,select=1,ordered=1,queued=1,queueDuplicate=0,choice=i,selected=1,
                  lock=1,hashed=1,alive=1,type=1,owner=1,registered=1,possibleDuplicate=0,
                  switch=0,duplicateOrder=0,switchOrder=0,upgrade=1,stillAlive=1,done=1)
    failures=[f'{k}={proof.get(k)}，预期 {v}' for k,v in required.items() if proof.get(k)!=v]
    if proof.get('lives',0)-proof.get('after',0)!=1 or proof.get('after')!=proof.get('finalLives'):
        failures.append('开工和重复下单后的命数不符合只扣 1 命')
    if proof.get('afterHP',0)-proof.get('beforeHP',0)!=case['expectedDelta']:
        failures.append(f"升级生命上限增量不符，预期 +{case['expectedDelta']}")
    if not frames or frames[-1]['loop']!=960 or len(frames[-1]['ships'])!=1:
        failures.append('末帧未发现唯一存活的目标舰')
    elif frames[-1]['ships'][0]['health']<=0:
        failures.append('目标舰生命值为零')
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
        actions={64:'-vote Terran',95:'-tf yes',320:f'-probe {i}',400:'-tf'}
        for n in (0,64,95,320,400,608,636,800,832,960):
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
        source=instrument(base,changes.pop(base.code),outfit_probe.probe(ar,changes))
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
