"""Build a separate editable edition on top of the actual CN 1.0 source."""
from editor_pack import *
from sandbox_restore import restore
from modes import lobby

reference=Path('国服发布源文件')/dst
reference_hash='eeb12a2da2e2a76743b3b321cb8aa7bf192f38b27319a62b1c47d4199a1087ad'
work=Path('work/modes')
def once(buf,src,dst):
    assert buf.count(src)==1,(src[:100],buf.count(src))
    return buf.replace(src,dst,1)

settings=br'''
// Attribute 1: mode (normal, deathmatch, sandbox, siege, domination).
// Attribute 2: team assignment (lobby teams or randomized teams).
// Use the editor's document-local IDs, then the explicit CN document ID.
// A direct local launch with no lobby gets the first variant.
string SA3_LobbyValue(string id) {
    string value = GameAttributeGameValue(id);
    if (value == "") { value = GameAttributeGameValue("[bnet:local/0.0/189981]" + id); }
    if (id == "1") {
        if (value == "0001" || value == "0002" || value == "0003" || value == "0004" || value == "0005") { return value; }
        return "0001";
    }
    if (value == "0001" || value == "0002") { return value; }
    return "0002";
}
'''
def apply_to_cleaned(raw):
    code=restore(raw)
    for i in (b'1',b'2'):
        code=once(code,b'II1IIII1("[bnet:local/0.0/"+l1111l1ll(MmSessionPoolSize)+"]'+i+b'")',b'SA3_LobbyValue("'+i+b'")')
    # Retire the unused namespace scanner, without touching the original
    # random allocation, team sizes or alliance setup.
    code=once(code,b';int\nMmSessionPoolSize;string[',b';string[')
    i=code.index(b'const int\n\n\n\nAES256KeySize=')
    j=code.index(b'bool\nMmSystemDriverPage;',i)
    assert b'l1IllI111()' in code[i:j] and j-i<1500
    code=code[:i]+code[j:]
    cut=b'playergroup\nl1II1l1l(int\n'
    code=once(code,cut,settings+cut)
    # Skip the optional upgrade when its catalog entry is not installed.
    upgrade=re.findall(br'l111llIll\(llll1Il11,"ACTIVETESTPLAYER",[^;]+;',code)
    assert len(upgrade)==1
    code=once(code,upgrade[0],b'if(CatalogEntryIsValid(c_gameCatalogUpgrade,"ACTIVETESTPLAYER")){'+upgrade[0]+b'}')
    assert code.count(b'SA3_LobbyValue(')==3
    assert not re.search(br'\b(?:KickFromGame|PlayerHandle|PlayerSetState)\(|\d+-S2-\d+-\d+|MmSessionPoolSize|SA3Imperial',code)
    callbacks=set(re.findall(br'\b(?:TriggerCreate|l11llIII1)\("([^"]+)"',code))
    assert not callbacks-set(re.findall(br'\bbool\s+(\w+)\(',code))
    assert b'SA3FairLocal' in code
    return code

def build(directory):
    assert hashlib.sha256(reference.read_bytes()).hexdigest()==reference_hash
    ar=mpyq.MPQArchive(str(reference))
    overrides=lobby.changes(ar)
    src=Path('work/local.galaxy').read_bytes()
    assert once(src,b'void InitMap()',b'void SA3_Initialize()')==ar.read_file('SA3Pure.galaxy')
    revised=apply_to_cleaned(src)
    overrides[b'SA3Pure.galaxy']=once(revised,b'void InitMap()',b'void SA3_Initialize()')
    assert [t.attrib['Locale'] for t in ET.fromstring(overrides[b'ComponentList.SC2Components']) if t.get('Type')=='text']==['zhCN']
    ar.file.close()
    directory.mkdir(exist_ok=True,parents=True)
    (directory/'modes.galaxy').write_bytes(revised)
    for key,blob in overrides.items(): (directory/key.decode()).write_bytes(blob)
    pack(reference,directory/dst.name,overrides)

if __name__=='__main__':build(work/sys.argv[1])
