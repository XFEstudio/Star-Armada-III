from modes.test_game import *
import os
mp=Path('work/fleet')/sys.argv[1]/dst
folder=entry('fleet-'+sys.argv[1])
sess=Session(folder)
try:
 sess.connect()
 g=sc.RequestCreateGame(local_map=sc.LocalMap(map_path=str(mp.resolve())),realtime=False,random_seed=2701)
 g.player_setup.add(type=sc.Participant)
 r=sess.request(create_game=g)
 assert not r.create_game.HasField('error') and not r.error,r
 r=sess.request(join_game=sc.RequestJoinGame(race=co.Terran,options=sc.InterfaceOptions(raw=True,score=True),player_name='LocalTest'))
 assert not r.join_game.HasField('error') and not r.error,r
 dat=sess.request(data=sc.RequestData(unit_type_id=True,ability_id=True,upgrade_id=True)).data
 (folder/'data.pb').write_bytes(dat.SerializeToString())
 up={x.upgrade_id:x.name for x in dat.upgrades}
 ids={x.unit_id:x.name for x in dat.units}
 last=0
 for n in sorted(set([0,64,320]+[int(s)for s in sys.argv[2:]])):
  if n>last:sess.request(step=sc.RequestStep(count=n-last))
  last=n
  if str(n) in os.getenv("FLEET_CAP","").split():time.sleep(.53);sess.capture_window(folder/("screen-%d"%n))
  r=sess.request(observation=sc.RequestObservation())
  obs=r.observation.observation
  (folder/('loop%05d.pb'%n)).write_bytes(r.SerializeToString())
  assert obs.game_loop==n and r.status==sc.in_game and not r.error and not r.observation.action_errors and not r.observation.player_result
  now=obs.player_common
  owned=Counter(ids[u.unit_type] for u in obs.raw_data.units if u.owner==1)
  print(n,now.minerals,now.vespene,now.food_cap,dict(owned),[up[x]for x in obs.raw_data.player.upgrade_ids if any(k in up[x].lower() for k in ['bounty','blackops','bob','anticheese','ravenshield','flagshipselected'])])
  if n==64:talk(sess,'-vote '+os.getenv('FLEET_RACE','Terran'))
  for pair in os.getenv("FLEET_ACTIONS","").split("|"):
   if pair and int(pair.split(":",1)[0])==n:talk(sess,pair.split(":",1)[1])
 sess.request(leave_game=sc.RequestLeaveGame())
finally:sess.close()
bf=Path.home()/'Documents/StarCraft II/Banks'/('SA3Fleet'+sys.argv[1]+'.SC2Bank')
if bf.exists():
 import xml.etree.ElementTree as ET
 print([(x.get('name'),list(x.find('Value').attrib.values())[0]) for x in ET.parse(bf).findall('.//Key')])
