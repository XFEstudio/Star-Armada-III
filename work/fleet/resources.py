"""Attach the standard resource card to trial hulls, without editing shared abilities."""
from __future__ import annotations

from xml.etree import ElementTree as ET

from fleet import hulls
from fleet.outfit import card, once, extend_card

TRAIN = 'TrainResourceManagementAndJettisonNeutral'
ENTRY = 'NeutralSubMenuResourceManagement'
LEGACY = {
    'ResourceConverterGasMineral', 'ResourceConverterMineralGas',
    'JettisonResourcesTerran', 'JettisonResourcesTerranSmall',
    'JettisonResourcesZergLarge', 'JettisonResourcesProtossSmall',
}

# Match the actual ship equipment, including Terran cargo on the infected hulls
# and Zerg cargo on the Wraith-derived hybrid. Keep each existing page number.
TEMPLATES = {
    'ShadowMotherShips': 'ShadowCarrier',
    'MayhemCarrier': 'MorrosHeavyCarrier',
    'InfectionMimesis': 'Abomination',
    'PrimalBroodlord': 'BroodlordArmada',
    'EbonyTerror': 'WraithArmada',
    'Malignancy': 'LiberatorAssault',
    'Phantasm': 'EclipseCarrier',
    'CommandCarrier': 'PurifierMothershipStarArmada',
}
# Existing menus with stale off-card direct conversions or cargo orders.
STALE = ('AdvProspectorVessel', 'Battleship', 'SPCHeavyBattlecruiser', 'InfestedMobileShipyard')
MATRIX = ('ShadowMotherShips', 'Phantasm', 'CommandCarrier')


def _button(page, token):
    rows = [line for line in page.splitlines(True) if token in line]
    if len(rows) != 1 or '<LayoutButtons ' not in rows[0]:
        raise ValueError(f'Unexpected template for {token}')
    return rows[0]


def _equip(raw):
    """Retire single-size commands only on the hulls that transition to Train."""
    unit = ET.fromstring(raw)
    mounted = [a.get('Link') for a in unit.findall('AbilArray')]
    need = TRAIN not in mounted
    for old in mounted:
        if old not in LEGACY:
            continue
        row = f'        <AbilArray Link="{old}"/>\r\n'
        raw = once(raw, row, row.replace(old, TRAIN) if need else '')
        need = False
    if need:
        raise ValueError(f'No converter mount on {unit.get("id")}')
    return raw


def _install(raw, kind, donor):
    entry = _button(card(donor, '0002'), f'Face="{ENTRY}"')
    number = ET.fromstring(entry).get('SubmenuCardId')
    full = card(donor, number)
    old = card(raw, '0002')
    menu = old
    if kind in ('MayhemCarrier', 'ShadowMotherShips', 'CommandCarrier'):
        # Mayhem's 0008 has the obsolete single-size commands. Shadow has
        # Terran drops despite using a Nerazim warp drive. 0009 is also used
        # by some ships for ammunition, so never assume an available slot.
        if _button(menu, f'Face="{ENTRY}"').strip() != entry.strip():
            raise ValueError(f'Entry differs on {kind}')
        if kind != 'CommandCarrier':
            raw = once(raw, card(raw, number), full)
    else:
        if f'CardId="{number}"' in raw or ENTRY in menu:
            raise ValueError(f'Occupied resource page on {kind}')
        for cmd in ET.fromstring(old).findall('LayoutButtons'):
            order = cmd.get('AbilCmd', '')
            if order.partition(',')[0] in LEGACY:
                menu = once(menu, _button(menu, f'AbilCmd="{order}"'), '')
        if kind == 'EbonyTerror':
            # Keep metamorphosis available in the former converter slot.
            transform = _button(menu, 'Face="UnholyMetamorphosisAbility"')
            menu = once(menu, transform, once(transform, 'Row="2"', 'Row="0"'))
        menu = extend_card(menu, entry)
        last = card(raw, '0007')
        raw = once(raw, last, last + '\r\n        ' + full)
    if kind in MATRIX:
        # These ships actually spend the shared matrix charge, including the
        # hybrid's Void fighters. Restore each race's regular R command.
        charge = _button(card(donor, '0002'), f'AbilCmd="{TRAIN},Train28"')
        menu = extend_card(menu, charge)
    return once(raw, old, menu)


def _slot(node):
    def value(key):
        v = node.find(key)
        return node.get(key) if v is None else v.get('value')
    return value('Row'), value('Column')


def verify(units):
    """Check paths and bindings on all 16 hulls, including the unchanged AAD."""
    for kind in dict.fromkeys([*hulls.keys, 'AdvancedAssimillatorDrone']):
        ship = ET.fromstring(hulls.block(units, 'CUnit', kind))
        mounted = [x.get('Link') for x in ship.findall('AbilArray')]
        if mounted.count(TRAIN) != 1 or LEGACY.intersection(mounted):
            raise ValueError(f'Bad converter mounts on {kind}')
        if ship.find('CardLayouts').find('LayoutButtons/SubmenuCardId[@value="0002"]') is None:
            raise ValueError(f'Missing submenu 0002 on {kind}')
        menu = ship.find('CardLayouts[@CardId="0002"]')
        entry, = [x for x in menu if _slot(x) == ('2', '1')]
        if entry.get('Face') != ENTRY or entry.get('Type') != 'Submenu':
            raise ValueError(f'Missing resource menu on {kind}')
        page, = ship.findall(f'CardLayouts[@CardId="{entry.get("SubmenuCardId")}"]')
        by_slot = {_slot(x): x for x in page}
        if len(page) != 11 or len(by_slot) != 11 or by_slot['2', '4'].get('Type') != 'CancelSubmenu':
            raise ValueError(f'Incomplete resource page on {kind}')
        for i in range(8):
            row = '1' if i < 4 else '0'
            button = by_slot[row, str(i % 4)]
            if button.get('AbilCmd') != f'{TRAIN},Train{i+1}':
                raise ValueError(f'Bad conversion on {kind} at Train{i+1}')
        drops = 11 if kind in MATRIX else (
            13 if kind in ('SA3ReplicatorOverlord', 'PrimalBroodlord', 'EbonyTerror') else 9)
        for col in range(2):
            if by_slot['2', str(col)].get('AbilCmd') != f'{TRAIN},Train{drops+col}':
                raise ValueError(f'Bad drop order on {kind}')
        if kind in MATRIX:
            charge, = [x for x in menu if _slot(x) == ('0', '1')]
            if charge.get('AbilCmd') != TRAIN + ',Train28':
                raise ValueError(f'Missing matrix on {kind}')
        for cmd in ship.iter('LayoutButtons'):
            if cmd.get('AbilCmd', '').partition(',')[0] in LEGACY:
                raise ValueError(f'Stale resource button on {kind}')


def apply(ch, ar):
    units = hulls.get(ch, ar, 'Unit')
    for kind in (*TEMPLATES, *STALE):
        before = hulls.block(units, 'CUnit', kind)
        raw = _equip(before.decode('utf8'))
        if kind in TEMPLATES:
            donor = hulls.block(units, 'CUnit', TEMPLATES[kind]).decode('utf8')
            raw = _install(raw, kind, donor)
        units = once(units, before, raw.encode('utf8'))
    verify(units)
    ch[hulls.path('Unit')] = units
