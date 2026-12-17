"""Assemble new files only, separate from the earlier source and its ZIP."""
from mode_pack import *
import shutil,zipfile
from modes.check_lobby import verify
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def copy(src,target):
    if not target.exists():
        with src.open('rb') as i,target.open('xb') as o:shutil.copyfileobj(i,o,1024*1024)
    assert sha(src)==sha(target)
release=Path('分队与模式修复版')
build=work/'build01'
screenshot=release/'实测'
screenshot.mkdir(exist_ok=True)
files=[
    ('md-normal-01',160,'overview','主地图开局'),
    ('md-cases-02-31b',544,'overview','单人沙盒'),
    ('md-cases-05-32m-cd',976,'part-2x','沙盒冷却'),
    ('md-cases-05-12m-cd',1120,'part-2x','普通局冷却')]
for tag,n,kind,title in files:
    d=Path('work/api')/tag/f'screen-{n}'
    assert json.loads((d/'capture.json').read_text('utf-8-sig'))['status']=='captured'
    copy(d/'details'/f'{kind}.png',screenshot/(title+'.png'))
doc=release/'分队与模式说明.md'
for f in re.findall(r'\]\(([^)]+)\)',doc.read_text('utf8')):
    assert (release/f).exists() or f in (dst.name,'校验记录.json')
m=release/dst.name
copy(build/dst.name,m)
report=json.loads((build/'report.json').read_text('utf8'))
assert report['sha256']==sha(m) and report['source_sha256']==sha(reference)
report['lobby']=verify(m)
report['lobby']['source']=m.name
report['cooldown_skill']='MULEDronesCommander'
report['cooldown_observed_seconds']={'沙盒模式':[355.1,0.0],'正常模式':[355.1,335.1]}
(reportfile:=release/'校验记录.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n','utf8')
zipname=release.with_suffix('.zip')
members=[m,doc,reportfile]+sorted(screenshot.glob('*.png'))
assert len(members)==7
with zipfile.ZipFile(zipname,'x',compression=zipfile.ZIP_STORED) as z:
    for f in members:z.write(f,f.as_posix())
with zipfile.ZipFile(zipname) as z:
    assert z.testzip() is None and len(z.namelist())==len(members)
    with z.open(m.as_posix()) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==report['sha256']
print(m,m.stat().st_size,sha(m))
print(zipname,zipname.stat().st_size,sha(zipname))
# The unchanged sandbox fixture is convenient for offline play with no lobby.
demo=Path('仅供离线试玩')/'星系舰队III纯净版（单人沙盒试玩）.SC2Map'
demo.parent.mkdir(exist_ok=True)
h=next(t['map_sha256']for t in report['fixture_runs']if t['run']=='md-cases-03-32c')
copy(build/'fixtures'/'32c'/dst.name,demo)
assert sha(demo)==h
print(demo,sha(demo))
