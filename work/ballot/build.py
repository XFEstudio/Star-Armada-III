from ballot.base import *
from ballot import combat,datafix
from modes.test_copy import fixture
ar=src()
out=folder/sys.argv[1]
sc=combat.apply(ar.read_file(code))
mod=datafix.apply(ar)
ar.file.close()
check(out,sc)
assert all(x not in sc for x in [b'SA3_BallotTest',b'SA3_DReport',b'SA3_DropProbe',b'SA3Ballot',b'sa3Proof'])
assert b'SA3FairLocal' in sc and sc.count(b'SA3_ContinueStreak(')==2
pack(parent,out/dst,{**mod,code:sc})
fixture(out,'32zh',3,2)
a=mpyq.MPQArchive(str(out/dst))
assert a.read_file(code)==sc and a.read_file(datafix.PATH)==mod[datafix.PATH]
print('SHA256',hashlib.sha256((out/dst).read_bytes()).hexdigest())
prev=json.loads((Path('work/zhfix/build02')/dst.with_suffix('.contents.json')).read_text('utf8'))
now=json.loads((out/dst.with_suffix('.contents.json')).read_text('utf8'))
assert prev.keys()==now.keys()
changes=[k for k in now if now[k]!=prev[k]]
print('contents',len(now),'changed',changes)
assert set(changes)=={code.decode(),datafix.PATH.decode(),'(attributes)'}
