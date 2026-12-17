from pathlib import Path
from collections import Counter
from s2clientprotocol import sc2api_pb2 as sc
from google.protobuf import text_format
import mpyq,runpy,re,hashlib,math,json
def load(p):return Path(p).read_text(encoding='utf-8-sig')
def obj(p):return json.loads(load(p))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
record=obj('work/pre-rename.json')
title='星系舰队III纯净版'
file=Path(title+'.SC2Map')
digest=sha(file)
baseline=record['sha256']
assert baseline=='060bf3ca8441551975fa229d42b77288367f9815495e6121b9e1a3794e9b61ee'
checks=record['checks']
entries=obj('work/contents.json')
assert len(entries)==2525 and set(entries)==set(record['entry_sha256'])
changed=sorted(k for k,v in entries.items() if v!=record['entry_sha256'][k])
strings=[lang+r'.SC2Data\LocalizedData\GameStrings.txt' for lang in ('zhCN','enUS')]
assert changed==sorted(['DocumentHeader','(attributes)',*strings])
archive=mpyq.MPQArchive(str(file))
for name in strings:
 content=archive.read_file(name).decode('utf-8-sig')
 assert 'DocInfo/Name='+title in content.splitlines()
 assert '欢迎来到'+title+'！' in content and '本地公平版' not in content
assert archive.read_file('DocumentHeader').count(b'DocInfo/Name')==3
assert archive.read_file('DocumentHeader').count(title.encode())==6
archive.file.close()
assert sha('work/local.galaxy')==entries['MapScript.galaxy']
code=load('work/local.galaxy')
cb=re.findall(r'\bl11llIII1\("([^"]+)"',code)
missing=set(cb)-set(re.findall(r'\bbool\s+(\w+)\(',code))
assert not missing
assert not re.search(r'\b(?:KickFromGame|PlayerHandle|PlayerSetState)\(|\d+-S2-\d+-\d+',code)
assert not any(t in code for t in ['"II11llI"','"IIII11I"','l1IIIII11();','l1llIIllI();'])
assert code.count('!sa3SoloStart&&')==8 and code.count('sa3SoloStart=')==2
assert len(re.findall(r'\bll1lIIIl1\(',code))==34
diag=Counter('Unused variable' if 'variable is defined but never used' in m else m for n,m in obj('work/local.galaxy.checks.json'))
assert sum(diag.values())==95 and diag['Unused variable']==78
checks.update(script_sha256=entries['MapScript.galaxy'],literal_callbacks=len(set(cb)),literal_callback_sites=len(cb),undefined_literal_callbacks=sorted(missing),typecheck_diagnostics=diag,top_level_statements=7279,removed_registrations=46)
record.update(file=file.name,bytes=file.stat().st_size,sha256=digest,entry_sha256=entries)
checks['rename']=dict(title=title,previous_sha256=baseline,changed_entries=changed)
v=runpy.run_path('.deps/s2protocol/versions/protocol98745.py')
def verify(tag,race):
 d=Path('work/api')/tag
 log=load('work/'+tag+'.log')
 assert 'sha256 '+baseline in log and 'game 星系舰队III（本地公平版）' in log and 'test returned True' in log
 assert 'API error' not in log and 'action errors' not in log
 obs={}
 for f in sorted(d.glob('loop*.pb')):
  r=sc.Response.FromString(f.read_bytes())
  assert r.status==sc.in_game and not r.observation.player_result and not r.observation.action_errors and not r.error
  obs[r.observation.observation.game_loop]=r.observation
 assert max(obs)==6560 and obs[160].chat[0].message=='-vote '+race
 assert len(obs[640].observation.raw_data.units)>50
 assert obs[6560].observation.player_common.minerals>obs[640].observation.player_common.minerals
 data=sc.ResponseData.FromString((d/'data.pb').read_bytes())
 names={u.unit_id:u.name for u in data.units}
 rep=d/'LocalTest.SC2Replay'
 ar=mpyq.MPQArchive(str(rep))
 hdr=v['decode_replay_header'](ar.header['user_data_header']['content'])
 assert hdr['m_elapsedGameLoops']==6560 and hdr['m_version']['m_baseBuild']==98370
 det=v['decode_replay_details'](ar.read_file('replay.details'))
 assert det['m_title'].decode()=='星系舰队III（本地公平版）' and len(det['m_playerList'])==1
 events=[e for e in v['decode_replay_game_events'](ar.read_file('replay.game.events')) if e['_event'].endswith('SCmdEvent')]
 ar.file.close()
 frames={}
 for i in [160,640,4640,5120,6560]:
  o=obs[i].observation
  frames[i]=dict(state='in_game',minerals=o.player_common.minerals,vespene=o.player_common.vespene,observed_units=len(o.raw_data.units),owned=[names[u.unit_type] for u in o.raw_data.units if u.owner==1])
 case=dict(map_sha256=baseline,participants=1,vote=obs[160].chat[0].message,observations_checked=len(obs),frames=frames,action_errors=0,replay=str(rep.as_posix()),replay_sha256=sha(rep),replay_loops=hdr['m_elapsedGameLoops'])
 if (d/'order.json').exists():
  move=obj(d/'order.json')
  path={}
  for i,r in obs.items():
   if i<move['loop']:continue
   for u in r.observation.raw_data.units:
    if u.tag==move['tag'] and u.owner==1:
     path[i]=[u.pos.x,u.pos.y]
  assert move['result']==[1] and math.dist(move['origin'],move['target'])>20
  assert any(math.dist(xy,move['target'])<0.1 for xy in path.values())
  assert any(e['_gameloop']==move['loop'] and 'TargetPoint' in e['m_data'] and math.dist([e['m_data']['TargetPoint'][k]/4096 for k in ('x','y')],move['target'])<0.01 for e in events)
  case['movement']=dict(**move,positions=path,replay_command_matches=True)
 return case
