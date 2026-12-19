"""Split the pure and 2027 maps against the same art mod, or rebuild just one.
Requires Python 3.11+ and mpyq 0.2.5. Do not run with -O.
"""
import argparse
import hashlib
import json
import re
import struct
import tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
from sa3_mpq import mpyq, pack, u, unpacked

NAME='星系舰队III 2027'
PURE='星系舰队III纯净版'
# Stay compatible with the first 2027 split. This file only contains media and mod metadata.
MOD_TITLE=NAME+' 资源包'
MOD_FILE='SA3_2027_Assets.SC2Mod'
LOCAL='file:Mods/'+MOD_FILE
GAME_TEXT=br'zhCN.SC2Data\LocalizedData\GameStrings.txt'
MUTABLE={b'DocumentInfo',b'DocumentHeader'}
VERSIONS=[b'DocumentInfo.version',b'GameData.version',b'GameText.version']
MOD_META={*MUTABLE,*VERSIONS,GAME_TEXT,b'ComponentList.SC2Components'}
EXT=(b'.dds',b'.m3',b'.wav',b'.ogg',b'.tga',b'.png',b'.mp3',b'.dd')
PINNED=[b'Attributes',b'MapInfo',b'BankList.xml',b'Triggers',b'SA3Pure.galaxy',b'MapScript.galaxy',
        b'ComponentList.SC2Components',GAME_TEXT,b'PreloadAssetDB.txt']
XML='<?xml version="1.0" encoding="utf-8"?>\r\n'

def xml(tag):
    ET.indent(tag,space='    ')
    return (XML+ET.tostring(tag,encoding='unicode').replace('\n','\r\n')+'\r\n').encode()

def parts(head):
    assert head[:4]==b'H2CS' and struct.unpack_from('<I',head,4)[0]==8
    n=struct.unpack_from('<I',head,44)[0]
    assert n<=64
    fields=head[48:].split(b'\0',n)
    return [x.decode() for x in fields[:-1]],fields[-1]

def doc(ar):
    head=ar.read_file('DocumentHeader')
    body=ET.fromstring(ar.read_file('DocumentInfo'))
    deps,tail=parts(head)
    assert [v.text for v in body.findall('Dependencies/Value')]==deps
    return head,body,deps,tail

def declared(head,body,deps,tail):
    dep=body.find('Dependencies')
    if dep is not None:body.remove(dep)
    if deps:
        dep=ET.SubElement(body,'Dependencies')
        for item in deps:ET.SubElement(dep,'Value').text=item
    header=head[:44]+u(len(deps))+b''.join(s.encode()+b'\0' for s in deps)+tail
    return {b'DocumentInfo':xml(body),b'DocumentHeader':header}

def mod_info(a):
    def sized(value):
        data=value.encode()
        return struct.pack('<H',len(data))+data
    texts={'DocInfo/Name':MOD_TITLE,'DocInfo/DescShort':'星系舰队III 2027 美术与音效依赖',
           'DocInfo/DescLong':'供星系舰队III 2027 引用的模型、材质、贴图和音效。请从游戏大厅进入主地图。'}
    tail=u(len(texts))+b''.join(sized(k)+b'NChz'+sized(v) for k,v in texts.items())
    head=a.read_file('DocumentHeader')
    # Dependent mod with no terrain, extension flag, source-map identifiers or dependencies.
    fingerprint=hashlib.sha256(MOD_FILE.encode()).digest()[:4]
    header=head[:24]+u(2)+fingerprint*2+u(0)+u(0)
    body=ET.fromstring('<DocInfo><ModType><Value>Interface</Value></ModType></DocInfo>')
    files=declared(header,body,[],tail)
    manifest=ET.fromstring('<Components><DataComponent Type="gada">GameData</DataComponent>'
        '<DataComponent Type="text" Locale="zhCN">GameText</DataComponent>'
        '<DataComponent Type="info">DocumentInfo</DataComponent></Components>')
    files[b'ComponentList.SC2Components']=xml(manifest)
    files[GAME_TEXT]=b'\xef\xbb\xbf'+''.join(f'{k}={v}\r\n' for k,v in texts.items()).encode()
    for f in VERSIONS:
        version=a.read_file(f)
        assert len(version)==44
        files[f]=version[:32]+u(1)+version[36:]
    assert set(files)==MOD_META
    return files

