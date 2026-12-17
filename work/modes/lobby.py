"""Recreate the editor's Attributes component for Star Armada III.

changes(ar) is read-only. Its return value can be merged into the MPQ writer's
overrides, preserving the Galaxy, maps, translations, assets and dependencies.
Both source variants use the same lobby definitions. Custom Attribute links
omit Namespace, as the editor uses the current document's namespace.
"""
from __future__ import annotations

import struct
import xml.etree.ElementTree as ET

ORIGINAL_HEADER = '8221ec623b1105c22712308676cba693f479c64b7498b35c4ad52b279d51d439'
ORIGINAL_LOCALE = '996e96e4a99b8e277e39ec568d29b42e2b9d72194a2b8a8c46599ca9c4064671'
PUBLISHED_HEADER = '23f3234290e54b80f2da8eb280378b6c2ab82eeda39233241403e67b2fc92f47'
ORIGINAL_NAMESPACE = 178849
PUBLISHED_NAMESPACE = 189981
CORE = 999
MODE_LABELS = ('正常模式', '死亡比赛', '沙盒模式', '攻城模式', '统治模式')
TEAM_LABELS = ('禁用', '启用')
VARIANT_LABELS = ('随机分队', '自由车队')
RANDOM_HIDDEN = (3006, 3000, 4000, 3010, 3015, 3004, 3003, 3001,
                 *range(3134, 3144), *range(3198, 3208), *range(3166, 3176),
                 *range(3102, 3112), 3002)
PARTY_HIDDEN = (3006,)
# Native attribute values are unsigned big-endian FourCCs, unlike custom
# values which use the numeric portion of '0001', '0002' etc. directly.
NO, YES, TWO_TEAMS = (int.from_bytes(c, 'big') for c in (b'no', b'yes', b't2'))
VARIANTS = (
    (RANDOM_HIDDEN, ((CORE, 2000, TWO_TEAMS, False),
                     (CORE, 1001, NO, False), (None, 2, 2, True))),
    (PARTY_HIDDEN, ((CORE, 1001, NO, False), (CORE, 2000, TWO_TEAMS, False),
                    (None, 2, 1, True), (CORE, 3010, YES, True))),
)


def _field(node, key, value):
    ET.SubElement(node, key, Value=str(value))


def _global_default(node, value_id, locked=False):
    item = ET.SubElement(node, 'Default')
    ET.SubElement(item, 'Slot', Id='Global')
    ET.SubElement(item, 'Value', Id=str(value_id))
    if locked:
        ET.SubElement(item, 'Locked')


def _serialize(node):
    ET.indent(node, space='    ')
    body = ET.tostring(node, encoding='unicode').replace(' />', '/>')
    text = '<?xml version="1.0" encoding="utf-8"?>\n' + body
    return text.replace('\n', '\r\n').encode('utf-8')


def attributes():
    root = ET.Element('Attributes')
    for aid, labels in enumerate((MODE_LABELS, TEAM_LABELS), 1):
        key = f'Attribute{aid:03d}'
        entry = ET.SubElement(root, 'Attribute')
        for field, value in [('Id', aid), ('Type', 'Global'), ('Name', key + '/Name'),
                             ('Availability', 'All'), ('Visibility', 'All'),
                             ('Access', 'Host')]:
            _field(entry, field, value)
        # Map header options bit 0x02. No forced lock on the gameplay mode.
        ET.SubElement(entry, 'PublicLocked')
        for vid in range(1, len(labels) + 1):
            item = ET.SubElement(entry, 'Value')
            _field(item, 'Id', vid)
            _field(item, 'Name', f'{key}/Value{vid:03d}/Name')
        _global_default(entry, 1)

    # Disable automatic variants. The original defaultVariantIndex is 0.
    _field(root, 'DefaultVariants', 0)
    for vid, (hidden, defaults) in enumerate(VARIANTS, 1):
        variant = ET.SubElement(root, 'Variant')
        key = f'Variant{vid:03d}'
        for field, value in [('Id', vid), ('CategoryId', 1), ('ModeId', 1),
                             ('ModeName', key + '/ModeName'), ('ModeDesc', key + '/ModeDesc'),
                             ('MaxTeamSize', 12)]:
            _field(variant, field, value)
        for aid in hidden:
            ET.SubElement(variant, 'AttributeHidden', Namespace='999', Id=str(aid))
        for namespace, aid, value, locked in defaults:
            fields = {} if namespace is None else {'Namespace': str(namespace)}
            entry = ET.SubElement(variant, 'Attribute', **fields, Id=str(aid))
            _global_default(entry, value, locked)
        # 999/500 in both headers consists exclusively of default Open slots.
        # Absence of per-slot overrides leaves the editor's MapInfo in control.
    return _serialize(root)


def _manifest(data):
    root = ET.fromstring(data)
    if root.tag != 'Components' or root.find('Optimized') is not None:
        raise ValueError('An editable map with a ComponentList is required')
    matches = [n for n in root if n.get('Type') == 'attr']
    if matches:
        if len(matches) != 1 or matches[0].text != 'Attributes':
            raise ValueError('Conflicting attribute component in map')
        return data
    end = b'</Components>'
    assert data.count(end) == 1
    nl = b'\r\n' if b'\r\n' in data else b'\n'
    return data.replace(end, b'    <DataComponent Type="attr">Attributes</DataComponent>' + nl + end)


def _version(ar):
    version = ar.read_file('Triggers.version') or ar.read_file('DocumentInfo.version')
    if len(version) != 44 or version[:4] != b'cdes':
        raise ValueError('Unsupported component version layout')
    # Component type is stored backwards. Keep the source build and save
    # timestamp, with the initial revision used by the editor for attr.
    return version[:4] + b'rtta' + version[8:32] + struct.pack('<I', 1) + version[36:]


def _check_labels(ar, manifest):
    required = {'Attribute001/Name': '游戏模式', 'Attribute002/Name': '随机分队'}
    for aid, labels in enumerate((MODE_LABELS, TEAM_LABELS), 1):
        required.update({f'Attribute{aid:03d}/Value{i:03d}/Name': label
                         for i, label in enumerate(labels, 1)})
    required.update({f'Variant{i:03d}/ModeName': label
                     for i, label in enumerate(VARIANT_LABELS, 1)})
    locales = [n.get('Locale') for n in ET.fromstring(manifest) if n.get('Type') == 'text']
    if 'zhCN' not in locales:
        raise ValueError('Missing zhCN text component')
    for locale in locales:
        fn = locale + r'.SC2Data\LocalizedData\GameStrings.txt'
        raw = ar.read_file(fn)
        if not raw:
            raise ValueError('Missing localized text file ' + fn)
        labels = dict(line.split('=', 1) for line in raw.decode('utf-8-sig').splitlines()
                      if '=' in line and line.startswith(('Attribute', 'Variant')))
        for key, value in required.items():
            if key not in labels or (locale == 'zhCN' and labels[key] != value):
                raise ValueError(f'{locale}: invalid lobby label {key}')
        for key in ('Variant001/ModeDesc', 'Variant002/ModeDesc'):
            if not labels.get(key):
                raise ValueError(f'{locale}: missing lobby description {key}')


def changes(ar):
    """Return only the three attribute-related MPQ entries, with bytes keys."""
    name = b'ComponentList.SC2Components'
    manifest = _manifest(ar.read_file(name))
    _check_labels(ar, manifest)
    return {name: manifest, b'Attributes': attributes(), b'Attributes.version': _version(ar)}
