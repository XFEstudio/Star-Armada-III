"""Read-only comparison of the lobby editor XML with the original CN header.

Run with no arguments for a dry-run on the two source maps, or supply a path
to an already repacked map to verify what is actually inside its archive.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / '.deps'), str(ROOT / 'work')]
import mpyq
from modes import lobby


CACHE = Path(os.environ['ProgramData']) / 'Blizzard Entertainment/Battle.net/Cache'
CORE = '4b8cf207c581d35b50ecd92e5cff24593e8a23bd1d680e323d8c5c492c749c01'
TEAMS = '1ca15c186bb133563d5c8c48758f1d6801d19f420603a9a562ddd1be38dc7c68'


def cached(name, ext='s2mh'):
    data = (CACHE / name[:2] / name[2:4] / (name + '.' + ext)).read_bytes()
    assert hashlib.sha256(data).hexdigest() == name
    return data


def header(name):
    """Unpack a versioned s2mh container without using the publisher."""
    import io
    f = io.BytesIO(cached(name))

    def byte():
        return f.read(1)[0]

    def number():
        b = byte()
        neg = b & 1
        value = (b >> 1) & 63
        bits = 6
        while b & 128:
            b = byte()
            value |= (b & 127) << bits
            bits += 7
            assert bits < 85
        return -value if neg else value

    def parse():
        tag = byte()
        if tag == 0:
            return [parse() for _ in range(number())]
        if tag == 1:
            return f.read((number() + 7) // 8)
        if tag == 2:
            return f.read(number())
        if tag == 3:
            return (number(), parse())
        if tag == 4:
            return parse() if byte() else None
        if tag == 5:
            return {number(): parse() for _ in range(number())}
        if tag in (6, 7, 8):
            return f.read({6: 1, 7: 4, 8: 8}[tag])
        if tag == 9:
            return number()
        raise ValueError(tag)

    return parse()[0]


def verify(path, dry_run=False):
    source = header(lobby.ORIGINAL_HEADER)
    new = header(lobby.PUBLISHED_HEADER)
    assert (source[0][0], source[3]) == (759, lobby.ORIGINAL_NAMESPACE)
    assert (new[0][0], new[3]) == (15903, lobby.PUBLISHED_NAMESPACE)
    assert source[12] == 0
    assert any(item[8:].hex() == lobby.ORIGINAL_LOCALE
               for row in source[8] if row[0] == b'zhCN' for item in row[1])
    localized = {int(e.get('id')): e.text
                 for e in ET.fromstring(cached(lobby.ORIGINAL_LOCALE, 's2ml'))}
    ar = mpyq.MPQArchive(str(path), listfile=False)
    try:
        updates = lobby.changes(ar) if dry_run else {}
        def content(key):
            return updates[key] if key in updates else ar.read_file(key)
        raw = content(b'Attributes')
        tree = ET.fromstring(raw)
        ver = content(b'Attributes.version')
        assert len(ver) == 44 and ver[:8] == b'cdesrtta'
        manifest = content(b'ComponentList.SC2Components')
        assert ET.fromstring(manifest).find('DataComponent[@Type="attr"]').text == 'Attributes'
        lobby._check_labels(ar, manifest)
        text = ar.read_file(r'zhCN.SC2Data\LocalizedData\GameStrings.txt')
        labels = dict(line.split('=', 1) for line in text.decode('utf-8-sig').splitlines()
                      if '=' in line and line.startswith(('Attribute', 'Variant')))
    finally:
        ar.file.close()

    def field(node, key):
        return node.find(key).attrib['Value']

    def link(attr):
        return (attr[0], attr[1])

    assert field(tree, 'DefaultVariants') == '0'
    custom = [a for a in source[5] if a[0][0] == source[3]]
    assert len(custom) == len(tree.findall('Attribute')) == 2
    native = {link(a[0]): a for h in (header(CORE), header(TEAMS)) for a in h[5]}
    attr_defs = {link(a[0]): a for a in custom}
    all_defs = {**native, **attr_defs}
    labels_checked = []
    for definition, node in zip(custom, tree.findall('Attribute')):
        assert int(field(node, 'Id')) == definition[0][1]
        assert field(node, 'Type') == 'Global' and definition[8][0] == 0
        assert (field(node, 'Availability'), field(node, 'Visibility'), field(node, 'Access')) == ('All', 'All', 'Host')
        assert tuple(definition[index] for index in (4, 5, 6, 7)) == (0, 3, 2, 2)
        assert node.find('PublicLocked') is not None
        assert labels[field(node, 'Name')] == localized[definition[2][0][2]]
        assert len(node.findall('Value')) == len(definition[1])
        for choice, entry in zip(definition[1], node.findall('Value')):
            assert f"{int(field(entry, 'Id')):04d}".encode() == choice[0]
            assert labels[field(entry, 'Name')] == localized[choice[1][0][2]]
            labels_checked.append(labels[field(entry, 'Name')])
        assert node.find('Default/Slot').get('Id') == 'Global'
        assert int(node.find('Default/Value').get('Id')) == int(definition[1][definition[8][1][0]][0])

    variants = []
    assert len(tree.findall('Variant')) == len(source[13]) == 2
    for index, (v, node) in enumerate(zip(source[13], tree.findall('Variant')), 1):
        assert int(field(node, 'Id')) == index
        assert (int(field(node, 'CategoryId')), int(field(node, 'ModeId'))) == link(v[0])
        assert labels[field(node, 'ModeName')] == localized[v[2][2]]
        assert labels[field(node, 'ModeDesc')] == localized[v[4][2]]
        assert int(field(node, 'MaxTeamSize')) == v[8]
        hidden = [(int(d.get('Namespace')), int(d.get('Id'))) for d in node.findall('AttributeHidden')]
        assert hidden == [link(rec[0]) for rec in v[9] if rec[1] == b'\x01']
        locked = [link(rec[0]) for rec in v[7]]
        expected = {}
        for default in v[6]:
            ref = link(default[0])
            if ref == (999, 500):
                # All slots match the editor's existing auto-generated defaults.
                assert default == next(d for d in new[13][0][6] if link(d[0]) == ref)
                assert all(native[ref][1][slot[0]][0] == b'Open' for slot in default[1][1])
                continue
            assert default[1][0] == 0
            value = all_defs[ref][1][default[1][1][0]][0]
            expected[ref] = (int.from_bytes(value, 'big') if ref[0] == 999 else int(value), ref in locked)
        actual = {}
        for entry in node.findall('Attribute'):
            ref = (int(entry.get('Namespace', source[3])), int(entry.get('Id')))
            assert entry.find('Default/Slot').get('Id') == 'Global'
            actual[ref] = (int(entry.find('Default/Value').get('Id')),
                           entry.find('Default/Locked') is not None)
        assert actual == expected
        variants.append(dict(name=localized[v[2][2]], hidden=len(hidden),
                             random_team=actual[(source[3], 2)][0] == 2))
    return dict(source=str(path), dry_run=dry_run, values=labels_checked, variants=variants,
                attributes_sha256=hashlib.sha256(raw).hexdigest())


if __name__ == '__main__':
    if sys.argv[1:]:
        results = [verify(Path(name)) for name in sys.argv[1:]]
    else:
        name = '星系舰队III纯净版.SC2Map'
        results = [verify(base / name, dry_run=True) for base in (ROOT, ROOT / '国服发布源文件')]
    print(json.dumps(results, ensure_ascii=False, indent=2))
