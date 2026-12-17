from editor_pack import *
from s2clientprotocol import sc2api_pb2 as sc
from collections import Counter
import json,sys,shutil,zipfile
from zhfix.build import oldhash,mp,root,unit,code
b=root/'build02'
out=Path('文字与战绩修复版')
test=Path('work/api')
title=dst.name
zh='星系舰队III纯净版'
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def getlog(p):
    return json.loads(p.read_text('utf-8-sig'))
def observation(tag,n):
    r=sc.Response.FromString((test/tag/f'loop{n:05d}.pb').read_bytes())
    assert r.status==sc.in_game and r.observation.observation.game_loop==n and not r.error and not r.observation.player_result and not r.observation.action_errors
    return r.observation.observation
def check(tag,stop):
    ns=sorted(int(f.stem[4:]) for f in (test/tag).glob('loop*.pb'))
    assert ns[-1]==stop
    obs=[observation(tag,n) for n in ns]
    assert any(u.owner==1 for u in obs[-1].raw_data.units)
    return dict(last=stop,samples=len(ns),resources=[obs[-1].player_common.minerals,obs[-1].player_common.vespene])
def release():
    assert digest(mp)==oldhash
    master=b/dst
    sha=digest(master)
    assert sha=='eb526fede188b632205c5199639a2753b0f5a1ede9dcf966151144ce1ffed6e3'
    alternate=b/'fixtures/32zh'/dst
    log=Path('work/zh-ui-02.log').read_text('utf-8-sig')
    assert sha in log and digest(alternate) in log and '32zh done 5120' in log
    api={k:check('zh-ui-02-'+k,stop) for k,stop in [('main',1120),('32zh',5120)]}
    assert api['main']['resources']==[1320,678] and api['32zh']['resources']==[999999,999999]
    for i in [1,2]:
        tag='zh-probe-a-'+str(i)
        assert observation(tag,640).player_common.food_cap==10+i
        check(tag,1120)
    bank=Path.home()/'Documents/StarCraft II/Banks/LocalZhTestProbeA.SC2Bank'
    saved=root/bank.name
    bankfile=bank if bank.exists() else saved
    kv={x.get('name'):int(x.find('Value').get('int'))for x in ET.parse(bankfile).findall('.//Key') if x.find('Value').get('int') is not None}
    assert kv==dict(GamesPlayed=2,Rating=2507,Won=1,Lost=1)
    ar=mpyq.MPQArchive(str(master))
    sf=ar.read_file(code)
    assert b'SA3_StatsTest' not in sf and b'LocalZhTest' not in sf and b'SA3FairLocal' in sf and b'SA3_Initialize()' in sf
    assert ar.read_file(code)==(b/'SA3Pure.galaxy').read_bytes()
    testsrc=mpyq.MPQArchive(str(alternate))
    assert testsrc.read_file(code)==sf.replace(b'string value = GameAttributeGameValue(id);',b'string value = "0003";\n    if (id == "2") { value = "0002"; }')
    assert len(ET.fromstring(ar.read_file('BankList.xml')))==12
    assert ar.read_file(gs)==testsrc.read_file(gs) and ar.read_file(unit)==testsrc.read_file(unit)
    assert len(ar.read_file(gs))==1961348
    assert all(b'SA3FairLocal' in a.read_file('BankList.xml') for a in (ar,testsrc))
    changes=getlog(b/'changes.json')
    assert len(changes)==len(set(k for kind,k,_,_ in changes))==407
    added=sum(old is None for kind,k,old,new in changes)
    assert added==53
    for kind,k,old,new in changes:
        assert new.count('<c ')==new.count('</c>') and '</n>' not in new
        if kind in ['loading','tutorials']:
            assert re.findall('<img [^>]*>',old)==re.findall('<img [^>]*>',new)
    teams=getlog(b/'team.log')
    assert teams['variantRuns']==24832 and teams['fallbackRuns']==24 and teams['scriptSha256']==hashlib.sha256(sf).hexdigest()
    lobby=getlog(b/'lobby.log')[0]
    assert [v['random_team'] for v in lobby['variants']]==[True,False]
    ar.file.close();testsrc.file.close()
    print('ready',api,kv,added)
    if 'check' in sys.argv:return
    assert not out.exists()
    out.mkdir()
    imgs=out/'实测';imgs.mkdir()
    demo=out/'仅供离线试玩';demo.mkdir()
    shutil.copyfile(master,out/dst)
    assert sha==digest(out/dst)
    sand=demo/(zh+'（单人沙盒试玩）.SC2Map')
    shutil.copyfile(alternate,sand)
    assert digest(sand)==digest(alternate)
    for fn,path in {
        '第二局开局':'zh-probe-a-2/screen-640/details/part-2x',
        '第二局结算':'zh-probe-a-2/screen-1120/details/part-2x',
        '开局投票':'zh-ui-02-main/extra-64/details/overview',
        '中文按钮':'zh-ui-02-main/screen-320/details/part-2x',
        '沙盒操作':'zh-ui-02-32zh/extra-800/details/overview',
    }.items():
        shutil.copyfile(test/(path+'.png'),imgs/(fn+'.png'))
    assert all(p.stat().st_size>10000 for p in imgs.glob('*.png'))
    groups={'units':'平台与单位','ships':'舰船技能','polish':'按钮及标签','tutorials':'F12 教程','loading':'加载界面','reward':'战斗与奖励','stats':'战绩','messages':'提示与界面'}
    output=[dict(分类=groups[kind],文本键=k,原文=old,修订=new) for kind,k,old,new in changes]
    (out/'文字修订明细.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),'utf8')
    (out/'修订说明.md').write_text((root/'notes.md').read_text('utf8').replace('@SHA@',sha),'utf8')
    (out/'校验记录.json').write_text(json.dumps(dict(sha256=sha,base_sha256=oldhash,offline_sha256=digest(sand),text_keys=len(changes),new_keys=added,rebuilt_entries=2479,observations=api,simulated_probe=kv,lobby=lobby,team_check=teams),ensure_ascii=False,indent=2),'utf8')
    with zipfile.ZipFile(out.with_suffix('.zip'),'x',compression=zipfile.ZIP_STORED) as z:
        for path in out.rglob('*'):
            if path.is_file() and demo not in path.parents:z.write(path,path.relative_to(out).as_posix())
    with zipfile.ZipFile(out.with_suffix('.zip')) as z:
        assert z.testzip() is None and hashlib.sha256(z.read(title)).hexdigest()==sha
    print('verified',out,len(output),sha)
if __name__=='__main__':release()
