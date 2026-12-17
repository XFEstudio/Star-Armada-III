from editor_pack import *
from zhfix import units,ships,tutorials,reward,polish,messages,stats
from collections import Counter
from trace import human
import json,subprocess,sys
root=Path('work/zhfix')
mp=Path('分队与模式修复版')/dst
unit=br'Base.SC2Data\GameData\UnitData.xml'
code=b'SA3Pure.galaxy'
oldhash='d63bf3b22e7ad325817d48e3c536a94a6c07a9f96e60dc49568081a7fe9d3703'

def mk(folder,probe=None):
    assert hashlib.sha256(mp.read_bytes()).hexdigest()==oldhash
    folder.mkdir(exist_ok=True,parents=True)
    ar=mpyq.MPQArchive(str(mp))
    def serialize(t):
        assert all(not re.search('[\r\n]',k+v) for k,v in t.items())
        return as_text(''.join(k+'='+v+'\n'for k,v in t.items()))
    orig=dict(l.split('=',1)for l in read(gs,ar).splitlines())
    assert serialize(orig)==ar.read_file(gs)
    t=orig.copy()
    trace={}
    def update(fn,*a):
        old=t.copy()
        result=fn(*a,t)
        group=fn.__module__.split('.')[-1]
        diff=[k for k in t if old.get(k)!=t[k]]
        print(group,len(diff),len(serialize(t))-len(serialize(old)),flush=True)
        assert not set(diff)&trace.keys()
        for k in diff:trace[k]=group
        return result
    for part in [units,ships,polish,tutorials,messages]:
        update(part.apply)
    if not probe or 'loading' in sys.argv:
        from zhfix import loading
        update(loading.apply)
    sc=update(stats.apply,update(reward.apply,ar.read_file(code)))
    sc=messages.apply_script(sc)
    u=units.apply_xml(ar.read_file(unit))
    def inspect(a,b):
        assert len(a)==len(b) and a.tag==b.tag and a.text==b.text and a.tail==b.tail
        if a.attrib!=b.attrib:
            assert a.tag in ['Subtitle','LifeArmorTip','ShieldArmorTip'] and set(a.attrib)==set(b.attrib)=={'value'} and b.get('value') in t,(a.tag,a.attrib,b.attrib)
            changed[a.tag]+=1
        for i,j in zip(a,b):inspect(i,j)
    changed=Counter()
    inspect(ET.fromstring(ar.read_file(unit)),ET.fromstring(u))
    print('UI refs',changed)
    assert changed==Counter(Subtitle=31,LifeArmorTip=6,ShieldArmorTip=6)
    assert not re.search(br'\b(?:KickFromGame|PlayerHandle|PlayerSetState)\(|\d+-S2-\d+-\d+|MmSessionPoolSize|SA3Imperial',sc)
    missing=set(re.findall(r'StringExternal\("([^"]+)"',human(sc.decode('utf8'))))-t.keys()
    assert missing=={'Unit/Name/Zergling'},missing
    assert sc.count(b'BankLoad("SA3FairLocal", p)')==1
    assert not (set(orig)-set(t))
    assert not any(v=='' and orig.get(k,'') for k,v in t.items())
    assert len(serialize(t))<=len(serialize(orig))
    print('locale',len(serialize(t)),len(trace),'changes, of which',len(set(t)-set(orig)),'new')
    (folder/'changes.json').write_text(json.dumps([[trace[k],k,orig.get(k),t[k]] for k in trace],ensure_ascii=False,indent=2),'utf8')
    changes={gs.encode():serialize(t),code:sc,unit:u}
    if probe:
        from zhfix.probe_stats import inject
        inject(changes,ar,probe)
    ar.file.close()
    for k,v in changes.items():
        out=folder/k.decode()
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(v)
    check=folder/'modes.galaxy'
    check.write_bytes(changes[code].replace(b'void SA3_Initialize()',b'void InitMap()'))
    r=subprocess.check_output(['node','work/check.js',str(check)],encoding='utf8')
    print(r[:95])
    assert 'parse 0 bind 0' in r
    def diagnostics(f):
        return Counter(m for i,m in json.loads(Path(str(f)+'.checks.json').read_text('utf8')))
    extra=diagnostics(check)-diagnostics('work/modes/build01/modes.galaxy')
    assert not extra,extra
    if 'dry' in sys.argv:return
    pack(mp,folder/dst.name,changes)
    if not probe:
        def digests(d):return json.loads((d/dst.name).with_suffix('.contents.json').read_text('utf8'))
        old=digests(Path('work/modes/build01'))
        new=digests(folder)
        assert set(old)==set(new)
        assert {k for k in new if old[k]!=new[k]}=={code.decode(),unit.decode(),gs,'(attributes)'}
        from modes.test_copy import fixture
        fixture(folder,'32zh',3,2)
if __name__=='__main__':mk(root/sys.argv[1],sys.argv[1] if 'probe' in sys.argv else None)
