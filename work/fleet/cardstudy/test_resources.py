"""PYTHONPATH=.deps;work  python -m fleet.cardstudy.test_resources [candidate.SC2Map]

Without an argument, exercise only resources.apply against the published 1.1
editor copy. With a path, inspect a fully integrated package read-only.
"""
from collections import Counter
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

import mpyq
from fleet import hulls, resources

TRAIN = resources.TRAIN
FLEET = tuple(dict.fromkeys([*hulls.keys, 'AdvancedAssimillatorDrone']))


def inventory(ship):
    """All non-resource ability mounts and orders, including specialist actions."""
    mounts = Counter(z.get('Link') for z in ship.findall('AbilArray'))
    orders = Counter(z.get('AbilCmd') for z in ship.iter('LayoutButtons') if z.get('AbilCmd'))
    for ability in resources.LEGACY | {TRAIN}:
        mounts.pop(ability, None)
        for command in list(orders):
            if command.startswith(ability + ','):
                del orders[command]
    return mounts, orders


def standalone(ar):
    ch = {}
    raw = hulls.get(ch, ar, 'Unit')
    resources.apply(ch, ar)
    new = ch[hulls.path('Unit')]
    assert len(ch) == 1
    for kind in (*resources.TEMPLATES, *resources.STALE):
        old = hulls.block(raw, 'CUnit', kind)
        changed = hulls.block(new, 'CUnit', kind)
        assert old != changed and inventory(ET.fromstring(old)) == inventory(ET.fromstring(changed)), kind
        new = new.replace(changed, old, 1)
    assert new == raw, 'Patch affected other units'
    return ch


def inspect(ar, ch):
    def catalog(k):
        return {node.get('id'): node for node in ET.fromstring(hulls.get(ch, ar, k))}

    resources.verify(hulls.get(ch, ar, 'Unit'))
    units = catalog('Unit')
    abilities = catalog('Abil')
    effects = catalog('Effect')
    buffs = catalog('Behavior')
    buttons = catalog('Button')
    orders = {x.get('index'): x for x in abilities[TRAIN].findall('InfoArray')}
    assert len(FLEET) == 16
    for i in range(8):
        order = orders[f'Train{i+1}']
        amount = (500, 1000, 2000, 5000)[i % 4]
        src, dst = ('Minerals', 'Vespene') if i < 4 else ('Vespene', 'Minerals')
        assert order.find('Resource').attrib == {'index': src, 'value': str(amount)}
        assert order.find('Vital').attrib == {'index': 'Energy', 'value': str(amount // 4)}
        applied = effects[order.get('Effect')].find('Behavior').get('value')
        buff = buffs[applied]
        tick = effects[buff.find('PeriodicEffect').get('value')].find('Resources')
        assert tick.get('index') == dst
        assert int(tick.get('value')) * int(buff.find('PeriodCount').get('value')) == amount * 3 // 4
    for mode in ('FlagshipEngineeringMode', 'FleetEngineeringModeBOB', 'WarpForgeFieldModeDCMPMS'):
        # These toggles change a behavior, not the underlying unit's command card.
        assert abilities[mode].tag == 'CAbilBehavior'
        info = buffs[abilities[mode].find('BehaviorArray').get('value')]
        assert not info.findall(f'.//AbilLinkDisableArray[@value="{TRAIN}"]')
        assert not info.findall('.//AbilClassDisableArray[@index="CAbilTrain"][@value="1"]')
    for kind in FLEET:
        ship = units[kind]
        menu = ship.find('CardLayouts[@CardId="0002"]')
        link = menu.find(f'LayoutButtons[@Face="{resources.ENTRY}"]')
        page = ship.find(f'CardLayouts[@CardId="{link.get("SubmenuCardId")}"]')
        assert {x.get('Link') for x in ship.findall('AbilArray')} & {'que1', 'BroodLordQueueArmada'}
        keys = set()
        for button in page:
            if button.get('Type') == 'CancelSubmenu':
                continue
            assert button.get('Type') == 'AbilCmd'
            ab, index = button.get('AbilCmd').split(',')
            assert ab == TRAIN
            info = orders[index]
            assert info.get('Effect') in effects
            face = button.get('Face')
            default = info.find('Button').get('DefaultButtonFace')
            assert face == default or (face, default) == ('JettisonResourcesTerranAbility', 'JettisonResourcesTerranAbility2')
            keys.add(buttons[face].find('Hotkey').get('value'))
        assert keys == set('ERTYDFGHCV'), (kind, keys)
        if kind in resources.MATRIX:
            charge = menu.find(f'LayoutButtons[@AbilCmd="{TRAIN},Train28"]')
            assert charge.get('Face') in buttons
            assert orders['Train28'].find('Charge/Link').get('value') == 'XXXSPECIALTEAMSWITCHEDXXX'
        for z in ship.iter('LayoutButtons'):
            command = z.get('AbilCmd', '').partition(',')[0]
            if command in abilities and abilities[command].tag.startswith('CAbilMorph'):
                # A new playable morph should be reviewed instead of silently skipped.
                raise ValueError(f'Check resource card on morph {kind}: {command}')
    print('OK: 16 hulls, 128 conversion orders, 32 cargo orders, 3 matrix buttons, 3 behavior modes')


if __name__ == '__main__':
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('国服1.1版') / hulls.dst
    archive = mpyq.MPQArchive(str(src))
    try:
        inspect(archive, {} if len(sys.argv) > 1 else standalone(archive))
    finally:
        archive.file.close()
