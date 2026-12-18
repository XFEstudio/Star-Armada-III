"""Repair Moebius' existing prototype. The dock module owns the vote and orders."""
from xml.etree import ElementTree as ET

from fleet.cards import patch_table
from fleet.hulls import block, get, gs, path


HULL = 'PrototypeBattleship'
FLAK = tuple('PrototypeFlakBattery' + str(i) for i in range(20, 26))


def _ship(unit):
    menu = unit.find("CardLayouts[@CardId='0002']")
    assert menu.find("LayoutButtons[@AbilCmd='TerranLove,Execute']") is not None
    assert unit.find("AbilArray[@Link='TerranLove']") is None
    # Same seasonal requirement as all other Terran ships.
    ET.SubElement(unit, 'AbilArray', Link='TerranLove')
    first, duplicate = menu.findall("LayoutButtons[@Type='CancelSubmenu']")
    assert first.attrib == duplicate.attrib
    menu.remove(duplicate)
    _, extra = unit.findall("BehaviorArray[@Link='FlagshipVision']")
    unit.remove(extra)
    assert unit.find("BehaviorArray[@Link='SpawnVision']") is not None
    for card in unit.findall("CardLayouts")[1:]:
        assert len(card.findall("LayoutButtons[@Type='CancelSubmenu']")) == 1
    resource = unit.find("CardLayouts[@CardId='0008']")
    assert {b.get('AbilCmd') for b in resource if b.get('AbilCmd')} == {
        f'TrainResourceManagementAndJettisonNeutral,Train{i}' for i in range(1, 11)}
    # Retain the editor's non-sequential icon mapping for the first decal page.
    assert unit.find(".//LayoutButtons[@Face='Decal12']").get('AbilCmd') == 'DecalUpgrades,Research12'
    assert {b.get('AbilCmd') for b in unit.iter('LayoutButtons')
            if b.get('AbilCmd', '').startswith('DecalUpgrades,')} == {
                f'DecalUpgrades,Research{i}' for i in range(1, 31)}
    for name in FLAK + ('DRCannons', 'DefenceMissiles', 'DefenceMissiles2'):
        assert unit.find(f"WeaponArray[@Link='{name}']") is not None
    for resource in ('Minerals', 'Vespene'):
        assert unit.find(f"KillResource[@index='{resource}']").get('value') == '400'


def _link(upgrade, reference, value):
    assert upgrade.find(f"EffectArray[@Reference='{reference}']") is None
    ET.SubElement(upgrade, 'EffectArray', Reference=reference, Value=str(value))


def _flak(n):
    # The persistent has both ordinary splash and a missile-only damage branch.
    for damage in ('PrototypeFlakBatteryDamage', 'PrototypeFlakBatteryDamage2'):
        _link(n, f'Effect,{damage},Amount', 3)
    for weapon in FLAK:
        _link(n, f'Weapon,{weapon},Level', 1)


def _reload(n):
    # Battery 22 used to get the same reduction twice, unlike its mirror 25.
    first, extra = n.findall("EffectArray[@Reference='Weapon,PrototypeFlakBattery22,Period']")
    assert first.attrib == extra.attrib and float(first.get('Value')) == -0.5
    n.remove(extra)
    assert {e.get('Reference') for e in n.findall('EffectArray')} == {
        f'Weapon,{w},Period' for w in FLAK}


def _key(n):
    # The editor linked independent skills to the same customizable shortcut.
    n.remove(n.find('HotkeyAlias'))


def apply(ch, ar):
    units = get(ch, ar, 'Unit')
    buttons = get(ch, ar, 'Button')
    upgrades = get(ch, ar, 'Upgrade')
    ch[path('Unit')] = patch_table(units, 'CUnit', HULL, _ship)
    for face in ('SummonVoidTunnel', 'PsiRadar', 'DisablePsiRadar',
                 'TerranPsiDistortionFieldUpg', 'TerranProtypeFlakBatteryUpg2',
                 'TerranDRCannonsUpg', 'TerranMissileDefenceSystemUpg2',
                 'TerranPsiRadarRES', 'TerranShadowCorpsRES', 'TerranRealityCollapseShell',
                 'TerranPrototypeDistortionDroneRES', 'TerranMissileDefenceSystemRES'):
        assert units.count(('Face="' + face + '"').encode()) == 1
        buttons = patch_table(buttons, 'CButton', face, _key)
    ch[path('Button')] = buttons

    def sensors(n):
        # These seven existing range bonuses were only wired to another ship's
        # research. Connect them to this ship's actual E-E-B research as well.
        ref = ET.fromstring(block(upgrades, 'CUpgrade', 'TerranDERangeUP3'))
        for weapon in FLAK + ('DRCannons',):
            field = f'Weapon,{weapon},Range'
            _link(n, field, ref.find(f"EffectArray[@Reference='{field}']").get('Value'))

    for name, edit in (('TerranRapidReloadSystem', _reload),
                       ('TerranALLLinearUpgrade2', _flak),
                       ('TerranALLExponentialUpgrade3', sensors)):
        upgrades = patch_table(upgrades, 'CUpgrade', name, edit)
    for name, value in (('PlayerBountyNoob', -400), ('PlayerBountyDeath', -400),
                        ('PlayerBountyKillStreakLevel', 200), ('PlayerBountyLevel', 200)):
        def reward(n):
            for resource in ('Minerals', 'Vespene'):
                key = f'Unit,{HULL},KillResource[{resource}]'
                if name == 'PlayerBountyLevel':
                    assert n.find(f"EffectArray[@Reference='{key}']").get('Value') == '200'
                else:
                    _link(n, key, value)
        upgrades = patch_table(upgrades, 'CUpgrade', name, reward)
    ch[path('Upgrade')] = upgrades

    text = ch.get(gs.encode()) or ar.read_file(gs)
    for key, new in (('TerranVoidPhaseShieldCapacityUpgPEP', '护盾容量 +150<n/>护盾强度 +5'),
                     ('TerranMissileDefenceSystemUpg2', '持续时间 +0.5 秒')):
        prefix = ('Button/Tooltip/' + key + '=').encode()
        old, = [line for line in text.splitlines() if line.startswith(prefix)]
        text = text.replace(old, prefix + new.encode(), 1)
    text = text.replace('原型厄庇墨透斯是莫比乌斯特战队舰队'.encode(),
                        '原型埃庇米修斯是莫比斯舰队'.encode())
    ch[gs.encode()] = text
    return dict(unit=HULL, flak=6, conversions=8, purchases=14, bounty=[400, 400])