def assets(a):
    # Keep all loading screens, lobby/header art, localizations, UI and metadata in the map.
    ui=b'\n'.join(a.read_file(f).lower() for f in ('DocumentHeader','DocumentInfo','MapInfo','Attributes'))
    out=set()
    for name in a.files:
        p=name.lower()
        if not p.endswith(EXT) or b'.sc2assets\\' in p or b'.sc2data\\' in p:continue
        if p.startswith(b'loadding screens\\') or p in ui:continue
        if p in (br'assets\textures\stararmadaiimapicon.dds',b'stararmadaiiloadscreen1.dds',
                 b'stararmada_text_verz7.dds',b'battlecruiser_fleet mini.tga'):continue
        out.add(name)
    return out

def hashes(a,items):
    assert a.header['sector_size_shift']==5
    indices={(h.hash_a,h.hash_b):h.block_table_index for h in a.hash_table if h.block_table_index<0xfffffffe}
    out={}
    for f in items:
        b=a.block_table[indices[a._hash(f,'HASH_A'),a._hash(f,'HASH_B')]]
        a.file.seek(b.offset)
        data=unpacked(a.file.read(b.archived_size),b.size,b.flags)
        out[f]=hashlib.sha256(data).hexdigest()
    return out

def file_hash(path):
    with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()

def edition(ar):
    head,body,deps,tail=doc(ar)
    text=ar.read_file(GAME_TEXT).decode('utf-8-sig').splitlines()
    names=[s.split('=',1)[1] for s in text if s.startswith('DocInfo/Name=')]
    assert len(names)==1 and names[0] in (NAME,PURE) and names[0].encode() in tail, names
    name=names[0]
    banks=ET.fromstring(ar.read_file('BankList.xml'))
    groups={'SA3FairLocal'} if name==PURE else {'SA32027Local','SA32027Relay','SA32027Live','SA32027Policy'}
    assert {(entry.get('Name'),entry.get('Player')) for entry in banks}=={
        (group,str(slot)) for group in groups for slot in range(1,13)}
    assert len(banks)==len(groups)*12
    return name

