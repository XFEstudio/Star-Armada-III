"""Native ammo and hangar controls for trial flagships, after commons.apply.

Use the actual charge link (not the donor's ship name). Only mount orders the
ship can consume. In particular, don't give Gary FSV's unrelated autocasts.
Malignancy is handled separately.
"""
from copy import deepcopy
from xml.etree import ElementTree as ET

from fleet import commons, hulls
from fleet.commons import _dump, _field, _mount, _one, _slot
from fleet.outfit import once

GAUSS = ('BC', 30, 30, 0, 4)
CORE = ('BC', 2, 2, 1, 0)
# donor suffix, source index, new index, row, column
AMMO = {
    'SA3AmmoASV': [('FSV', 2, 2, 0, 1), GAUSS],
    'SA3AmmoGauss': [GAUSS],
    'SA3AmmoCore': [CORE],
    'SA3AmmoHBS': [CORE, ('HBC', 2, 3, 1, 1)],
}
PAGES = {
    'AdvancedScienceVessel': ('SA3AmmoASV', '0008'),
    'AdvProspectorVessel': ('SA3AmmoGauss', '0009'),
    'InfectionMimesis': ('SA3AmmoCore', '0008'),
    'Battleship': ('SA3AmmoHBS', '0009'),
    'SPCHeavyBattlecruiser': ('SA3AmmoGauss', '0008'),
}
AUTO = 'WeaponSystemSwitchFighterLaunchAuto'
FLIGHT = {
    'Phantasm': ('ECAR', '行刑者战机', 'LaunchScoutsECARB', 'EclipseCarrierHangarB'),
    'CommandCarrier': ('PCC', '拦截舰', 'LaunchInterdictor', 'PurifierMothershipHangarA22'),
}


def _copy_button(buttons, face, name, key):
    btn = deepcopy(buttons[face])
    btn.set('id', name)
    _one(btn, 'Hotkey').set('value', key)
    for field in ('Name', 'Tooltip'):
        ET.SubElement(btn, field, value=f'Button/{field}/{face}')
    return _dump(btn)


def _build_supplies(abilities, effects, behaviors):
    """Copy the actual reloading lockout as well as the train order.

    The normal timed buff disables its original ability by ID. A trial clone
    needs a private effect and buff with the same duration pointing back at
    that clone. The two-second all-train lockout already applies by class.
    """
    additions = {'Abil': [], 'Effect': [], 'Behavior': []}
    for name, entries in AMMO.items():
        ability = deepcopy(abilities['TrainAmmoReload' + entries[0][0]])
        ability.set('id', name)
        _one(ability, 'AbilSetId').set('value', name)
        for x in ability.findall('InfoArray'):
            ability.remove(x)
        for suffix, src, index, _, _ in entries:
            donor = 'TrainAmmoReload' + suffix
            item = deepcopy(_one(abilities[donor], f'InfoArray[@index="Train{src}"]'))
            item.set('index', f'Train{index}')
            ability.append(item)
            effect = deepcopy(effects[item.get('Effect')])
            buff = deepcopy(behaviors[_field(effect, 'Behavior')])
            if buff.find('Modification/AbilClassDisableArray[@index="CAbilTrain"]') is not None:
                continue
            lock = _one(buff, f'Modification/AbilLinkDisableArray[@value="{donor}"]')
            lock.set('value', name)
            new_id = f'{name}Reload{index}'
            item.set('Effect', new_id)
            buff.set('id', new_id)
            effect.set('id', new_id)
            _one(effect, 'Behavior').set('value', new_id)
            additions['Effect'].append(_dump(effect))
            additions['Behavior'].append(_dump(buff))
        additions['Abil'].append(_dump(ability))
    return additions


