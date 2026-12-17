"""Build and validate the exact map. Use a fresh build folder each time."""
from fleet.integrate import *
from modes.test_copy import fixture
from xml.etree import ElementTree as ET
from fleet.outfit_probe import audit
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def make(out):
 assert not out.exists()
 ar=src()
 ch=build(ar)
 tests=audit(ar,ch)
 assert len(tests)==15
 check(out,ch[code])
 assert all(x not in ch[code] for x in [b'SA3_BallotTest',b'SA3_BugProbe',b'sa3Proof',b'sa3LeaveProof',b'SA3_ProbeChat',b'MatrixBank',b'SA3FleetEmp',b'SA3FleetTower',b'SA3FleetAura'])
 assert b'SA3FairLocal' in ch[code]
 assert len(ch[gs.encode()])<1982124
 for k in ch:
  if k.endswith(b'.xml'):ET.fromstring(ch[k])
 ar.file.close()
 f=out/dst
 keys={x.decode()for x in ch}
 pack(parent,f,ch)
 ar=src();mp=mpyq.MPQArchive(str(f))
 assert set(ar.files)==set(mp.files)
 assert all(v==mp.read_file(k) for k,v in ch.items() if k.decode() in keys)
 old=json.loads((Path('work/ballot/build01')/dst.with_suffix('.contents.json')).read_text('utf8'))
 new=json.loads(f.with_suffix('.contents.json').read_text('utf8'))
 assert old.keys()==new.keys()
 changed={k for k in old if old[k]!=new[k]}
 print('changed',sorted(changed))
 assert changed==keys|{'(attributes)'},(changed^keys)
 assert mp.read_file('BankList.xml')==ar.read_file('BankList.xml')
 mp.file.close(); ar.file.close()
 fixture(out,'32zh',3,2)
 demo=out/'fixtures/32zh'/dst
 def test(p):return json.loads(subprocess.check_output([sys.executable,'work/modes/'+p+'.py',str(f)],encoding='utf8'))
 lobby=test('check_lobby')
 team=test('team_check')
 stats=subprocess.check_output(['node','work/zhfix/test_stats.cjs',str(out/'SA3Pure.galaxy')],encoding='utf8')
 assert stats.startswith('PASS') and team['variantRuns']==24832 and team['fallbackRuns']==24
 info=dict(sha256=digest(f),demo=digest(demo),base=sha,changed=sorted(changed),entries=len(new),chinese=len(ch[gs.encode()]),team=team,stats=stats,lobby=lobby,upgrade=tests)
 (out/'verified.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),'utf8')
 print('OK',info['sha256'],info['chinese'],team['variantRuns'],stats[:90])
if __name__=='__main__':make(folder/sys.argv[1])
