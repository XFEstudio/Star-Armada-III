from ballot.base import *
from ballot import datafix,combat
from s2clientprotocol import sc2api_pb2 as proto
from xml.etree import ElementTree as ET
import shutil,datetime
b=folder/'build01'
main=b/dst
demo=b/'fixtures/32zh'/dst
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read_json(path):return json.loads(path.read_text('utf-8-sig'))
def run(label,end,base='ballot-'):
 samps=sorted((Path('work/api')/(base+label)).glob('loop*.pb'))
 assert samps and int(samps[-1].stem[4:])==end
 for p in samps:
  r=proto.Response.FromString(p.read_bytes())
  o=r.observation.observation
  assert r.status==proto.in_game and o.game_loop==int(p.stem[4:]) and not r.error and not r.observation.player_result and not r.observation.action_errors
 assert any(u.owner==1 for u in o.raw_data.units)
 return dict(last=end,samples=len(samps),resources=[o.player_common.minerals,o.player_common.vespene])
def bank(tag):
 f=Path.home()/'Documents/StarCraft II/Banks'/('SA3Ballot'+tag+'.SC2Bank')
 if not f.is_file():f=folder/f.name
 return {k.get('name'):int(k.find('Value').get('int')) for k in ET.parse(f).findall('.//Key') if k.find('Value').get('int') is not None}
def checkAll():
 ar=src();mp=mpyq.MPQArchive(str(main))
 sc=mp.read_file(code)
 assert sc==combat.apply(ar.read_file(code))==(b/'SA3Pure.galaxy').read_bytes()
 assert mp.read_file(datafix.PATH)==datafix.apply(ar)[datafix.PATH]
 assert digest(main)=='c164948654882488104579f40b6749c3c6b94d3483f804765ff2896028b13463'
 assert digest(demo)=='82dea569425b6427df3514a7e0cee404d9bbf9666268090ba1ca64e01e23e2ed'
 old=read_json(Path('work/zhfix/build02')/dst.with_suffix('.contents.json'))
 new=read_json(b/dst.with_suffix('.contents.json'))
 assert new.keys()==old.keys()
 dif=[k for k in new if old[k]!=new[k]]
 assert set(dif)=={'(attributes)',code.decode(),datafix.PATH.decode()}
 assert len(ET.fromstring(mp.read_file('BankList.xml')))==12
 assert all(x not in sc for x in [b'SA3_BallotTest',b'SA3_DReport',b'SA3_DropProbe',b'SA3Ballot',b'sa3Proof',b'SA3_MechProbe'])
 assert b'SA3FairLocal' in sc
 ar.file.close();mp.file.close()
 status={k:run(k,end,'vote-ui-01-') for k,end in [('main',1120),('32zh',5120)]}
 assert status['main']['resources']==[1320,678] and status['32zh']['resources']==[999999,999999]
 for k,end in [('CombatB',800),('StreakB',800),('DTrialA',1760),('DTrialB',1760),('DropA',2592),('DockA',656),('CardB',790),('MechA',4064)]:status[k]=run(k,end)
 probe=bank('CombatB')
 assert probe['tracked']==155 and probe['badslot']==probe['noDamage']==0
 for ix,m,g,v in [('empty',0,0,0),('none',0,0,0),('old',500,400,1),('new',500,400,2),('limit',0,0,2),('above',60,48,3),('npc',60,48,4),('env',30,24,5)]:
  assert [probe[pfx+ix] for pfx in ['m','g','live','saved']]==[m,g,v,v]
 assert probe['bank']==probe['Assists']==5
 streak=bank('StreakB')
 assert [streak[k] for k in ['arm1','arm2','streak1','streak2','after','upgrade','cleared','ticker']]==[299,298,1,2,2,1,0,400]
 dock=bank('DockA')
 assert [dock[k] for k in ['regularStop','regularResume','infestedStop','infestedResume']]==[1,0,0,0]
 data=json.loads(subprocess.check_output([sys.executable,'work/ballot/data_verify.py','DTrialA','DTrialB','DropA','MechA'],encoding='utf8'))
 assert data==read_json(folder/'data_observations.json')
 teams=json.loads(subprocess.check_output([sys.executable,'work/modes/team_check.py',str(main)],encoding='utf8'))
 lobby=json.loads(subprocess.check_output([sys.executable,'work/modes/check_lobby.py',str(main)],encoding='utf8'))
 stats=subprocess.check_output(['node','work/zhfix/test_stats.cjs',str(b/'SA3Pure.galaxy')],encoding='utf8')
 assert stats.startswith('PASS') and teams['variantRuns']==24832 and teams['fallbackRuns']==24
 return dict(base_sha256=sha,sha256=digest(main),offline_sha256=digest(demo),entries=len(new),changed=dif,api=status,combat=probe,streak=streak,docks=dock,lobby=lobby,teams=teams,stats=stats)
if __name__=='__main__':
 info=checkAll()
 (folder/'validated.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
 print(info['sha256'],info['changed'])
