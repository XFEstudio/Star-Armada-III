"""Offline A/B load test. No test entry points or profiler shipped with the map."""
from pathlib import Path
import hashlib
import json
import os
import statistics
import sys
import time
from xml.etree import ElementTree as ET

from fleet.base import code, dst, folder, laboratory, mpyq, probe

SCENARIO = br'''
bank SA3_BattleBank;
int SA3_SpawnCount;
int SA3_DeadCount;
int SA3_DamageCount;
bool SA3_CountBorn(bool tc,bool run){
    if(run){ SA3_SpawnCount+=1; }
    return true;
}
bool SA3_CountDead(bool tc,bool run){
    if(run){ SA3_DeadCount+=1; }
    return true;
}
bool SA3_CountDamage(bool tc,bool run){
    if(run){ SA3_DamageCount+=1; }
    return true;
}
void SA3_BenchLog(string name, int v){
    BankValueSetFromInt(SA3_BattleBank,"Bench",name,v);
}
void SA3_Report(string s){
    SA3_BenchLog(s+"Born",SA3_SpawnCount);
    SA3_BenchLog(s+"Dead",SA3_DeadCount);
    SA3_BenchLog(s+"Damage",SA3_DamageCount);
    SA3_BenchLog(s+"TowerCallbacks",SA3_TowerCalls);
    SA3_BenchLog(s+"Minerals",PlayerGetPropertyInt(1,c_playerPropMinerals));
    SA3_BenchLog(s+"Gas",PlayerGetPropertyInt(1,c_playerPropVespene));
    SA3_BenchLog(s+"Kills",DefaultParticleGravity[1].musicLoop);
    SA3_BenchLog(s+"Deaths",DefaultParticleGravity[1].powerState);
    //@HUD
}
void SA3_Wave(int p, fixed x){
    unit u;
    int i;
    string id;
    for(i=0;i<6;i+=1){
        if(i<2){id="HeavyBattlecruiserCreep";}
        else if(i<4){id="CreepCruiser";}
        else{id="KhalaiCarrier";}
        u=UnitGroupUnit(UnitCreate(1,id,c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,
            p,Point(x,115.0+IntToFixed(i)*3.0),0),1);
        UnitSetState(u,c_unitStateMoveSuppressed,true);
    }
    UnitCreate(12,"PhoenixFighterStarArmada",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,p,Point(x,118),0);
    UnitCreate(12,"VikingFighterStarArmada",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,p,Point(x,124),0);
}
bool SA3_LoadTest(bool tc,bool run){
    int index;
    int age;
    int sum;
    int errors;
    int actual;
    int expected;
    if(!run || GameIsOnline() || !sa3SoloStart){return true;}
    SA3_BattleBank=InputManager[1].l1lIlIlI;
    TriggerAddEventUnitCreated(TriggerCreate("SA3_CountBorn"),null,null,null);
    TriggerAddEventUnitDied(TriggerCreate("SA3_CountDead"),null);
    TriggerAddEventUnitDamaged(TriggerCreate("SA3_CountDamage"),null,c_unitDamageTypeAny,c_unitDamageEither,null);
    VisRevealArea(1,RegionCircle(Point(126,122),40),0,false);
    CameraPan(1,Point(126,122),0,0,0,false);
    // Game time 36-52: normal play with no extra ships.
    Wait(16.0,c_timeGame);
    SA3_Report("Base");
    SA3_Wave(13,120);
    SA3_Wave(14,132);
    Wait(16.0,c_timeGame);
    SA3_Report("Fight");
    // Game time 68-84: extra impact events on alternating teams.
    // 16 impacts every 0.125 s is deliberately above the replay peak.
    for(index=0;index<128;index+=1){
        //@BURSTS
        UnitCreate(8,"DetonationANYPROJECTILETEMPDummySpecial",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,13,Point(126,121),0);
        UnitCreate(4,"DetonationLancerMissileDummy",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,14,Point(127,122),0);
        UnitCreate(4,"DetonationAntiMatterMissileDummy",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,14,Point(128,123),0);
        Wait(0.125,c_timeGame);
    }
    SA3_Report("Peak");
    Wait(8.0,c_timeGame);
    SA3_Report("After");
    // Stop the normal clock only after sampling. One manual rotation per loop.
    BankSave(SA3_BattleBank);
    TriggerEnable(l1l111111,false);
    SA3_ClearHits(8);
    SA3_ClearHits(9);
    for(index=1;index<=67;index+=1){
        SA3_RecordHit(8,1,IntToFixed(index));
        SA3_RecordHit(9,2,IntToFixed(index));
        for(age=0;age<=30;age+=1){
            actual=FixedToInt(KeSystemTime.IlII1lI[@AGE@][8][1]);
            expected=index-age;
            if(expected<0){expected=0;}
            if(actual!=expected){errors+=1;}
            sum+=actual;
        }
        SA3_ClearHits(9);
        for(age=0;age<=30;age+=1){
            if(KeSystemTime.IlII1lI[@AGE@][9][2]!=0.0){errors+=1;}
        }
        I11ll1I(false,true);
        Wait(0.0625,c_timeGame);
    }
    SA3_BenchLog("Sum",sum);
    SA3_BenchLog("Errors",errors);
    BankSave(SA3_BattleBank);
    return true;
}
'''


