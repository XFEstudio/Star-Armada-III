"""Ballot repairs to the live and legacy upgrade records, without a full XML re-save.

The 1.0 CN text/stat build contains two additive triples for the same BlackOpsRaven.
An isolated one-level test in DTrialA (loop 656) observed +1500/+30/+2. Preserve
the first triple and every other unit, including BlackOpsRavenHoloDecoy.
"""
import re
from xml.etree import ElementTree as ET

FIXED = ['B01', 'B02', 'B03', 'B04', 'B07', 'B08', 'D05']
PATH = br'Base.SC2Data\GameData\UpgradeData.xml'
_RAVEN = 'TerranBOPAbilityCloakSystemOptimisation'
_TRIPLE = (
    ('Unit,BlackOpsRaven,ShieldRegenRate', '15.000000'),
    ('Unit,BlackOpsRaven,ShieldsMax', '750'),
    ('Unit,BlackOpsRaven,ShieldArmor', '1'),
)

# Upgrade IDs and field/value pairs are deliberately narrow. In particular,
# do not use a global typo correction across all upgrades or unrelated units.
_RULES = (
    ('B01', ('ZergALLLinearUpgrade9',), 'Unit',
     'InfestedMoblieShipyard', 'InfestedMobileShipyard', (('EnergyRegenRate','0.625000'),)),
    ('B02', ('ProtossALLLinearUpgrade8',), 'Unit',
     'ServitorSpawnn', 'ServitorSpawn', (('ShieldsMax','45'),)),
    ('B03', ('ProtossALLLinearUpgrade6','ProtossPUPArmorUpgrade'), 'Unit',
     'PurifierSupprotDrone', 'PurifierSupportDrone',
     (('LifeArmorLevel','1'), ('LifeMax','50'), ('LifeStart','50'))),
    ('B04', ('TerranALLExponentialUpgrade3','TerranPRRangeUP'), 'Weapon',
     'LaunchPirateWraithHC1A', 'LaunchPriateWraithHC1A', (('Range','4'),)),
    ('B07', ('ProtossALLExponetionalUpgrade3','ProtossTERangeUpgrade'), 'Weapon',
     'DummyCollapseTYP', 'DummCollapseTYP', (('Range[0]','5'),)),
    ('B08', ('ProtossALLExponetionalUpgrade3','ProtossNaraRangeUpgrade'), 'Weapon',
     'AntiMaterMissilesReape', 'AntiMaterMissilesReaper', (('Range','0.25'),)),
)


def _effect(ref, value):
    return ('        <EffectArray Reference="'+ref+'" Value="'+value+'"/>\r\n').encode('ascii')


def apply(ar) -> dict[bytes, bytes]:
    raw = ar.read_file(PATH)
    if not raw:
        raise ValueError('Missing UpgradeData.xml')
    nodes = {node.get('id'):node for node in ET.fromstring(raw) if node.tag=='CUpgrade'}
    changes = {}
    for issue, upgrades, kind, wrong, target, fields in _RULES:
        for key in upgrades:
            for field, value in fields:
                src = f'{kind},{wrong},{field}'
                # Weapon.Range is a scalar. CollapseTYP.Range[0] is the *ability*.
                dst = f'{kind},{target},' + ('Range' if issue=='B07' else field)
                changes.setdefault(key,[]).append((src,dst,value))
    if len(nodes)<len(changes) or not set(changes).issubset(nodes) or _RAVEN not in nodes:
        raise ValueError('Unexpected upgrade catalog')
    seen = set()

    def edit(m):
        key = m[1].decode('utf-8')
        block = m[0]
        if key not in changes and key != _RAVEN:
            return block
        if key in seen:
            raise ValueError(f'Duplicate upgrade {key}')
        seen.add(key)
        if key == _RAVEN:
            triple = b''.join(_effect(ref,val) for ref,val in _TRIPLE)
            if block.count(triple) != 2:
                raise ValueError('Raven double bonus not found')
            start = block.rindex(triple)
            block = block[:start]+block[start+len(triple):]
            if any(block.count(_effect(ref,val)) != 1 for ref,val in _TRIPLE):
                raise ValueError('Unexpected Raven effects')
        else:
            for src,dst,value in changes[key]:
                old = _effect(src,value)
                new = _effect(dst,value)
                if block.count(old)!=1 or b'Reference="'+dst.encode()+b'"' in block:
                    raise ValueError(f'Unexpected source/target {key}: {src} -> {dst}')
                block = block.replace(old,new,1)
        return block

    result = re.sub(br'<CUpgrade id="([^"]+)"[^>]*(?<!/)>.*?</CUpgrade>', edit, raw, flags=re.S)
    if seen!=set(changes)|{_RAVEN}:
        raise ValueError(f'Unmatched upgrades: {(set(changes)|{_RAVEN})-seen}')
    ET.fromstring(result)
    return {PATH: result}
