"""Isolated fixtures. Keep the game implementation unchanged. Only substitute
the lobby value source because a local SC2 API game has no Battle.net lobby."""
from mode_pack import *
probe=br'''
// Disposable probe, compiled only into the named cd fixtures. At 39 seconds
// add a long cooldown to the current selection. Observe again at 59 s.
bool TestCooldownProbe(bool testConds, bool runActions) {
    unit chosen = UnitGroupUnit(UnitGroupSelected(1), 1);
    fixed starting;
    fixed ending;
    if (chosen == null) { return false; }
    UnitAbilityAddCooldown(chosen, "MULEDronesCommander", "MULEDrones", 300.0);
    starting = UnitAbilityGetCooldown(chosen, "MULEDronesCommander", "MULEDrones");
    if (starting > 299.0) { PlayerModifyPropertyInt(1, c_playerPropSuppliesMade, c_playerPropOperSetTo, 32); }
    Wait(20.0, c_timeGame);
    ending = UnitAbilityGetCooldown(chosen, "MULEDronesCommander", "MULEDrones");
    if (ending == 0.0 && starting > 299.0) { PlayerModifyPropertyInt(1, c_playerPropSuppliesMade, c_playerPropOperSetTo, 48); }
    UIDisplayMessage(PlayerGroupAll(), c_messageAreaSubtitle, StringToText("MULE CD  " + FixedToString(starting, 1) + " -> " + FixedToString(ending, 1)));
    return true;
}
'''
def fixture(build,label,mode,teams):
    assert mode in range(1,6) and teams in range(1,3)
    mp=build/dst.name
    folder=build/'fixtures'/label
    folder.mkdir(exist_ok=True,parents=True)
    out=folder/dst.name
    if out.exists(): raise FileExistsError(out)
    ar=mpyq.MPQArchive(str(mp))
    raw=ar.read_file('SA3Pure.galaxy')
    # Feed ONLY the two string values back to the real validation/dispatch code.
    amended=once(raw,b'string value = GameAttributeGameValue(id);',(
        'string value = "000%d";\n    if (id == "2") { value = "000%d"; }'%(mode,teams)).encode())
    assert settings in raw
    assert raw.split(settings)[1] in amended
    if label.endswith('cd'):
        amended=once(amended,b'bool sa3SoloStart=false;',probe+b'bool sa3SoloStart=false;')
        amended=once(amended,b'SA3_RegisterSoloSandbox();',b'SA3_RegisterSoloSandbox();TriggerAddEventTimeElapsed(TriggerCreate("TestCooldownProbe"), 39.0, c_timeGame);')
    bts=list(ar.block_table)
    def idx(f):return ar.get_hash_table_entry(f).block_table_index
    at=bytearray(unpacked(*getblock(ar,b'(attributes)')))
    assert at[:8]==u(100)+u(5)
    i=idx(b'SA3Pure.galaxy')
    c,m=digest(amended)
    at[8+4*i:12+4*i]=c
    x=8+4*len(bts)+16*i;at[x:x+16]=m
    tmp=out.with_suffix('.temp')
    patches={idx(n):packed(d) for n,d in [(b'SA3Pure.galaxy',amended),(b'(attributes)',bytes(at))]}
    with tmp.open('xb') as fd:
        ar.file.seek(0)
        fd.write(ar.file.read(32))
        for k,old in enumerate(bts):
            if k in patches:
                block,size,flags=patches[k]
            else:
                ar.file.seek(old.offset)
                block,size,flags=ar.file.read(old.archived_size),old.size,old.flags
            bts[k]=(fd.tell(),len(block),size,flags)
            fd.write(block)
        hpos=fd.tell()
        ar.file.seek(ar.header['hash_table_offset'])
        fd.write(ar.file.read(ar.header['hash_table_entries']*16))
        bpos=fd.tell()
        fd.write(enc(b''.join(struct.pack('<4I',*t) for t in bts),'block'))
        end=fd.tell()
        fd.seek(8);fd.write(u(end));fd.seek(16);fd.write(u(hpos)+u(bpos))
    ar.file.close()
    test=mpyq.MPQArchive(str(tmp))
    assert test.read_file('SA3Pure.galaxy')==amended and unpacked(*getblock(test,b'(attributes)'))==at
    test.file.close()
    tmp.rename(out)
    print(label,mode,teams,flush=True)
    return out
if __name__=='__main__':
    for key in sys.argv[2:]:fixture(work/sys.argv[1],key,int(key[0]),int(key[1]))
