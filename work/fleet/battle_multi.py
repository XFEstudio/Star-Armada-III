"""Loopback only. Independently started SC2 clients join the same non-solo game.

No original administrative code or personal banks. The optional clock test
isolates the two clock natives and the pause of newly spawned test ships.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter,sleep
import hashlib
import json
import socket
import sys
from fleet.base import code, folder, laboratory, mpyq, probe, dst
from fleet.battle_lab import SCENARIO, BURSTS
from engine import Session, entry, sc, co
from modes.test_game import talk


def build(label, source):
    ar=mpyq.MPQArchive(str(source/dst))
    script=ar.read_file(code)
    # This fixture has no counters, banks, admin or trigger dispatcher.
    wave=SCENARIO[SCENARIO.index(b'void SA3_Wave'):SCENARIO.index(b'bool SA3_LoadTest')]
    body=wave+br'''
bool SA3_OfflinePair(bool tc,bool run){
    int index;
    if(!run || GameIsOnline() || sa3SoloStart){return true;}
    VisRevealArea(1,RegionCircle(Point(126,122),45),0,false);
    VisRevealArea(2,RegionCircle(Point(126,122),45),0,false);
    CameraPan(1,Point(126,122),0,0,0,false);
    CameraPan(2,Point(126,122),0,0,0,false);
    Wait(16.0,c_timeGame);
    SA3_Wave(13,120);
    SA3_Wave(14,132);
    Wait(16.0,c_timeGame);
    for(index=0;index<128;index+=1){
''' + BURSTS + SCENARIO[SCENARIO.index(b'        UnitCreate(8,"Detonation'):SCENARIO.index(b'    SA3_Report("Peak");')] + br'''
    return true;
}
'''
    laboratory(label,probe(script,body,36,'SA3_OfflinePair'),ar)


def free_ports(n):
    # Reserve distinct loopback UDP ports for the session, then hand them off.
    held=[]
    try:
        for _ in range(n):
            s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
            held.append(s)
            s.bind(("127.0.0.1",0))
        return [s.getsockname()[1] for s in held]
    finally:
        for s in held:
            s.close()


def play(pool, sessions, label, step=4):
    def both(fn):
        work=[pool.submit(fn,s,i) for i,s in enumerate(sessions)]
        return [f.result() for f in work]
    game=sc.RequestCreateGame(local_map=sc.LocalMap(map_path=str((folder/label/dst).resolve())),
                             realtime=False,random_seed=2701,disable_fog=True)
    for _ in sessions:
        game.player_setup.add(type=sc.Participant)
    r=sessions[0].request(create_game=game)
    assert not r.create_game.HasField("error") and not r.error,r
    ports=free_ports(1+2*len(sessions))
    def join(s,i):
        req=sc.RequestJoinGame(race=co.Terran,options=sc.InterfaceOptions(raw=True,score=True),
                               player_name="LocalPilot"+str(i+1),host_ip="127.0.0.1",shared_port=ports[0])
        req.server_ports.game_port=ports[1]
        req.server_ports.base_port=ports[2]
        for j in range(3,len(ports),2):
            req.client_ports.add(game_port=ports[j],base_port=ports[j+1])
        r=s.request(join_game=req)
        assert not r.join_game.HasField("error") and not r.error,r
        return r.join_game.player_id
    players=both(join)
    print(label,"joined",players,flush=True)
    assert len(set(players))==len(sessions)
    info=both(lambda s,i:s.request(game_info=sc.RequestGameInfo()).game_info)
    assert all(len(g.player_info)==len(sessions) for g in info)
    def advance(s,i):
        t=perf_counter()
        r=s.request(step=sc.RequestStep(count=count))
        assert r.status==sc.in_game and not r.error,r
        obs=s.request(observation=sc.RequestObservation())
        dt=1000*(perf_counter()-t)
        assert not obs.error and not obs.observation.player_result and not obs.observation.action_errors
        o=obs.observation.observation
        assert o.game_loop==end and o.player_common.player_id==players[i],(end,o.game_loop)
        units=o.raw_data.units
        state=sorted((u.owner,u.unit_type,u.pos.x,u.pos.y,u.health,u.shield,u.energy,u.weapon_cooldown)
                     for u in units if 1<=u.owner<=14)
        return round(dt,4),len(state),hashlib.sha256(repr(state).encode()).hexdigest(),o.player_common.minerals,o.player_common.vespene
    data=[]
    last=0
    monitor=label.startswith(("PairEcho","Signal","Battle"))
    for end in [64,320,576]+list(range(576+step,913 if monitor else 1457,step)):
        count=end-last
        start=perf_counter()
        readings=both(advance)
        elapsed=round((perf_counter()-start)*1000,4)
        if label.startswith("Signal") and end in (584,600,656,668,672,704,764,780,828):
            sleep(.6)
            sessions[0].capture_window(sessions[0].folder/(label+"-"+str(end)))
            if end in (600,656,668,672,704,780):
                sessions[1].capture_window(sessions[1].folder/(label+"-"+str(end)))
        if end==64:
            for cmd in ("-vote Terran","-tf yes"):
                both(lambda s,i:talk(s,cmd))
        if end in (320,576,832,960,1088,1220,1344,1456):
            print(label,end,[(x[1],x[2][:7],x[3]) for x in readings],flush=True)
        data.append(dict(loop=end,wall_ms=elapsed,clients=readings))
        last=end
    assert monitor or max(r['clients'][0][1] for r in data)>250, "No battle wave"
    both(lambda s,i:s.request(leave_game=sc.RequestLeaveGame()))
    return dict(label=label,players=players,rows=data)


def run(name, labels, count=2):
    sessions=[]
    dest=entry("fleet-"+name)
    history=[]
    with ThreadPoolExecutor(count) as pool:
        try:
            for i in range(count):
                path=dest/str(i)
                path.mkdir(parents=True,exist_ok=True)
                session=Session(path)
                sessions.append(session)
                session.connect()
                session.ws.settimeout(45)
            for label in labels:
                history.append(play(pool,sessions,label))
                (dest/"results.json").write_text(json.dumps(history,indent=1),"utf8")
        finally:
            list(pool.map(lambda s:s.close(),sessions))


if __name__ == "__main__":
    if sys.argv[1]=="build":
        build(sys.argv[2],Path(sys.argv[3]))
    else:
        run(sys.argv[1],sys.argv[2:])
