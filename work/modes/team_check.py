"""Run the packaged Galaxy team selector offline with mocked SC2 calls.

Usage: python work/modes/team_check.py work/modes/build01
Also accepts a path to a packed .SC2Map. Requires Node and the original
cached map used by work/trace.py for constant folding and alias resolution.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / '.deps'), str(ROOT / 'work')]


def extract(script, name):
    """Read one function, excluding callers, prototypes and other map logic."""
    entry = re.search(r'\b(?:playergroup|bool|string|void)\s+' + name + r'\s*\(', script)
    start = script.index('{', entry.end())
    depth = 0
    for i in range(start, len(script)):
        depth += (script[i] == '{') - (script[i] == '}')
        if not depth:
            return re.sub(r'\s+', ' ', human(simplify(script[entry.start():i + 1])))
    raise ValueError(name)


def translate(fn):
    # These functions use only scalar locals and zero-initialized int arrays.
    head, body = fn.split('{', 1)
    head = re.sub(r'\b(?:playergroup|bool|int|string|void)\s+', '', head)
    body = re.sub(r'int\[(\d+)\](\w+);', r'let \2=Array(\1).fill(0);', body)
    for t, default in [('int', '0'), ('string', '""'), ('bool', 'false'), ('playergroup', 'null')]:
        body = re.sub(r'\b' + t + r'\s+(\w+);', r'let \1=' + default + ';', body)
        body = re.sub(r'\b' + t + r'\s+', 'let ', body)
    body = re.sub(r'=(\w+)/(\w+);', r'=Math.trunc(\1/\2);', body)
    return 'function ' + head + '{' + body


def check_source(script):
    funcs = {k: extract(script, k) for k in (
        'SA3_LobbyValue', 'I1llI1II', 'l1II1l1l', 'll11lI11', 'IIII1l')}
    # Check that both original rating helpers and the entire ordinary team
    # selector (including alliances and empty-group fallback) are intact.
    for name in ('ll11lI11', 'IIII1l', 'lI1II11'):
        assert extract(script, name) == extract(original, name)
    old = extract(original, 'l1II1l1l').replace(
        'GameAttributeGameValue("[bnet:local/0.0/"+IntToString(MmSessionPoolSize)+"]2")',
        'SA3_LobbyValue("2")')
    new = funcs['l1II1l1l']
    prefix = old[:old.index('lIII1I11("SA3Imperial"')]
    suffix = old[old.index('for(buildingID=1;buildingID<=12;buildingID+=1){if(MmHighMemoryThreshold[buildingID])'):]
    assert new.startswith(prefix) and new.endswith(suffix)
    # The only allowed remainder is an inert loop from the first cleanup.
    skipped = new[len(prefix):-len(suffix)].strip()
    if skipped:
        assert skipped.startswith('for(buildingID=1;buildingID<=12;buildingID+=1){ cameraSpeed=false;if(!cameraSpeed){continue;}')
        assert skipped.endswith('PlayerGroupAdd(CryptographicServiceProvider[l1l1III1l],buildingID);}')
    assert not re.search(r'\b(?:PlayerHandle|KickFromGame|PlayerSetState)\s*\(|SA3Imperial|\d+-S2-\d+-\d+', script)
    assert not re.search(r'Bank|extras|SecureChannel|ll11Il1II|PlayerName', ' '.join(funcs.values()))
    assert [simplify(v) for v in re.findall(r'\bObpObjectTypes=([^=][^;]*);', script)] == ['1']
    assert re.findall(r'\bDefaultUnitSpeed\[[^\]]+\]=([^=][^;]*);', script) == ['2500']
    return '\n'.join(map(translate, funcs.values()))


TEST = r'''
"use strict";
function check(ok, label) { if (!ok) throw new Error(label); }
function key(group) { return [...group].sort((a,b) => a-b).join(","); }
function run(lobby, attributes, random, bits, reversed) {
    const humans = new Set([...lobby[1],...lobby[2]].sort((a,b) => a-b));
    const Il11I1ll = Array.from({length: 151}, (_, i) => i);
    const PlayerType = p => humans.has(p) ? Il11I1ll[129] : -1;
    const PlayerStatus = p => humans.has(p) ? Il11I1ll[77] : -1;
    const GameAttributeGameValue = id => attributes[id] || "";
    const GameAttributePlayersForTeam = team => new Set(lobby[team]);
    const PlayerGroupCount = g => g.size, PlayerGroupCopy = g => new Set(g);
    const PlayerGroupEmpty = () => new Set(), PlayerGroupPlayer = (g,n) => [...g][n-1];
    const PlayerGroupAdd = (g,p) => g.add(p), PlayerGroupRemove = (g,p) => g.delete(p);
    const PlayerGroupHasPlayer = (g,p) => g.has(p), AbsI = Math.abs;
    let loop, cursor;
    function PlayerGroupLoopBegin(g) { loop = [...g]; cursor = 0; }
    function PlayerGroupLoopEnd() { loop = null; }
    const PlayerGroupLoopCurrent = () => loop[cursor], PlayerGroupLoopStep = () => cursor++;
    const PlayerGroupLoopDone = () => cursor >= loop.length;
    const allies = [], enemies = new Set();
    function libNtve_gf_SetPlayerGroupAlliance(g,id) { allies.push(key(g)+"-"+id); }
    function libNtve_gf_ClearAlliance(p,q) { enemies.add(p*16+q); }
    let rolls = -1;
    function RandomInt(lo,hi) {
        check(lo===1 && hi===2, "unexpected random range");
        // The first draw initializes an unused preset variable. Enumerate
        // every possible sequence of the subsequent per-player coin flips.
        return 1 + ((bits >>> rolls++) & 1);
    }
    let KiCompleteEffectiveRangeChange=false, KiOpFetchNextByte=false, IoFileSystemTypes=false;
    const fresh = () => Array(16).fill(0);
    const DefaultUnitSpeed=fresh(), MmSystemLockPagesCount=fresh(), DefaultResourceGatherRate=fresh();
    const KeyGenerator=fresh(), MmHighMemoryThreshold=fresh(), CryptographicServiceProvider=[];
    let MmWsleHash=false, ObpObjectTypes=1;
    /*GALAXY*/
    I1llI1II();
    const groups = [];
    for (const team of (reversed ? [2,1] : [1,2])) groups[team] = l1II1l1l(team);
    check(rolls === 1+(random ? humans.size : 0), "unexpected number of draws");
    check(allies.length === (random ? 12 : 0), "unexpected alliance updates");
    const expected = [null,[],[]];
    let n = 0;
    for (const p of humans) {
        let t = 1+((bits >>> n++) & 1);
        if (expected[t].length === lobby[t].length) t=3-t;
        expected[t].push(p);
        check(DefaultUnitSpeed[p]===2500 && !MmHighMemoryThreshold[p], "preset/rating");
        check(groups[1].has(p)!==groups[2].has(p), "missing or duplicated participant");
        check(Boolean(KeyGenerator[p])===groups[2].has(p), "wrong team marker");
        for (const q of humans) {
            check(enemies.has(p*16+q)===(random && groups[1].has(p)!==groups[1].has(q)), "enemy pair");
        }
    }
    for (const t of [1,2]) {
        const result = key(groups[t]);
        check(groups[t].size===lobby[t].length, "wrong roster size");
        check(result===key(random ? expected[t] : lobby[t]), "wrong team");
        check(key(l1II1l1l(t))===result, "unstable team query");
        if (random) for (const flag of [130,68,69,82,114,100])
            check(allies.includes(result+"-"+flag), "missing ally flag");
    }
    return key(groups[1]);
}
const results = [];
const slots = [1,12,4,9,7,6,10,3,5,8,11,2];
for (const [a,b,total] of [[3,3,20],[4,4,70],[5,5,252],[6,6,924],[3,5,56],[5,4,126]]) {
    const N = a+b;
    const layouts = [Array.from({length:N},(_,n)=>n+1), slots];
    for (const seats of layouts) {
        const lobby=[null,seats.slice(0,a),seats.slice(a,N)];
        const unique = new Set();
        for (let bits=0;bits<1<<N;bits++) {
            const id = (bits & 1) ? "2" : "[bnet:local/0.0/189981]2";
            unique.add(run(lobby,{[id]:variants[0]},true,bits,bits & 2));
            run(lobby,{[id]:variants[1]},false,bits,bits & 2);
        }
        check(unique.size===total,"unreachable team combination");
        run(lobby,{},true,0,false);
        run(lobby,{"2":"9999"},true,0,true);
    }
    results.push({lobby:a+"v"+b,layouts:layouts.length,perVariant:layouts.length*(1<<N),distinctTeam1PerLayout:total});
}
JSON.stringify({results,variantRuns:results.reduce((s,r)=>s+r.perVariant*2,0),fallbackRuns:results.length*4})
'''

if __name__ == '__main__':
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'work/modes/build01'
    if target.is_dir():
        target, = target.glob('*.SC2Map')
    os.chdir(ROOT)
    from trace import human, simplify, x as original, mpyq
    ar = mpyq.MPQArchive(str(target))
    try:
        raw = ar.read_file('SA3Pure.galaxy')
        attr = ET.fromstring(ar.read_file('Attributes'))
    finally:
        ar.file.close()
    variants = [v.find('Attribute[@Id="2"]/Default/Value').get('Id').zfill(4) for v in attr.findall('Variant')]
    assert variants == ['0002', '0001']
    node = shutil.which('node') or str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
    code = TEST.replace('/*GALAXY*/', check_source(raw.decode('utf-8-sig')))
    runner = '''const vm=require('node:vm'), fs=require('node:fs');
const context=vm.createContext({variants:JSON.parse(process.argv[1])},{codeGeneration:{strings:false,wasm:false}});
console.log(vm.runInContext(fs.readFileSync(0,'utf8'),context,{timeout:30000}));'''
    result = subprocess.run([node, '-e', runner, json.dumps(variants)], input=code, text=True,
                            stdout=subprocess.PIPE, check=True, timeout=35)
    print(json.dumps(dict(scriptSha256=hashlib.sha256(raw).hexdigest(), **json.loads(result.stdout)), indent=2))