tests=[verify('finalplay','Terran'),verify('flight','Zerg')]
assert 'movement' in tests[1]
checks['before_rename_gameplay_test']=checks.pop('gameplay_test')
assert json.loads(json.dumps(tests))==checks['before_rename_gameplay_test']['tests']
folder=Path('work/api/pure-title')
info=text_format.Parse(load(folder/'info.txt'),sc.ResponseGameInfo())
assert info.map_name==title and Path(info.local_map_path).name==file.name
log=load('work/pure-title.log')
assert 'sha256 '+digest in log and 'test returned True' in log
rep=folder/'LocalTest.SC2Replay'
ar=mpyq.MPQArchive(str(rep))
hdr=v['decode_replay_header'](ar.header['user_data_header']['content'])
det=v['decode_replay_details'](ar.read_file('replay.details'))
ar.file.close()
assert hdr['m_elapsedGameLoops']==1120 and det['m_title'].decode()==title
frames=[]
for f in sorted(folder.glob('loop*.pb')):
 r=sc.Response.FromString(f.read_bytes())
 assert r.status==sc.in_game and not r.observation.player_result and not r.observation.action_errors and not r.error
 o=r.observation.observation
 frames.append(o.game_loop)
assert frames==[0,64,160,320,640,1120] and any(u.owner==1 for u in o.raw_data.units)
case=dict(map_sha256=digest,participants=1,client_title=info.map_name,replay_title=det['m_title'].decode(),replay=rep.as_posix(),replay_sha256=sha(rep),replay_loops=hdr['m_elapsedGameLoops'],in_game_frames=frames,action_errors=0)
checks['gameplay_test']=dict(client='5.0.15.98370',renderer='D3D9',mode='SC2 API, local, one participant, stepped',tests=[case],not_tested=checks['before_rename_gameplay_test']['not_tested'])
save('work/pure-results.json',checks['gameplay_test'])
save('校验记录.json',record)
print('Verified',len(set(cb)),len(cb),diag['Unused variable'],digest,entries['MapScript.galaxy'])
for c in tests:print(c['vote'], c['frames'][6560],c.get('movement',{}).get('positions'))
