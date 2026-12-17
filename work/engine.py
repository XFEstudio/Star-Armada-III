"""Local-only SC2 client test. Never connects to another SC2 process."""
from pathlib import Path
import os,sys,time,json,hashlib,subprocess,uuid,socket,websocket,ctypes
from s2clientprotocol import sc2api_pb2 as sc, common_pb2 as co
from s2clientprotocol import query_pb2 as query, error_pb2
from PIL import Image
from collections import Counter
root=Path(r'D:\StarCraft II')
game=root/'Versions/Base98370/SC2_x64.exe'
out=Path.cwd()/'work'/'api'
out.mkdir(exist_ok=True,parents=True)
os.environ['NO_PROXY']='localhost,127.0.0.1'
def entry(tag):
 pth=out/tag;pth.mkdir(exist_ok=True)
 return pth
def launch(folder):
 with socket.socket() as s:
  s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 info=subprocess.STARTUPINFO()
 info.dwFlags=subprocess.STARTF_USESHOWWINDOW
 info.wShowWindow=0
 args=[game,'-listen','127.0.0.1','-port',port,'-displayMode',0,'-windowwidth',1024,'-windowheight',720,
       '-windowx',-16000,'-windowy',-16000,'-dataDir',str(root)+'\\','-tempDir',str(folder)+'\\','-logfile',folder/'client.log','-noSound','-verbose']
 env=dict(os.environ,TEMP=str(folder),TMP=str(folder))
 with (folder/'stdout.log').open('wb') as log:
  proc=subprocess.Popen(list(map(str,args)),stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,cwd=root/'Support64',env=env,startupinfo=info,creationflags=subprocess.CREATE_NO_WINDOW)
 print('test pid',proc.pid,'local port',port,flush=True)
 return proc,port