def _supply_page(ship, template, abilities):
    ability, number = PAGES[ship.get('id')]
    _mount(ship, ability)
    menu = _one(ship, 'CardLayouts[@CardId="0002"]')
    assert not any((_field(x, 'Row'), _field(x, 'Column')) == ('0', '1') for x in menu)
    assert ship.find(f'CardLayouts[@CardId="{number}"]') is None
    link = deepcopy(next(x for x in template.iter('LayoutButtons')
                         if _field(x, 'Face') == 'TerranSubMenuAmmunitionManagement'))
    _one(link, 'SubmenuCardId').set('value', number)
    menu.append(link)
    page = ET.SubElement(ship, 'CardLayouts', CardId=number)
    for b in _one(template, 'CardLayouts[@CardId="0009"]'):
        if _field(b, 'Type') in ('Passive', 'CancelSubmenu'):
            page.append(deepcopy(b))
    for suffix, src, index, row, col in AMMO[ability]:
        donor = abilities['TrainAmmoReload' + suffix]
        face = _one(donor, f'InfoArray[@index="Train{src}"]/Button').get('DefaultButtonFace')
        if ability == 'SA3AmmoHBS' and index == 3:
            # Stock core and drop pods both use D. Keep the core in its
            # regular D cell and give the adjacent drop pods their own F.
            face = 'SA3HBSReloadPods'
        _slot(page, row, col, face, f'{ability},Train{index}')
    return page


def _scrap(ship, page, abilities, buttons, extra, labels):
    # F04's satellite consumes ten unit-local parts. The original mechanical
    # science vessel has both salvage and a paid fallback for the first ten.
    ET.SubElement(ship, 'BehaviorArray', Link='MechRecycleMMSV')
    _mount(ship, 'MechRecycleCharge')
    _mount(ship, 'SA3ScrapResearch')
    research = deepcopy(abilities['AbilityBuyUpgradesMMSV'])
    research.set('id', 'SA3ScrapResearch')
    _one(research, 'AbilSetId').set('value', 'SA3ScrapResearch')
    for x in research.findall('InfoArray'):
        if x.get('Upgrade') != 'AbilityBuyMakeMechScrap':
            research.remove(x)
    unlock = _one(research, 'InfoArray[@index="Research8"]/Button')
    unlock.remove(_one(unlock, 'Flags[@index="Hidden"]'))
    unlock.set('DefaultButtonFace', 'SA3LearnScrap')
    extra['Abil'].append(_dump(research))
    for old, name, key in [('MechZergCreateScrap', 'SA3LearnScrap', 'H'),
                           ('MakeMechScrap', 'SA3MakeScrap', 'V')]:
        btn = deepcopy(buttons[old])
        btn.set('id', name)
        for element in list(btn):
            if element.tag in ('HotkeyAlias', 'Hotkey'):
                btn.remove(element)
        ET.SubElement(btn, 'Hotkey', value=key)
        extra['Button'].append(_dump(btn))
    labels += [
        'Button/Name/SA3LearnScrap=研究机械零件合成',
        'Button/Tooltip/SA3LearnScrap=在基地范围内研究后，可用资源和生命值合成零件。盖瑞也会自动回收附近阵亡的重型单位留下的零件。',
        'Button/Name/SA3MakeScrap=合成 10 个机械零件',
        'Button/Tooltip/SA3MakeScrap=为盖瑞补充 10 个机械零件，足够部署一颗动力卫星。另需研究动力卫星。',
    ]
    _slot(page, 1, 3, 'SA3LearnScrap', 'SA3ScrapResearch,Research8')
    _slot(page, 2, 1, 'SA3MakeScrap', 'MechRecycleCharge,Execute')


def _enable_launch(ship, buttons, faces, labels):
    suffix, fighter, _, _ = FLIGHT[ship.get('id')]
    _mount(ship, AUTO)
    menu = _one(ship, 'CardLayouts[@CardId="0002"]')
    # The B cell was occupied only by a holiday action. Keep its original
    # gate and move it to an empty cell. The other hangar is independent.
    love = _one(menu, 'LayoutButtons[@AbilCmd="ProtossLove,Execute"]')
    assert not any((_field(x, 'Row'), _field(x, 'Column')) == ('0', '4') for x in menu)
    love.attrib.update(Face='SA3ProtossLoveU', Row='0', Column='4')
    for cmd, action in [('On', '开启'), ('Off', '关闭')]:
        face = 'SA3' + suffix + 'Launch' + cmd
        src = 'WeaponSwitch' + ('Enable' if cmd == 'On' else 'Disable') + 'AutoFightersLaunchAbility'
        btn = deepcopy(buttons[src])
        btn.set('id', face)
        faces.append(_dump(btn))
        labels += [f'Button/Name/{face}={action}{fighter}自动发射',
                   f'Button/Tooltip/{face}=能量达到 300 时可自动派出{fighter}。不影响另一机库。']
        ET.SubElement(menu, 'LayoutButtons', Face=face, Type='AbilCmd', AbilCmd=AUTO+','+cmd, Row='2', Column='2')


