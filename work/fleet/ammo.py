"""F10 paid reload card and actual ammunition consumers.

Mounted after commons.apply, before card integration. TrainAmmoReloadLBT owns
the 2-second reload lock, the Tandem Warhead surcharge, and the real unit
charge pools. Do not expose shells for weapons absent from Malignancy.
"""
from copy import deepcopy
from xml.etree import ElementTree as ET

from fleet import hulls
from fleet.commons import _one, _field, _dump, _mount
from fleet.outfit import once

UNIT = 'Malignancy'
TRAIN = 'TrainAmmoReloadLBT'
# Slot, consuming ability / weapon, skill purchase slot, capacity, reload,
# spent per shot, and the native mineral / vespene / energy cost of a refill.
STORES = {
    1: ('PDDDecoysLBT', 12, 24, 12, 12, 180, 0, 600),
    2: ('DropECMSatelliteLBT', 11, 2, 1, 1, 375, 150, 500),
    3: ('HurricaneMissilePodsLBT', 6, 60, 20, 20, 75, 0, 500),
    5: ('EMShockwaveCruiseMissile', 7, 1, 1, 1, 750, 0, 1000),
    29: ('SyrexMissileBattery', 0, 600, 600, 2, 0, 0, 200),
}


def apply(ch, ar):
    units = hulls.get(ch, ar, 'Unit')
    before = hulls.block(units, 'CUnit', UNIT)
    ship = ET.fromstring(before)
    normal = ET.fromstring(hulls.block(units, 'CUnit', 'LiberatorAssault'))
    menu = _one(ship, 'CardLayouts[@CardId="0002"]')
    if any((_field(b,'Row'),_field(b,'Column')) == ('0','1') for b in menu):
        raise ValueError('F10 ammunition slot is occupied')
    if ship.find('CardLayouts[@CardId="0009"]') is not None:
        raise ValueError('F10 card 0009 already used')
    donor_menu = _one(normal, 'CardLayouts[@CardId="0002"]')
    (entry,) = [b for b in donor_menu if _field(b, 'SubmenuCardId') == '0009']
    menu.append(deepcopy(entry))
    store = deepcopy(_one(normal, 'CardLayouts[@CardId="0009"]'))
    wanted = {TRAIN+',Train'+str(i) for i in STORES}
    for b in list(store):
        if _field(b, 'AbilCmd') and _field(b, 'AbilCmd') not in wanted:
            store.remove(b)
    ship.append(store)
    _mount(ship, TRAIN)
    # The old generic commands either used no charges or took charges from
    # the battlecruiser. Bind the same faces to the donor's matched consumers.
    for slot in (1, 2, 3):
        new = STORES[slot][0]
        old = new.removesuffix('LBT')
        _one(ship, f'AbilArray[@Link="{old}"]').set('Link', new)
        _one(ship, f'.//LayoutButtons[@AbilCmd="{old},Execute"]').set('AbilCmd', new+',Execute')
    ch[hulls.path('Unit')] = once(units, before, _dump(ship))
    # Remove inherited Hidden on F10's private purchase tree only. Keep the
    # normal base, resource and one-time research requirements unchanged.
    raw = hulls.get(ch, ar, 'Abil')
    old = hulls.block(raw, 'CAbilResearch', 'SA3Buy10')
    buy = ET.fromstring(old)
    for button in buy.findall('InfoArray/Button'):
        for flag in button.findall('Flags[@index="Hidden"]'):
            button.remove(flag)
    ch[hulls.path('Abil')] = once(raw, old, _dump(buy))
    verify(ch, ar)


def verify(ch, ar):
    def xml(cat, tag, key):
        return ET.fromstring(hulls.block(hulls.get(ch, ar, cat), tag, key))
    def price(item, field, key):
        node = item.find(f'{field}[@index="{key}"]')
        return int(node.get('value')) if node is not None else 0
    ship = xml('Unit','CUnit',UNIT)
    skills = xml('Abil','CAbilResearch','SA3Buy10')
    reload = xml('Abil','CAbilTrain',TRAIN)
    store = _one(ship,'CardLayouts[@CardId="0009"]')
    assert {_field(b,'AbilCmd') for b in store if _field(b,'AbilCmd')} == {
        TRAIN+',Train'+str(i) for i in STORES}
    menu = _one(ship,'CardLayouts[@CardId="0002"]')
    (entry,) = [b for b in menu if _field(b,'SubmenuCardId') == '0009']
    assert _field(xml('Button','CButton',_field(entry,'Face')),'Hotkey') == 'R'
    _one(ship, f'AbilArray[@Link="{TRAIN}"]')
    links = set()
    for i,(consumer,slot,cap,count,use,minerals,gas,energy) in STORES.items():
        item = _one(reload,f'InfoArray[@index="Train{i}"]')
        charge = _one(item,'Charge')
        assert _field(charge,'Location') == 'Unit'
        assert int(_field(charge,'CountMax')) == cap
        assert int(_field(charge,'CountUse')) == -count
        assert (price(item,'Resource','Minerals'), price(item,'Resource','Vespene'),
                price(item,'Vital','Energy')) == (minerals,gas,energy)
        if slot:
            _one(ship, f'AbilArray[@Link="{consumer}"]')
            _one(ship, f'.//LayoutButtons[@AbilCmd="{consumer},Execute"]')
            _one(ship, f'.//LayoutButtons[@AbilCmd="SA3Buy10,Research{slot}"]')
            installed = _one(skills, f'InfoArray[@index="Research{slot}"]')
            upgrade = installed.get('Upgrade')
            assert installed.find('Button/Flags[@index="Hidden"]') is None
            action = xml('Abil','CAbilEffectInstant' if i<3 else 'CAbilEffectTarget',consumer)
            assert item.get('Effect') == 'ApplyAmmoReloadingStandardLBT'
            for b in [_one(item,'Button'),_one(action,'CmdButtonArray[@index="Execute"]')]:
                req = xml('Requirement','CRequirement',b.get('Requirements'))
                assert upgrade in _one(req,'NodeArray[@index="Use"]').get('Link')
        else:
            _one(ship, f'WeaponArray[@Link="{consumer}"]')
            action = xml('Weapon','CWeaponLegacy',consumer)
            assert _field(charge,'CountStart') == str(cap)
        spend = _one(action,'Cost/Charge')
        assert _field(spend,'Location') == 'Unit'
        assert _field(spend,'Link') == _field(charge,'Link')
        assert int(_field(spend,'CountMax')) == cap
        assert int(_field(spend,'CountUse')) == use
        links.add(_field(spend,'Link'))
    assert len(links)==len(STORES)