class Session:
 def __init__(self,path):
  self.folder=path
  self.proc,self.port=launch(path)
  self.ws=None
 def connect(self):
  for i in range(100):
   if self.proc.poll() is not None:raise RuntimeError('test process closed, code '+str(self.proc.returncode))
   try:
    self.ws=websocket.create_connection('ws://127.0.0.1:%d/sc2api'%self.port,timeout=2)
    break
   except (OSError,websocket.WebSocketException):time.sleep(0.5)
  if not self.ws:raise RuntimeError('new client did not open test port')
  self.ws.settimeout(100)
  print('API',self.request(ping=sc.RequestPing()).ping)
 def request(self,**kwargs):
  req=sc.Request(**kwargs);self.ws.send_binary(req.SerializeToString())
  r=sc.Response.FromString(self.ws.recv())
  if r.error:print('API error',list(r.error))
  return r
 def close(self):
  if self.ws:
   try:self.ws.settimeout(3);self.request(quit=sc.RequestQuit())
   except Exception:pass
   self.ws.close()
  try:self.proc.wait(6)
  except subprocess.TimeoutExpired:self.proc.terminate();self.proc.wait(8)
 def capture_window(self,folder):
  tool=Path.home()/'.codex/skills/background-visual-check/scripts/window_capture.py'
  def run(*params):
   return subprocess.run([sys.executable,str(tool),*params],capture_output=True,encoding='utf8',timeout=12,creationflags=subprocess.CREATE_NO_WINDOW)
  try:
   wins=json.loads(run('list','--pid',str(self.proc.pid)).stdout)['windows']
   print('own windows',str(wins)[:520])
   if len(wins)==1 and int(wins[0]['pid'])==self.proc.pid and self.proc.poll() is None:
    ans=run('capture','--hwnd',str(wins[0]['hwnd']),'--pid',str(self.proc.pid),'--client-only','--out',str(folder))
    print('background window',ans.returncode,ans.stdout[:140],ans.stderr[:180])
  except Exception as exc:print('native capture unavailable',exc)
 def play(self,mp,folder,steps,ai=0,render=True,participants=1):
  print('local map',mp.name,'sha256',hashlib.sha256(mp.read_bytes()).hexdigest())
  g=sc.RequestCreateGame(local_map=sc.LocalMap(map_path=str(mp.resolve())),realtime=False)
  for _ in range(participants):g.player_setup.add(type=sc.Participant)
  for _ in range(ai):g.player_setup.add(type=sc.Computer,race=co.Zerg,difficulty=sc.VeryEasy)
  r=self.request(create_game=g);print('creation',r)
  if r.create_game.HasField('error') or r.error:return False
  opt=sc.InterfaceOptions(raw=True,score=True)
  if render:
   opt.render.resolution.x=960;opt.render.resolution.y=540
   opt.render.minimap_resolution.x=192;opt.render.minimap_resolution.y=192
   opt.render.width=32.0
  r=self.request(join_game=sc.RequestJoinGame(race=co.Terran,options=opt,player_name='LocalTest'))
  print('join',r)
  if r.join_game.HasField('error') or r.error:return False
  inf=self.request(game_info=sc.RequestGameInfo()).game_info
  print('game',inf.map_name,inf.mod_names,len(inf.player_info),inf.start_raw.map_size)
  (folder/'info.txt').write_text(str(inf).split('start_raw {')[0],'utf8')
  data=self.request(data=sc.RequestData(unit_type_id=True,ability_id=True)).data
  (folder/'data.pb').write_bytes(data.SerializeToString())
  names={u.unit_id:u.name for u in data.units}
  me=r.join_game.player_id
  tracked=None
  actions=os.getenv('CONTROL')=='1'
  hud=os.getenv('TEST_HUD')=='1'
  if actions or hud:assert participants==1 and ai==0 and len(inf.player_info)==1
  for dt in steps:
   if dt:
    r=self.request(step=sc.RequestStep(count=dt))
    print('step',sc.Status.Name(r.status))
   r=self.request(observation=sc.RequestObservation())
   obs=r.observation.observation
   snap=folder/('loop%05d'%obs.game_loop)
   snap.with_suffix('.pb').write_bytes(r.SerializeToString())
   print('status',sc.Status.Name(r.status),'loop',obs.game_loop,'units',len(obs.raw_data.units),'types',Counter(u.unit_type for u in obs.raw_data.units).most_common(6),'owners',Counter(u.owner for u in obs.raw_data.units),'minerals',obs.player_common.minerals,'camera',round(obs.raw_data.player.camera.x),round(obs.raw_data.player.camera.y),'results',list(r.observation.player_result),'chat count',len(r.observation.chat))
   img=obs.render_data.map
   if img.bits_per_pixel==24:Image.frombytes('RGB',(img.size.x,img.size.y),img.data).save(snap.with_suffix('.png'))
   own=[u for u in obs.raw_data.units if u.owner==me]
   print('my units',[(names.get(u.unit_type),round(u.pos.x,1),round(u.pos.y,1),int(u.health)) for u in own[:7]])
   if hud and obs.game_loop==64:
    req=sc.RequestAction()
    chat=req.actions.add().action_chat;chat.channel=sc.ActionChat.Broadcast;chat.message='-vote '+os.getenv('VOTE_RACE','Terran')
    print('local race ballot',self.request(action=req).action)
   if hud and obs.game_loop in ((640,5120,6560) if actions else (160,640,1120)):
    time.sleep(0.4)
    self.capture_window(folder/('screen-%d'%obs.game_loop))
   if actions:
    if r.observation.action_errors:print('action errors',list(r.observation.action_errors))
    if obs.game_loop==1120 and not hud:
     req=sc.RequestAction()
     chat=req.actions.add().action_chat;chat.channel=sc.ActionChat.Team;chat.message='-info'
     print('local -info',self.request(action=req).action)
    if not tracked and obs.game_loop>=4640:
     q=query.RequestQuery()
     for u in own:q.abilities.add(unit_tag=u.tag)
     abilities=self.request(query=q).query.abilities
     for u,a in zip(own,abilities):
      ids=[c.ability_id for c in a.abilities]
      print('abilities',names.get(u.unit_type),ids[:24])
      ability=next((k for k in [16,3794,23] if k in ids),None)
      if not ability or not next((t.movement_speed for t in data.units if t.unit_id==u.unit_type),0):continue
      tracked=u.tag
      dx=15 if u.pos.x<128 else -15
      dy=15 if u.pos.y<128 else -15
      tx=u.pos.x+dx;ty=u.pos.y+dy
      req=sc.RequestAction()
      cmd=req.actions.add().action_raw.unit_command
      cmd.ability_id=ability
      cmd.unit_tags.append(tracked)
      cmd.target_world_space_pos.x=tx;cmd.target_world_space_pos.y=ty
      response=self.request(action=req)
      print('move order',tracked,'to',tx,ty,'ack',[error_pb2.ActionResult.Name(k) for k in response.action.result])
      (folder/'order.json').write_text(json.dumps(dict(loop=obs.game_loop,unit=names.get(u.unit_type),ability=ability,tag=tracked,origin=[u.pos.x,u.pos.y],target=[tx,ty],result=list(response.action.result)),indent=2))
      break
    if tracked:
     for u in own:
      if u.tag!=tracked:continue
      print('controlled unit',tracked,u.pos.x,u.pos.y,'orders',[(o.ability_id,o.target_world_space_pos.x,o.target_world_space_pos.y) for o in u.orders])
      req=sc.RequestAction();cam=req.actions.add().action_raw.camera_move.center_world_space
      cam.x=u.pos.x;cam.y=u.pos.y;self.request(action=req)
   if obs.game_loop==int(os.getenv('CAPTURE_AT','-1')):
    self.capture_window(folder/'native')
   if r.status!=sc.in_game:break
  if r.status==sc.in_game:
   try:
    replay=self.request(save_replay=sc.RequestSaveReplay()).save_replay.data
    if replay:(folder/'LocalTest.SC2Replay').write_bytes(replay)
   except Exception as ex:print('replay unavailable',ex)
  return True
if __name__=='__main__':
 folder=entry(sys.argv[1])
 file=Path(sys.argv[2]) if len(sys.argv)>2 else next(Path.cwd().glob('*.SC2Map'))
 sess=Session(folder)
 try:
  sess.connect()
  steps=[0,1,15,48,96,160,320,480,640,960,960,960]
  steps+=([1,31,96,192,160,480,960] if os.getenv('CONTROL')=='1' else [960,960])
  if os.getenv('TEST_HUD')=='1' and os.getenv('CONTROL')!='1':steps=[0,64,96,160,320,480]
  ok=sess.play(file,folder,steps,int(os.getenv('TEST_AI',0)),os.getenv('RENDER','1')=='1')
  print('test returned',ok)
 finally:sess.close()