BURSTS=br'''
        if(index%8==0){
            UnitCreate(1,"DetonationDarkMaterBlastDummy",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,13,Point(121,122),0);
            UnitCreate(1,"DetonationDarkMaterBlastDummy",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,14,Point(131,124),0);
        }
        if(index%32==0){
            UnitCreate(1,"DetonationPsionicDevastationDummy",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,13,Point(127,124),0);
            UnitCreate(1,"DetonationNuclearMissileSmall",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,14,Point(122,120),0);
        }
        if(index==64){
            UnitCreate(1,"DetonationTerranBaseCore",c_unitCreateIgnorePlacement|c_unitCreateIgnoreBirth,13,Point(125,123),0);
        }
'''


def build(label, source, hud=False, bursts=False):
    ar=mpyq.MPQArchive(str(source))
    sc=ar.read_file(code)
    marker=b'bool SA3_TowerDamage(bool check,bool run){'
    assert sc.count(marker)==1
    sc=sc.replace(marker,b'int SA3_TowerCalls=0;\n'+marker)
    tower=sc.index(marker)
    call=b'if(!run)' if b'SA3_TowerSlots' in sc else b'if(run)'
    insert=sc.index(call,tower)
    assert insert-tower<128
    sc=sc[:insert]+b'if(run){SA3_TowerCalls+=1;}'+sc[insert:]
    body=SCENARIO.replace(b'@AGE@',b'SA3_HitSlot(age)' if b'SA3_HitSlot' in sc else b'age')
    body=body.replace(b'        //@BURSTS\n',BURSTS if bursts else b'')
    if hud:
        from fleet import fleet_hud
        sc=fleet_hud.instrument(sc)
        fields=['Ticks','MaxWrites','ValueWrites','LayerWrites']
        body=body.replace(b'//@HUD',''.join(
            f'SA3_BenchLog(s+"Hud{k}",SA3_Hud{k});' for k in fields).encode())
    laboratory(label,probe(sc,body,36,'SA3_LoadTest'),ar)


def process_ms(session):
    """Read CPU time for this offline test child only, outside timed batches."""
    import ctypes as c
    start,stop,kernel,user=(c.c_uint64() for _ in range(4))
    handle=c.c_void_p(int(session.proc._handle))
    if not c.windll.kernel32.GetProcessTimes(handle,c.byref(start),c.byref(stop),c.byref(kernel),c.byref(user)):
        raise c.WinError()
    return (kernel.value+user.value)/10000


