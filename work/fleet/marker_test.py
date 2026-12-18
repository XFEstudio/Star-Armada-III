"""Train and cancel on an unmodified local map. Never attach to an existing client."""
import os
import sys
import time
import json
import hashlib
from pathlib import Path

os.environ.setdefault("PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION", "python")
from modes.test_game import Session, entry, dst, sc, co, talk

ORDERS = {
    'BC': ('TrainFlagshipDockTerranDominion', 1),
    **{f'F{i+1:02}': ('SA3TestYard',i) for i in range(15)},
    'AAD': ('TrainFlagshipDockTerranUmojan', 2),
    'PEP': ('TrainQuantumGateSec', 13),
    'MOD': ('TrainCommanderStructures', 1),
    'HSOA': ('TrainQuantumGateProtossKhalai', 6),
    'QN': ('TrainHiveNestZergSwarm', 10),
}


def main(build, label, *sequence):
    path = Path('work/fleet')/build/dst
    assert path.is_file() and label.isalnum() and sequence
    folder = entry('markers-'+label)
    assert not (folder/'orders.json').exists()
    race = os.getenv('FLEET_RACE', 'Terran')
    home_type = {'Terran':'FlagshipDock','Zerg':'HiveNest','Protoss':'QuantumGate'}[race]
    report = {'map': hashlib.sha256(path.read_bytes()).hexdigest(), 'base':home_type, 'orders': []}
    sess=Session(folder)

    def observe(count):
        sess.request(step=sc.RequestStep(count=count))
        result = sess.request(observation=sc.RequestObservation())
        assert result.status==sc.in_game and not result.error and not result.observation.action_errors, result.observation.action_errors
        return result.observation.observation

    def issue(key):
        req = sc.RequestAction()
        if key=='cancel':
            req.actions.add().action_ui.production_panel.unit_index=0
        else:
            cmd = req.actions.add().action_raw.unit_command
            cmd.unit_tags.append(dock)
            cmd.ability_id = commands[ORDERS[key]]
        ans = list(sess.request(action=req).action.result)
        assert ans==[1],(key,ans)

    def capture(key):
        wanted = os.getenv('MARKERS','').split()
        if ('all' in wanted or key in wanted or key.split('-')[0] in wanted
                or ('starts' in wanted and key.endswith('-start'))):
            time.sleep(.45)
            sess.capture_window(folder/key)

    def queue(obs):
        home=next(u for u in obs.raw_data.units if u.tag==dock)
        return [o.ability_id for o in home.orders]

    try:
        sess.connect()
        g=sc.RequestCreateGame(local_map=sc.LocalMap(map_path=str(path.resolve())),realtime=False,random_seed=2701)
        g.player_setup.add(type=sc.Participant)
        r=sess.request(create_game=g)
        assert not r.create_game.HasField('error') and not r.error,r
        options=sc.InterfaceOptions(raw=True,score=True)
        options.feature_layer.resolution.x=128
        options.feature_layer.resolution.y=96
        options.feature_layer.minimap_resolution.x=64
        options.feature_layer.minimap_resolution.y=64
        options.feature_layer.width=36
        r=sess.request(join_game=sc.RequestJoinGame(race=co.Terran,options=options,player_name='LocalTest'))
        assert not r.join_game.HasField('error') and not r.error,r
        data=sess.request(data=sc.RequestData(unit_type_id=True,ability_id=True,upgrade_id=True)).data
        commands={(x.link_name,x.link_index):x.ability_id for x in data.abilities}
        ids={x.unit_id:x.name for x in data.units}
        observe(64)
        talk(sess,'-vote '+race)
        talk(sess,'-tf yes')
        obs=observe(544)
        [dock]=[u.tag for u in obs.raw_data.units if u.owner==1 and ids[u.unit_type]==home_type]
        req=sc.RequestAction()
        aim=req.actions.add().action_raw.camera_move.center_world_space
        aim.x=obs.raw_data.player.camera.x
        aim.y=obs.raw_data.player.camera.y+6
        sess.request(action=req)
        obs=observe(12)
        capture('idle')
        for number,key in enumerate(sequence):
            name = key if key not in sequence[:number] else f'{key}-{number+1}'
            assert not queue(obs),(key,queue(obs))
            # Training the command module can recenter the native camera.
            sess.request(action=req)
            issue(key)
            obs=observe(24)
            state={'key':key,'loop':obs.game_loop,'queue':queue(obs),
                   'expected':commands[ORDERS[key]]}
            state['camera']=[obs.raw_data.player.camera.x,obs.raw_data.player.camera.y]
            print('order',state,flush=True)
            report['orders'].append(state)
            if key=='MOD':
                assert any(u.owner==1 and ids[u.unit_type]=='FleetCommandModule' for u in obs.raw_data.units)
                obs=observe(48)
                continue
            capture(name+'-start')
            assert state['expected'] in state['queue'],state
            if number+1<len(sequence):
                issue('cancel')
                obs=observe(16)
                assert not queue(obs),queue(obs)
                state['cancelled']=obs.game_loop
                capture(name+'-cancel')
                obs=observe(28)
            else:
                for _ in range(40):
                    obs=observe(32)
                    if not queue(obs):break
                assert not queue(obs)
                state['built']=[ids[u.unit_type] for u in obs.raw_data.units if u.owner==1]
                state['finished']=obs.game_loop
                sess.request(action=req)
                obs=observe(24)
                assert not queue(obs)
                capture(name+'-finish')
            (folder/'orders.json').write_text(json.dumps(report,indent=2),'utf8')
        print('done',report['orders'][-1])
        sess.request(leave_game=sc.RequestLeaveGame())
    finally:
        sess.close()


if __name__=='__main__':
    main(*sys.argv[1:])
