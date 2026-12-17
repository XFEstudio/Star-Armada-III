"""SC2 local smoke test on the interactive desktop. Launches one windowed client.
Run from the workspace with the project Python environment. No existing client is used.
"""
from pathlib import Path
from datetime import datetime
import sys, json, os
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'.deps'))
from engine import Session,entry,sc

def validate(folder):
    for loop in (160,640,1120):
        res=sc.Response.FromString((folder/f'loop{loop:05}.pb').read_bytes())
        obs=res.observation.observation
        if res.status!=sc.in_game or res.error or res.observation.player_result or res.observation.action_errors:
            raise RuntimeError(f'Unexpected game state at loop {loop}')
        if obs.game_loop!=loop or (loop>=640 and not any(u.owner==1 for u in obs.raw_data.units)):
            raise RuntimeError(f'Missing player units at loop {loop}')
    if not (folder/'LocalTest.SC2Replay').stat().st_size:
        raise RuntimeError('Test replay empty')

def main():
    os.chdir(base)
    file=base/json.loads((base/'校验记录.json').read_text(encoding='utf8'))['file']
    if not file.is_file():
        raise FileNotFoundError(file)
    folder=entry('check-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    os.environ.update(TEST_HUD='1',VOTE_RACE='Terran',CONTROL='0')
    client=Session(folder)
    try:
        client.connect()
        if not client.play(file,folder,[0,64,96,160,320,480],ai=0,render=False):
            raise RuntimeError('Unable to create or join the local match')
        validate(folder)
        print('Smoke test passed at loop 1120. Evidence:',folder)
    finally:
        client.close()

if __name__=='__main__':
    main()
