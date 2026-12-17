"""Check the exact editable source, the recorded local runs & team simulation."""
from mode_pack import *
from modes.check_lobby import verify
import collections, runpy
from s2clientprotocol import sc2api_pb2 as sc
v=runpy.run_path('.deps/s2protocol/versions/protocol98745.py')
build=work/'build01'
def load(p):return json.loads(p.read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inspect(tag,code):
    main=code=='main'
    folder=Path('work/api')/(tag if main else tag+'-'+code)
    mp=(build if main else build/'fixtures'/code)/dst.name
    m,t=(1,2) if main else (int(code[0]),int(code[1]))
    if not main and not mp.exists():
        from modes.test_copy import fixture
        fixture(build,code,m,t)
    digest=sha(mp)
    log=(Path('work')/(tag+'.log')).read_text('utf8')
    assert digest in log and 'API error' not in log
    path=folder/'LocalTest.SC2Replay'
    ar=mpyq.MPQArchive(str(path))
    hdr=v['decode_replay_header'](ar.header['user_data_header']['content'])
    det=v['decode_replay_details'](ar.read_file('replay.details'))
    ar.file.close()
    assert det['m_title'].decode()==dst.stem and len(det['m_playerList'])==1
    obs={}; chats=[]
    for p in sorted(folder.glob('loop*.pb')):
        r=sc.Response.FromString(p.read_bytes())
        assert r.status==sc.in_game and not r.observation.player_result and not r.observation.action_errors and not r.error
        o=r.observation.observation
        obs[o.game_loop]=o
        chats.extend([cmd.message for cmd in r.observation.chat])
    assert hdr['m_elapsedGameLoops']==max(obs)>=1120 and hdr['m_version']['m_baseBuild']==98370
    d=sc.ResponseData.FromString((folder/'data.pb').read_bytes())
    up={x.name:x.upgrade_id for x in d.upgrades}
    assert 'ACTIVETESTPLAYER' not in up
    dock=next(x.unit_id for x in d.units if x.name=='FlagshipDock')
    assert any(u.unit_type==dock and u.owner==1 for u in obs[160].raw_data.units)
    assert '-vote Terran' in chats
    res={n:[o.player_common.minerals,o.player_common.vespene] for n,o in obs.items() if n in [160,640,1120]}
    assert res[640] in {1:[[1290,666]],2:[[6290,3266]],3:[[999999,999999]],4:[[1290,566],[10290,9566]],5:[[1274,658]]}[m]
    if not main:
        arc=mpyq.MPQArchive(str(mp))
        assert arc.read_file('Attributes')==lobby.attributes()
        basefile=(build/'SA3Pure.galaxy').read_bytes()
        code_raw=arc.read_file('SA3Pure.galaxy')
        arc.file.close()
        expected=once(basefile,b'string value = GameAttributeGameValue(id);',(
            'string value = "000%d";\n    if (id == "2") { value = "000%d"; }'%(m,t)).encode())
        if not code.endswith('cd'):assert code_raw==expected
        else:assert b'TestCooldownProbe' in code_raw
    if not main and m in (1,3):
        assert all(s in chats for s in ['sandbox','coolup','cool','cd']),chats
        def warp(n):return up['TestCodeEnableTimeWarp'] in obs[n].raw_data.player.upgrade_ids
        assert [warp(i) for i in [320,448,640,800,1120]]==([False,True,False,True,True] if m==3 else [False]*5)
    if code.endswith('cd'):
        assert [obs[i].player_common.food_cap for i in [640,800,976,1120]]==([32,32,48,48] if m==3 else [32]*4)
    return dict(mode=lobby.MODE_LABELS[m-1],variant=lobby.VARIANT_LABELS[2-t],run=folder.name,map_sha256=digest,frames=len(obs),last_loop=max(obs),replay_sha256=sha(path),observed_minerals_vespene=res,chats=chats,action_errors=0)

def check():
    mp=build/dst.name
    assert sha(reference)==reference_hash and sha(mp)=='d63bf3b22e7ad325817d48e3c536a94a6c07a9f96e60dc49568081a7fe9d3703'
    base=load((Path('work/editor/cntext02')/dst).with_suffix('.contents.json'))
    entries=load(mp.with_suffix('.contents.json'))
    changes=[k for k in entries if base.get(k)!=entries[k]]
    assert set(changes)=={'Attributes','Attributes.version','ComponentList.SC2Components','SA3Pure.galaxy','(attributes)','(listfile)'} and not set(base)-set(entries)
    assert len(entries)==2479
    z=mpyq.MPQArchive(str(mp))
    raw=z.read_file('SA3Pure.galaxy')
    assert raw==once(apply_to_cleaned(Path('work/local.galaxy').read_bytes()),b'void InitMap()',b'void SA3_Initialize()')
    assert b'TestCooldownProbe' not in raw and b'GameAttributeGameValue(id)' in raw
    assert 'DocInfo/Name='+title in read(gs,z).splitlines()
    assert not [s for s in z.files if b'enUS.SC2Data' in s]
    assert b'SA3FairLocal' in z.read_file('BankList.xml') and b'SA3Imperial' not in raw
    z.file.close()
    team=load(build/'team.json')
    assert team['scriptSha256']==entries['SA3Pure.galaxy'] and team['variantRuns']==24832 and team['fallbackRuns']==24
    def messages(p):return collections.Counter(q for _,q in load(p))
    diag=messages(build/'modes.galaxy.checks.json')-messages(Path('work/local.galaxy.checks.json'))
    assert diag=={"Undeclared symbol: 'c_gameCatalogUpgrade'":1}
    real=inspect('md-normal-01','main')
    rows=[inspect('md-cases-'+n,c) for n,g in [('02',['11b','22b','31b','41b','52b']),('03',['12c','21c','32c','42c','51c'])] for c in g]
    assert len(set((r['variant'],r['mode']) for r in rows))==10
    probe=[inspect('md-cases-05',code) for code in ['32m-cd','12m-cd']]
    return dict(title=title,sha256=sha(mp),source_sha256=reference_hash,changed_entries=changes,
        original_replay_aggregate=load(build/'history.json'),lobby=verify(mp),team_simulation=team,
        static_check_new_warnings=diag,client='5.0.15.98370',release_local_run=real,fixture_runs=rows,
        cooldown_diagnostic_runs=probe,
        scope='本地单人。十个测试副本只为两项大厅属性传入固定值。两个冷却对照副本另加了技能冷却计时测试。模拟分队未连接战网。')
if __name__=='__main__':
    result=check()
    (build/'report.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),'utf8')
    print(len(result['fixture_runs']),'combinations verified',result['sha256'])
