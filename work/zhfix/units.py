"""Display-only Chinese C04-C07 fixes for the CN map.

Apply apply() to GameStrings and apply_xml() to Base.SC2Data\\GameData\\UnitData.xml
in the same build. Numeric fields, effects, unit IDs and gameplay are untouched.
"""
import re

_BOUNTY = 'TerranPBPBounty'
_ARMOR = 'Unit/LifeArmorToolTip/'
_TERRAN = _ARMOR + 'Terran'
# The twelve actual units with KillResource in the shared group.
_PLATFORMS = (
    'PhasePsiBoltMonolith', 'PrismMonolith', 'GasGunPlatformASV', 'StrongHold',
    'DrakkenLaserDrill2', 'PlasmaCannonPlatform', 'PETWeaponsLab',
    'ShadowQuantumMatrix', 'OutpostSpawn', 'AbyssFieldCore', 'PsiBoltMonolith',
    'outPostWeaponDeploy',
)
# These are selection / tutorial objects, without their own KillResource.
_RANDOM = (
    'RandomCommander', 'RandomFlagshipTESTING20x', 'RandomFlagshipOP',
    'RandomFlagshipIMBA', 'RandomSpecialistFlagship', 'RandomCombatFlagship',
    'RandomTankFlagship', 'RandomSupportFlagship', 'RandomArtilleryFlagship',
    'RandomFlagship', 'RandomZergCreature', 'RandomTerranFlagship',
    'RandomProtossFlagship',
)
_MENU = _RANDOM + ('Tutorial',)
# These platform subtitles also pointed at unrelated ship rewards.
_OTHER = {
    'QuantumBoltPylon': 'ProtossVoidArchonBountyProtossVoidArchon2BountyProtossVoidArchonBountyProtossDummyCybrosBeamNodeBounty',
    'QuantumBoltPylonDCMPMS': 'QuantumBoltPylonkillReward',
    'DeepSpaceArrayPlatform': 'TerranMWPABounty',
    'PurifierCommandPlatform': 'ProtossVCPBounty',
    'VoidCannonPlatform': 'ProtossVCPBounty',
}
_RELAY = 'WarpNetworkPlatformNP'
_RELAY_KEYS = {
    'Subtitle': ('Unit/PushPriorityUnitSize/WNP', 'Unit/PushPriorityUnitSize/WNPNP'),
    'LifeArmorTip': (_ARMOR+'ProtossShipPlatingWNP', _ARMOR+'ProtossShipPlatingWNPNP'),
    'ShieldArmorTip': (_ARMOR+'ProtossShipShieldWNP', _ARMOR+'ProtossShipShieldWNPNP'),
}


def _bounty(unit):
    # Preserve mineral / gas color order and live catalog lookup.
    return (f'奖励：<c val="0080FF"><d ref="Unit,{unit},KillResource[Minerals]"/></c>'
            f'/<c val="008000"><d ref="Unit,{unit},KillResource[Vespene]"/></c>')


def _subtitle(unit):
    if unit == 'PlasmaCannonPlatform':
        return _BOUNTY
    if unit in _MENU:
        return 'Unit/Subtitle/' + unit
    return 'Unit/Bounty/' + unit


def _armor(text, unit, prefix):
    # Only display fields appropriate to this particular unit. Do not show
    # energy recovery on the gas turret or a fictitious delay on the prism.
    precision = ' precision="2"' if unit == 'DrakkenLaserDrill2' else ''
    tip = f'生命恢复：<d ref="Unit,{unit},LifeRegenRate"{precision}/>/秒'
    if unit not in _MENU and unit != 'PrismMonolith':
        tip += f'（延迟 <d ref="Unit,{unit},LifeRegenDelay"/> 秒）'
    if unit != 'GasGunPlatformASV':
        tip += f'<n/>能量恢复：<d ref="Unit,{unit},EnergyRegenRate"/>/秒'
    text[prefix + unit] = tip
    text[prefix + 'Shield' + unit] = (
        '无护盾' if unit in _MENU else
        f'护盾变化：<d ref="Unit,{unit},ShieldRegenRate" precision="1"/>/秒'
    )


