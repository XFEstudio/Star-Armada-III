"""Build only from the released 1.2 map. Do not modify or publish the source."""
from pathlib import Path
import hashlib
import json
import sys
import subprocess
from fleet.base import check, code, dst, folder, mpyq, pack, unpacked, getblock
from fleet import battle_events, combat_lights, fleet_hud, hit_ring, impact_hosts

SOURCE=Path("国服1.2版")/dst
SOURCE_HASH="9ff449500dde42ec1873968f3e25a26eecc2590dad01ac77369cb914757bd708"


def patch_script(raw, panel=True):
    if hashlib.sha256(raw).hexdigest()!='0a95c3bd47963899e0b5693b4bc4018c7a6d5545727ae0008200ca728dd520eb':
        raise ValueError('Recheck the event filters for this source')
    sc=battle_events.apply(fleet_hud.apply(hit_ring.apply(raw)))
    a=sc.index(b'bool SA3_SyncTrialCards(')
    b=sc.index(b'void SA3_EnableTrials()',a)
    sc=sc[:a]+(folder/'battle_cards.galaxy').read_bytes().replace(b'\r\n',b'\n')+b'\n'+sc[b:]
    if panel:
        marker=b'void SA3_Initialize(){ ll11l1III(); IllIlll1();'
        assert sc.count(marker)==1
        display=(folder/'link_panel.galaxy').read_bytes().replace(b'\r\n',b'\n')
        assert not any(k in display for k in (b'GameSet',b'UnitSet',b'Bank',b'PlayerHandle',b'PlayerSet',b'Kick',b'GameOver'))
        sc=sc.replace(marker,display+b'\n'+marker+b' TriggerAddEventTimeElapsed(TriggerCreate("SA3_LinkInit"),15.0,c_timeGame);')
    for test in [b'SA3_LoadTest',b'SA3_Bench',b'SA3_HudTicks',b'SA3FleetPerf',b'SA3_CountBorn']:
        assert test not in sc
    return sc


def build(label, reduce_bursts=True, panel=True):
    dest=folder/label
    assert not dest.exists()
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SOURCE_HASH
    hit_ring.self_test()
    ar=mpyq.MPQArchive(str(SOURCE))
    combat_lights.check_terrain(ar)
    before=ar.read_file(combat_lights.ACTORS)
    after=combat_lights.apply(before)
    light_stats=combat_lights.verify(before,after)
    after=impact_hosts.apply(after,ar.read_file(rb'Base.SC2Data\GameData\UnitData.xml'))
    light_stats['minimal_hosts']=impact_hosts.HOSTS
    if reduce_bursts:
        from fleet import burst_layers
        after,light_stats['burst_layers']=burst_layers.apply(after)
    light_stats['sha256']=hashlib.sha256(after).hexdigest()
    sc=patch_script(ar.read_file(code),panel)
    check(dest,sc)
    out=dest/dst
    pack(SOURCE,out,{code:sc,combat_lights.ACTORS:after})
    result=mpyq.MPQArchive(str(out))
    entries=json.loads(out.with_suffix('.contents.json').read_text('utf8'))
    assert set(ar.files)==set(result.files)
    assert set(entries)=={x.decode() for x in ar.files}|{'(attributes)','(listfile)'}
    for key,v in entries.items():
        if key=='(attributes)':continue
        data={code:sc,combat_lights.ACTORS:after}.get(key.encode())
        if data is None:data=unpacked(*getblock(ar,key.encode()))
        assert hashlib.sha256(data).hexdigest()==v,key
    assert sc==result.read_file(code) and after==result.read_file(combat_lights.ACTORS)
    result.file.close()
    ar.file.close()
    def test(name):
        return json.loads(subprocess.check_output([sys.executable,'work/modes/'+name+'.py',str(out)],encoding='utf8'))
    lobby=test('check_lobby')
    team=test('team_check')
    stats=subprocess.check_output(['node','work/zhfix/test_stats.cjs',str(dest/'SA3Pure.galaxy')],encoding='utf8')
    assert stats.startswith('PASS') and team['variantRuns']==24832 and team['fallbackRuns']==24
    info=dict(base=SOURCE_HASH,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
              lobby=lobby,team=team,stats=stats,actors=light_stats,entries=len(entries),
              changed=[code.decode(),combat_lights.ACTORS.decode(),'(attributes)'])
    (dest/'verified.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
    print('PASS',info['sha256'],light_stats,team['variantRuns'])


if __name__=='__main__':
    build(sys.argv[1], '--keep-burst-layers' not in sys.argv, '--no-panel' not in sys.argv)