def apply(ch, ar):
    def catalog(k):
        return {x.get('id'): x for x in ET.fromstring(hulls.get(ch, ar, k))}

    abilities = catalog('Abil')
    buttons = catalog('Button')
    extra = _build_supplies(abilities, catalog('Effect'), catalog('Behavior'))
    extra['Button'] = [
        _copy_button(buttons, 'DropPodsAmmoAbilityHBC', 'SA3HBSReloadPods', 'F'),
        _copy_button(buttons, '333ShareYourProtossLove3332', 'SA3ProtossLoveU', 'U'),
    ]
    units = hulls.get(ch, ar, 'Unit')
    template = ET.fromstring(hulls.block(units, 'CUnit', 'HeavyBattlecruiser'))
    labels = []
    for kind in (*PAGES, *FLIGHT, 'BlackOpSMinotaurBattlecruiser', 'MayhemCarrier'):
        raw = hulls.block(units, 'CUnit', kind)
        ship = ET.fromstring(raw)
        if kind in PAGES:
            page = _supply_page(ship, template, abilities)
            if kind == 'AdvProspectorVessel':
                _scrap(ship, page, abilities, buttons, extra, labels)
        elif kind in FLIGHT:
            _enable_launch(ship, buttons, extra['Button'], labels)
        elif kind == 'MayhemCarrier':
            # Both armed hangars draw from the 3000-part pool. There are
            # no HAC gauss guns, so its separate Train30 stays off the card.
            _slot(_one(ship, 'CardLayouts[@CardId="0009"]'), 1, 4,
                  'SparePartsAbilityTDOMCarrierT', 'TrainAmmoReloadHAC,Train29')
        else:
            # A research icon with an E hotkey was describing the U reload.
            _one(ship, './/LayoutButtons[@AbilCmd="TrainAmmoReloadBOBC,Train30"]').set(
                'Face', 'GaussBatteryMagazineAbilityALL')
        units = once(units, raw, _dump(ship))
    ch[hulls.path('Unit')] = units
    for kind, rows in extra.items():
        ch[hulls.path(kind)] = hulls.append(hulls.get(ch, ar, kind), rows)
    key = hulls.gs.encode()
    text = ch.get(key) or ar.read_file(key)
    ch[key] = text.rstrip(b'\r\n') + ('\r\n' + '\r\n'.join(labels) + '\r\n').encode()


