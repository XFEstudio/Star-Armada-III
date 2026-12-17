"""Report only anonymous, aggregate attributes from exact-map replays."""
from mode_pack import *
from collections import Counter
import runpy
def aggregate():
    root=Path.home()/'Documents'/'StarCraft II'/'Accounts'
    v=runpy.run_path('.deps/s2protocol/versions/protocol98745.py')
    seen=set();result=Counter()
    for p in root.rglob('*.SC2Replay'):
        try:
            r=mpyq.MPQArchive(str(p),listfile=False)
            try:
                b=r.read_file('replay.details')
                if bytes.fromhex(keys[15]) not in b:continue
                dd=v['decode_replay_attributes_events'](r.read_file('replay.attributes.events'))['scopes'][16]
            finally:r.file.close()
        except Exception:continue
        sig=hashlib.sha256(p.read_bytes()).digest()
        if sig in seen: continue
        seen.add(sig)
        assert (dd[1][0]['namespace'],dd[2][0]['namespace'])==(178849,178849)
        result[tuple(dd[i][0]['value'].decode() for i in [1,2,2000,3010])]+=1
    return [dict(mode=m,teams=t,setup=z,alliances=a,unique_replays=c) for (m,t,z,a),c in result.items()]
if __name__=='__main__':print(json.dumps(aggregate(),indent=2))