def measure(session, label, step=4):
    from modes.test_game import sc, co, talk
    game=sc.RequestCreateGame(local_map=sc.LocalMap(map_path=str((folder/label/dst).resolve())),
                             realtime=False,random_seed=2701)
    game.player_setup.add(type=sc.Participant)
    loading=time.perf_counter_ns()
    r=session.request(create_game=game)
    assert not r.create_game.HasField('error') and not r.error,r
    opts=sc.InterfaceOptions(raw=True,score=True)
    render=os.environ.get("BATTLE_RENDER")=="1"
    if render:
        opts.render.resolution.x=960
        opts.render.resolution.y=540
        opts.render.minimap_resolution.x=128
        opts.render.minimap_resolution.y=128
        opts.render.width=40.0
    r=session.request(join_game=sc.RequestJoinGame(race=co.Terran,options=opts,player_name='LocalTest'))
    assert not r.join_game.HasField('error') and not r.error,r
    join_ms=(time.perf_counter_ns()-loading)/1e6
    def advance(count):
        r=session.request(step=sc.RequestStep(count=count))
        assert r.status==sc.in_game and not r.error,r
    advance(64)
    talk(session,'-vote Terran')
    talk(session,'-tf yes')
    advance(576-64)
    assert session.request(observation=sc.RequestObservation()).observation.observation.game_loop==576
    barrier=sc.Request(observation=sc.RequestObservation()).SerializeToString()
    states={}
    timings={}
    cpu={}
    record_cpu=os.environ.get("BATTLE_CPU")=="1"
    shots=[]
    for name,end in [('Base',832),('Fight',1088),('Peak',1344),('After',1456)]:
        times=[]
        if record_cpu:
            cpu_start=process_ms(session)
        for loop in range({'Base':576,'Fight':832,'Peak':1088,'After':1344}[name],end,step):
            t=time.perf_counter_ns()
            advance(step)
            # RequestStep only acknowledges enqueueing. The next observation
            # blocks until all requested simulation loops have finished.
            session.ws.send_binary(barrier)
            reply=session.ws.recv()
            times.append((time.perf_counter_ns()-t)/1e6)
            r=sc.Response.FromString(reply)
            o=r.observation.observation
            assert o.game_loop==loop+step and not r.error and not r.observation.action_errors
            if render:
                assert o.render_data.map.bits_per_pixel==24
                if o.game_loop in (800,864,960,1092,1104,1220,1248,1312,1440):
                    shots.append((o.game_loop,o.render_data.map))
            if (loop+step)%32==0 or loop+step==end:
                units=sorted((u.owner,u.unit_type,u.pos.x,u.pos.y,u.health,u.shield,u.energy,u.weapon_cooldown,u.attack_upgrade_level,u.display_type) for u in o.raw_data.units)
                states[str(o.game_loop)]=dict(n=len(units),hp=sum(x[4] for x in units),
                   digest=hashlib.sha256(repr(units).encode()).hexdigest(),minerals=o.player_common.minerals,gas=o.player_common.vespene)
        if record_cpu:
            cpu[name]=round(process_ms(session)-cpu_start,4)
        timings[name]=times
        print(label,name,'count',len(times),'ms',round(sum(times),2),'median',round(statistics.median(times),3),
              'p95',round(sorted(times)[int(.95*len(times))],3),states[str(end)]['n'],flush=True)
    advance(128)
    assert session.request(observation=sc.RequestObservation()).observation.observation.game_loop==1584
    session.request(leave_game=sc.RequestLeaveGame())
    b=Path.home()/'Documents/StarCraft II/Banks'/('SA3Fleet'+label+'.SC2Bank')
    bank={k.get('name'):int(k.find('Value').get('int')) for k in ET.parse(b).findall('.//Section[@name="Bench"]/Key')}
    print("Hits",bank['Sum'],"damage events",bank['AfterDamage'],"bar writes",
          bank.get('AfterHudValueWrites'),flush=True)
    assert bank['Errors']==0 and bank['Sum']==sum(max(0,i-j) for i in range(1,68) for j in range(31))
    assert bank['PeakBorn']>=bank['FightBorn']+2048 and bank['FightDamage']>bank['BaseDamage']
    if shots:
        from PIL import Image
        for frame,snap in shots:
            path=session.folder/(label+'-'+str(frame)+'.png')
            if not path.exists():
                Image.frombytes('RGB',(snap.size.x,snap.size.y),snap.data).save(path)
    return dict(map=label,step=step,render=render,join_ms=join_ms,times=timings,states=states,bank=bank,phase_cpu_ms=cpu)


def run(name, labels):
    from engine import Session,entry
    dest=entry('fleet-'+name)
    session=Session(dest)
    results=[]
    try:
        session.connect()
        for label in labels:
            results.append(measure(session,label))
            (dest/'results.json').write_text(json.dumps(results,indent=2),'utf8')
    finally:
        session.close()


if __name__=='__main__':
    if sys.argv[1]=='build':
        build(sys.argv[2],Path(sys.argv[3])/dst,'--hud' in sys.argv,'--bursts' in sys.argv)
    else:
        run(sys.argv[1],sys.argv[2:])