def build(source,folder,existing=None,online=None):
    if not __debug__:raise RuntimeError('Run Python without -O')
    src=mpyq.MPQArchive(str(source))
    head,body,deps,tail=doc(src)
    name=edition(src)
    assert len(deps)==2 and all('/0.0/999,file:' in d for d in deps)
    assert set(PINNED)<=set(src.files)
    assert len(src.files)==len(set(f.lower() for f in src.files))
    eligible=assets(src)
    dep=LOCAL
    if online:
        # Copy an editor-confirmed Battle.net reference, never synthesize a remote ID.
        ref=mpyq.MPQArchive(str(online))
        _,_,refs,_=doc(ref)
        bnet=[x.split(',file:')[0] for x in refs if x.startswith('bnet:'+MOD_TITLE+'/')]
        assert len(bnet)==1 and re.fullmatch(r'bnet:'+re.escape(MOD_TITLE)+r'/\d+\.\d+/[1-9]\d*',bnet[0])
        dep=bnet[0]
        ref.file.close()
    changed=declared(head,body,[*deps,dep],tail)
    out=folder/'Maps'/(name+'.SC2Map')
    out.parent.mkdir(parents=True, exist_ok=True)
    if existing:
        # Never replace a published resource in place. Changed/new resources stay in the map.
        mod=existing
        assert mod.name==MOD_FILE
        base=mpyq.MPQArchive(str(mod))
        old=set(base.files)-MOD_META
        assert old<=set(src.files), 'Removed resource in frozen dependency. Review the changes and rebuild both packages.'
        frozen=hashes(base,old)
        src_hash=hashes(src,old&eligible)
        moved={f for f in old&eligible if frozen[f]==src_hash[f]}
        base.file.close()
    else:
        assert online is None, 'Use --reuse with an online reference'
        mod=folder/'Mods'/MOD_FILE
        mod.parent.mkdir()
        moved=eligible
        assert len(moved)>1500
        pack(source,mod,moved,mod_info(src))
    keep=set(src.files)-moved
    assert not set(PINNED)&moved and not MOD_META&moved
    pack(source,out,keep,changed)
    a=mpyq.MPQArchive(str(out))
    b=mpyq.MPQArchive(str(mod))
    assert doc(a)[2]==deps+[dep] and doc(a)[3]==tail and edition(a)==name
    mh,md,mds,mt=doc(b)
    assert mh[24:28]==u(2) and not mds and MOD_TITLE.encode() in mt
    assert md.find('Flags') is None
    assert set(a.files)==keep and set(b.files)&keep<=MOD_META|(eligible-moved)
    assert set(b.files)-MOD_META<=eligible|keep
    assert not any(f for f in set(b.files)-MOD_META if not f.lower().endswith(EXT))
    assert set(src.files)==set(a.files)|(set(b.files)-MOD_META)
    # Verify every resulting path through map-first lookup, including duplicate overrides.
    expected=hashes(src,set(src.files)-MUTABLE)
    actual=hashes(b,moved)
    actual.update(hashes(a,keep-MUTABLE))
    assert expected==actual
    assert all(a.read_file(f)==src.read_file(f) for f in PINNED)
    for f in (b'BankList.xml',b'Triggers',b'ComponentList.SC2Components'):
        ET.fromstring(a.read_file(f))
    result={'source_sha256':file_hash(source),'source_bytes':source.stat().st_size,
        'main_sha256':file_hash(out),'main_bytes':out.stat().st_size,
        'dependency_sha256':file_hash(mod),'dependency_bytes':mod.stat().st_size,
        'references':deps+[dep],'mod_title':MOD_TITLE,'map_paths':len(keep),
        'inherited_paths':len(moved),'verified_unchanged':len(expected),
        'map_only_changes':['DocumentInfo','DocumentHeader'],
        'model_count':sum(f.lower().endswith(b'.m3') for f in moved),
        'texture_count':sum(f.lower().endswith(b'.dds') for f in moved),
        'audio_count':sum(f.lower().endswith((b'.wav',b'.ogg',b'.mp3')) for f in moved)}
    (folder/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
    print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
    for ar in (src,a,b):ar.file.close()
    return result

def release(source,folder,pure=None,existing=None,online=None):
    if not __debug__:raise RuntimeError('Run Python without -O')
    if folder.exists():raise FileExistsError(folder)
    folder.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
        stage=Path(temp)/'release'
        first=build(source,stage,existing,online)
        if pure:
            assert not online, 'Link each main map separately after publishing the mod'
            assert (stage/'Maps'/(NAME+'.SC2Map')).is_file()
            mod=existing or stage/'Mods'/MOD_FILE
            second=build(pure,stage,mod)
            assert (stage/'Maps'/(PURE+'.SC2Map')).is_file()
            assert first['dependency_sha256']==second['dependency_sha256']
        stage.rename(folder)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,help='Full 2027 tactical or pure map')
    parser.add_argument('folder',type=Path,help='New output directory')
    parser.add_argument('--pure',type=Path,help='Also include a full pure edition alongside 2027')
    parser.add_argument('--reuse',type=Path,help='Previously built local SA3_2027_Assets.SC2Mod')
    parser.add_argument('--online-from',type=Path,help='Read the published mod reference from a map linked in the editor')
    args=parser.parse_args()
    release(args.source,args.folder,args.pure,args.reuse,args.online_from)
