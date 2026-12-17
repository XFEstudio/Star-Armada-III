from engine import *
from mode_pack import dst,work
def talk(sess,cmd):
    req=sc.RequestAction()
    chat=req.actions.add().action_chat
    chat.channel=sc.ActionChat.Broadcast
    chat.message=cmd
    ans=sess.request(action=req).action.result
    print('chat',cmd,list(ans))
    assert list(ans)==[1]
def play(sess,folder,mp,code):
    print(mp,'SHA',hashlib.sha256(mp.read_bytes()).hexdigest())
    g=sc.RequestCreateGame(local_map=sc.LocalMap(map_path=str(mp.resolve())),realtime=False,random_seed=2701)
    g.player_setup.add(type=sc.Participant)
    r=sess.request(create_game=g)
    assert not r.create_game.HasField('error') and not r.error,r
    r=sess.request(join_game=sc.RequestJoinGame(race=co.Terran,options=sc.InterfaceOptions(raw=True,score=True),player_name='LocalTest'))
    assert not r.join_game.HasField('error') and not r.error,r
    info=sess.request(game_info=sc.RequestGameInfo()).game_info
    assert len(info.player_info)==1 and info.map_name==dst.stem
    data=sess.request(data=sc.RequestData(unit_type_id=True,ability_id=True,upgrade_id=True)).data
    (folder/'data.pb').write_bytes(data.SerializeToString())
    up={x.upgrade_id:x.name for x in data.upgrades}
    print('upgrade ids',[(i,k) for i,k in up.items() if k.lower() in ['activeplayer','testcodeenabletimewarp','lockdisabletestcodeenable','activetestplayer']])
    unit={x.unit_id:x.name for x in data.units}
    steps=[0,64,160,320,448,544,640,800,1120]
    if code.startswith('3') and not code.endswith('cd'):steps+=[1600,2240,3200,4640,5120]
    if code.endswith('cd'):steps.insert(-1,976)
    last=0
    for n in steps:
        if n>last:sess.request(step=sc.RequestStep(count=n-last))
        last=n
        r=sess.request(observation=sc.RequestObservation())
        obs=r.observation.observation
        (folder/('loop%05d.pb'%n)).write_bytes(r.SerializeToString())
        assert obs.game_loop==n and not r.error and not r.observation.action_errors
        now=obs.player_common
        own=[unit[u.unit_type] for u in obs.raw_data.units if u.owner==1]
        print(code,n,sc.Status.Name(r.status),now.minerals,now.vespene,'supply',now.food_cap,'units',len(obs.raw_data.units),own[:4],'upgrades',[up[k] for k in obs.raw_data.player.upgrade_ids if 'timewarp' in up[k].lower() or 'testcode' in up[k].lower()])
        if r.status!=sc.in_game or r.observation.player_result:print('early end',r.observation.player_result);break
        if n==64:talk(sess,'-vote Terran')
        if code[0] in '13':
            cmd={320:'sandbox',544:'coolup',640:'cool',800:'cd'}.get(n)
            if cmd:talk(sess,cmd)
        if (code.endswith('cd') and n in [976,1120]) or (not code.endswith('cd') and ((code.startswith('3') and n in [160,544,800,1120,5120]) or (code[0]!='3' and n in [320,640,1120]))):
            time.sleep(.35);sess.capture_window(folder/('screen-%d'%n))
    if r.status==sc.in_game:
        rep=sess.request(save_replay=sc.RequestSaveReplay()).save_replay.data
        if rep:(folder/'LocalTest.SC2Replay').write_bytes(rep)
    print(code,'done',n)
    print(sess.request(leave_game=sc.RequestLeaveGame()).status)
if __name__=='__main__':
    build=work/sys.argv[1]
    prefix=sys.argv[2]
    sess=Session(entry(prefix))
    try:
        sess.connect()
        for code in sys.argv[3:]:
            play(sess,entry(prefix+'-'+code), (build if code=='main' else build/'fixtures'/code)/dst.name,code)
    finally:sess.close()