def apply(text: dict[str, str]) -> None:
    """Update localized text and create the separate keys used by apply_xml."""
    for unit in (*_PLATFORMS, *_OTHER):
        text[_subtitle(unit)] = _bounty(unit)
    for unit in _MENU:
        text[_subtitle(unit)] = '教学演示' if unit == 'Tutorial' else '随机选择'
    for unit in (*_PLATFORMS, *_MENU, 'AutomatedEngineeringPlatform',
                 'GattlingArtilleryPlatformMBS', 'ShadowObelisk',
                 'QuantumBoltPylon', 'QuantumBoltPylonDCMPMS', 'DeepSpaceArrayPlatform'):
        _armor(text, unit, _TERRAN)
    for unit in ('OblivionGate', 'PurifierCommandPlatform'):
        _armor(text, unit, _ARMOR+'Protoss')
    text['ProtossSVCPBounty'] = _bounty('OblivionGate')
    for field, (old, new) in _RELAY_KEYS.items():
        text[new] = text[old].replace('Unit,WarpNetworkPlatform,', 'Unit,WarpNetworkPlatformNP,')
    for unit, stale in (('MobileShipyard', 'MobileShipyardp'), (_RELAY, 'WarpNetworkPlatform')):
        key = 'Unit/Name/' + unit
        text[key] = text[key].replace('Unit,' + stale + ',', 'Unit,' + unit + ',')
    # The first three were English in the CN strings; the drill was missing.
    for unit, name in (
        ('PhasePsiBoltMonolith', '相位灵能闪电水晶塔'),
        ('GasGunPlatformASV', '辐射毒气炮塔'),
        ('outPostWeaponDeploy', '前哨基地武器部署装置'),
        ('DrakkenLaserDrill2', '德拉肯激光钻机'),
        ('PlasmaCannonPlatform', '等离子炮平台'),
    ):
        text['Unit/Name/' + unit] = name


def _links():
    edits = {unit: {'Subtitle': (_OTHER.get(unit, _BOUNTY), _subtitle(unit))}
             for unit in (*_PLATFORMS, *_MENU, *_OTHER)}
    for unit, old in (
        ('DrakkenLaserDrill2', 'TerranOutpostSpawn'),
        ('RandomTerranFlagship', 'TerranRandomProtossFlagship'),
        ('RandomZergCreature', 'TerranRandomProtossFlagship'),
        ('QuantumBoltPylon', 'ProtossShipPlatingVA'),
        ('QuantumBoltPylonDCMPMS', 'ProtossShipPlatingVA'),
    ):
        old_shield = ('ProtossShipShieldVA' if old == 'ProtossShipPlatingVA'
                      else old.replace('Terran', 'TerranShield', 1))
        edits[unit]['LifeArmorTip'] = (_ARMOR + old, _TERRAN + unit)
        edits[unit]['ShieldArmorTip'] = (_ARMOR + old_shield, _TERRAN + 'Shield' + unit)
    edits[_RELAY] = _RELAY_KEYS
    return edits


def apply_xml(xml: bytes) -> bytes:
    """Repoint only existing localized fields. Preserve all other bytes."""
    pending = _links()
    parts = re.split(rb'(?=<CUnit\b)', xml)
    for i, part in enumerate(parts):
        found = re.match(rb'<CUnit\b[^>]*\bid="([^"]+)"', part)
        if not found:
            continue
        unit = found[1].decode('utf-8')
        if unit not in pending:
            continue
        for field, (before, after) in pending.pop(unit).items():
            match = rb'<' + field.encode() + rb'\s+value="([^"]*)"'
            hits = list(re.finditer(match, part))
            if len(hits) != 1 or hits[0][1].decode() not in {before, after}:
                raise ValueError(f'Unexpected {field} key for {unit}')
            start, end = hits[0].span(1)
            part = part[:start] + after.encode() + part[end:]
        parts[i] = part
    if pending:
        raise ValueError('Expected units not found: ' + ', '.join(pending))
    return b''.join(parts)