def verify(ch, ar):
    """Check the applied patch or a packed candidate via verify({}, candidate)."""
    def catalog(k):
        return {x.get('id'): x for x in ET.fromstring(hulls.get(ch, ar, k))}

    def charges(source):
        for cost in source.iter('Charge'):
            link = _field(cost, 'Link')
            if link.startswith('TrainAmmoReload'):
                yield (link, _field(cost, 'Location'), _field(cost, 'CountMax')), int(_field(cost, 'CountUse') or '0')

    from fleet.resources import TRAIN
    commons.verify(ch, ar)
    units, abilities, effects, buffs, weapons = map(catalog, ['Unit', 'Abil', 'Effect', 'Behavior', 'Weapon'])
    reloads = {}
    launched = set()
    for kind in commons.HULLS:
        if kind == 'Malignancy':
            continue
        u = units[kind]
        mounted = {x.get('Link') for x in u.findall('AbilArray')}
        orders = {_field(x, 'AbilCmd') for x in u.iter('LayoutButtons')} - {''}
        active = set()
        supplied = set()
        for command in orders:
            ab, index = command.split(',')
            if ab == TRAIN or ab not in abilities:
                continue
            source = abilities[ab]
            if index.startswith(('Train', 'Research', 'Ammo')):
                source = _one(source, f'InfoArray[@index="{index}"]')
            for link, cost in charges(source):
                if cost > 0:
                    active.add(link)
                if cost < 0:
                    assert link not in supplied, (kind, link)
                    supplied.add(link)
                    effect = effects[source.get('Effect')]
                    buff = buffs[_field(effect, 'Behavior')]
                    mod = _one(buff, 'Modification')
                    assert (mod.find(f'AbilLinkDisableArray[@value="{ab}"]') is not None or
                            mod.find('AbilClassDisableArray[@index="CAbilTrain"][@value="1"]') is not None)
        for b in u.findall('WeaponArray'):
            weapon = b.get('Link')
            if weapon not in weapons:
                continue
            w = weapons[weapon]
            active.update(link for link, value in charges(w) if value > 0)
            effect = effects.get(_field(w, 'Effect'))
            if effect is None:
                continue
            for event in effect.findall('PeriodicEffectArray'):
                use = effects.get(event.get('value'))
                if use is None or use.tag != 'CEffectUseMagazine':
                    continue
                magazine = _field(use, 'MagazineAbil')
                assert magazine in mounted and magazine + ',Ammo1' in orders, (kind, magazine)
                if w.find('Options[@index="Disabled"][@value="1"]') is not None:
                    enabled = {x.get('Link') for x in u.findall('BehaviorArray')}
                    if AUTO in mounted and AUTO + ',On' in orders and AUTO + ',Off' in orders:
                        enabled.add(_field(abilities[AUTO], 'BehaviorArray'))
                    assert any(b in buffs and buffs[b].find(f'.//WeaponEnableArray[@value="{weapon}"]')
                               is not None for b in enabled), (kind, weapon)
                launched.add((kind, weapon, magazine))
        assert active == supplied, (kind, active - supplied, supplied - active)
        if supplied:
            menu = _one(u, 'CardLayouts[@CardId="0002"]')
            link, = [x for x in menu if 'AmmunitionManagement' in _field(x, 'Face')]
            assert (_field(link, 'Row'), _field(link, 'Column')) == ('0', '1')
            page = _one(u, f'CardLayouts[@CardId="{_field(link, "SubmenuCardId")}"]')
            assert any(_field(x, 'Type') == 'CancelSubmenu' for x in page)
            assert len({(_field(x, 'Row'), _field(x, 'Column')) for x in page}) == len(page)
            reloads[kind] = len(supplied)
    assert len(reloads) == 8 and sum(reloads.values()) == 18, reloads
    for kind, (_, _, weapon, magazine) in FLIGHT.items():
        assert (kind, weapon, magazine) in launched
    for key, entries in AMMO.items():
        for suffix, src, index, _, _ in entries:
            before = abilities['TrainAmmoReload' + suffix].find(f'InfoArray[@index="Train{src}"]')
            after = abilities[key].find(f'InfoArray[@index="Train{index}"]')
            for tag in ('Resource', 'Vital', 'Flags', 'Button'):
                assert [x.attrib for x in before.findall(tag)] == [x.attrib for x in after.findall(tag)]
            lock = lambda order: buffs[_field(effects[order.get('Effect')], 'Behavior')]
            assert _field(lock(before), 'Duration') == _field(lock(after), 'Duration')
    gary = units['AdvProspectorVessel']
    assert gary.find('BehaviorArray[@Link="MechRecycleMMSV"]') is not None
    assert _field(buffs['MechRecycleMMSV'], 'PeriodicEffect') == 'MechRecycleSearchMMSV'
    assert _one(abilities['SA3ScrapResearch'], 'InfoArray').get('Upgrade') == 'AbilityBuyMakeMechScrap'
    assert _field(_one(abilities['BuildRefinery'], 'Cost/Charge'), 'CountUse') == '10'
    assert _field(_one(effects['MechRecycleCharge2'], 'Cost/Charge'), 'CountUse') == '-10'
    return reloads, sorted(launched)
