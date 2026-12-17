"""Complete native utility commands and skill bindings on voted hulls only.

Run after resources.apply. Keep the live research costs, training costs, time,
icons and weapon damage. Do not write shared research queues of regular ships.
"""
from copy import deepcopy
from xml.etree import ElementTree as ET

from fleet import hulls
from fleet.outfit import once

HULLS = tuple(dict.fromkeys([*hulls.keys, "AdvancedAssimillatorDrone"]))
HOLD = {*range(4, 13), 14}
# Per-ship buy-page corrections. The unit's actual command faces, not the
# original donor's ability, determine what a purchase should grant.
BUY = {
    9: ('AbilityBuyUpgradesHWRH', {
        8: ('HybridALLAbilityTheEnd', 'AbilityBuyT1BFTheEnd'),
        9: ('HybridALLAbilitySadisticTranscendence', 'AbilityBuyT1BFSadisticTranscendence'),
        10: ('HybridALLAbilityVoidTear', 'AbilityBuyT2BFVoidTearComboSpecial'),
        13: ('HybridALLAbilityGreaterTelekineticMove', 'AbilityBuyT1BFGreaterTelekineticMove'),
    }),
    10: ('AbilityBuyUpgradesLBT', {
        4: ('TerranVPAbilityMissileAcceleratorSystem', 'AbilityBuyT1BFMissileAcceleratorSystem'),
        13: ('TerranHBCAbilitySystemRestart', 'AbilityBuyT1BFSystemRestart'),
    }),
    11: ('AbilityBuyUpgradesECAR', {
        12: ('ProtossECARAbilityDeathGate', 'AbilityBuyT1BFDeathGate'),
    }),
}
# Use the same E R T Y U / D F G H J / C V B N grid as the regular skill cards.
# Only split a button when different actions are visible in different cells.
KEYS = {
    3: {'TerranIrradiateWarheadUpg':'U', 'TerranIrradiateWarhead':'T', 'UnknownButton11':'Y'},
    5: {'WeaponSystem':'H', 'MainWDisable2':'W'},
    6: {'FullScaleInvasionProtocolAssaultHerculesAbilityHAC':'F'},
    9: {'HybridVoidTearActive':'T', 'HybridSightofAmonUpgLin':'U'},
    11: {'ProtossAgonyBoltUpg':'T'},
    12: {'TerranHighVelocityRepeaterSystem':'N'},
    13: {'BFG50022':'N'},
    15: {'SummonNemesisAbility2':'H'},
}


def _dump(el):
    ET.indent(el, space="    ", level=1)
    return ET.tostring(el, encoding='utf-8').replace(b' />', b'/>').replace(b'\n', b'\r\n')


def _field(row, tag):
    child = row.find(tag)
    return row.get(tag, '') if child is None else child.get('value', '')


def _one(el, path):
    match, = el.findall(path)
    return match


def _mount(ship, link):
    if ship.find(f'AbilArray[@Link="{link}"]') is not None:
        raise ValueError('Duplicate ability: ' + link)
    ET.SubElement(ship, 'AbilArray', Link=link)


def _drop(ship, link):
    ship.remove(_one(ship, f'AbilArray[@Link="{link}"]'))
    for card in ship.findall('CardLayouts'):
        for b in card.findall('LayoutButtons'):
            if _field(b, 'AbilCmd').startswith(link + ','):
                card.remove(b)


def _slot(card, r, c, face, cmd):
    if any((_field(b, 'Row'), _field(b, 'Column')) == (str(r), str(c)) for b in card):
        raise ValueError('Occupied slot: '+face)
    return ET.SubElement(card, 'LayoutButtons', Face=face, Type='AbilCmd',
                         AbilCmd=cmd, Row=str(r), Column=str(c))


def _buy(ship, i, abilities):
    name, changes = BUY[i]
    private = f'SA3Buy{i:02d}'
    research = deepcopy(abilities[name])
    research.set('id', private)
    _one(ship, f'AbilArray[@Link="{name}"]').set('Link', private)
    for b in ship.iter('LayoutButtons'):
        cmd = b.get('AbilCmd', '')
        if cmd.startswith(name+','):
            b.set('AbilCmd', private + cmd[len(name):])
    for slot, (upgrade, req) in changes.items():
        key = f'Research{slot}'
        icon = _one(ship, f'.//LayoutButtons[@AbilCmd="{private},{key}"]').get('Face')
        item = _one(research, f'InfoArray[@index="{key}"]')
        item.set('Upgrade', upgrade)
        button = _one(item, 'Button')
        button.set('Requirements', req)
        button.set('DefaultButtonFace', icon)
    return _dump(research)


def _radar(ship, abilities, changes, ar):
    # The advertised radar icon was wired to an absent Psi Storm on a shared
    # research page. Isolate that one order, including its escalating cost.
    research = deepcopy(abilities['LinearUpgradesAHWRH'])
    research.set('id', 'SA3Radar09')
    for item in research.findall('InfoArray'):
        if item.get('index') != 'Research3':
            research.remove(item)
    item = _one(research, 'InfoArray')
    item.set('Upgrade', 'HybridALLLinearUpgrade3')
    _one(item, 'Button').set('Requirements', 'BaseUpgradeField')
    _one(item, 'Button').set('DefaultButtonFace', 'HybridPsiResonanceRadarUpg')
    _mount(ship, 'SA3Radar09')
    _one(ship, './/LayoutButtons[@AbilCmd="LinearUpgradesAHWRH,Research3"]').set(
        'AbilCmd', 'SA3Radar09,Research3')
    ET.SubElement(ship, 'BehaviorArray', Link='PassivePsiResonanceRadar')
    # Research5 improves Sight of Amon duration. It never affects Void Tear.
    _one(ship, './/LayoutButtons[@AbilCmd="LinearUpgradesAHWRH,Research5"]').set(
        'Face', 'HybridSightofAmonUpgLin')
    upgrades = hulls.get(changes, ar, 'Upgrade')
    before = hulls.block(upgrades, 'CUpgrade', 'HybridALLLinearUpgrade3')
    upgraded = ET.fromstring(before)
    n = 0
    for e in upgraded.findall('EffectArray'):
        target = e.get('Reference','')
        if target.startswith('Abil,LinearUpgradesAHWRH,InfoArray[Research3].'):
            copy = deepcopy(e)
            copy.set('Reference', target.replace('LinearUpgradesAHWRH', 'SA3Radar09'))
            upgraded.append(copy)
            n += 1
    if n != 2:
        raise ValueError('Unexpected radar price curve')
    changes[hulls.path('Upgrade')] = once(upgrades, before, _dump(upgraded))
    return _dump(research)


def _shortcut(ship, buttons, face, key):
    # Reuse the exact same icon, translations and command, even if other
    # hulls are using the shared face with a different keyboard layout.
    copy = deepcopy(buttons[face])
    name = 'SA3Cmd' + face
    copy.set('id', name)
    _one(copy, 'Hotkey').set('value', key)
    for field in ['Name', 'Tooltip']:
        if copy.find(field) is None:
            ET.SubElement(copy, field, value=f'Button/{field}/{face}')
    if face == 'MainWDisable2':
        _one(copy, 'Tooltip').set('value', 'Button/Tooltip/SA3CmdMainWDisable2')
    _one(ship, f'.//LayoutButtons[@Face="{face}"]').set('Face', name)
    return _dump(copy)


def _configure(ship, i, changes, ar):
    main = ship.find('CardLayouts')
    if i == 11:
        # The client really creates this hull with 13,000/11,000 HP.
        assert _field(ship,'LifeStart')=='13000' and _field(ship,'LifeMax')=='11000'
        _one(ship,'LifeStart').set('value',_field(ship,'LifeMax'))
    menu = _one(ship, 'CardLayouts[@CardId="0002"]')
    if i in HOLD:
        _mount(ship, 'HoldFireWeaponsFree')
        _slot(menu, 1, 1, 'HoldFireAbility', 'HoldFireWeaponsFree,On')
        ET.SubElement(menu, 'LayoutButtons', Face='WeaponsFreeAbility', Type='AbilCmd',
                      AbilCmd='HoldFireWeaponsFree,Off', Row='1', Column='1')
        for tag in ('KillDisplay', 'RankDisplay'):
            if ship.find(tag) is None:
                ET.SubElement(ship, tag, value='Never')
    for ability in ('TerranLove', 'ProtossLove', 'ZergLove'):
        if (menu.find(f'LayoutButtons[@AbilCmd="{ability},Execute"]') is not None
                and ship.find(f'AbilArray[@Link="{ability}"]') is None):
            _mount(ship, ability)  # remains subject to VALLENTINES
    # Remove duplicate cancel commands, not the shared on/off cells.
    for duplicate in menu.findall('LayoutButtons[@Type="CancelSubmenu"]')[1:]:
        menu.remove(duplicate)
    if i in (3, 13, 14, 15):
        # Unreachable placeholder pages. The F14 page has an entry but none
        # of its three disable lists target ANY weapon on a mobile shipyard.
        ship.remove(_one(ship, 'CardLayouts[@CardId="0008"]'))
    if i in (4, 5, 10, 15):
        _one(main, 'LayoutButtons[@AbilCmd="move,HoldPos"]').set('Face', 'MoveHoldPositionQ')
    if i == 2:
        ET.SubElement(menu, 'LayoutButtons', Face='TerranSubMenuAmmunitionManagementBoS',
                      Type='Submenu', SubmenuCardId='0009', Row='0', Column='1')
    elif i == 4:
        # The borrowed old MMSV commands require MechMMSVAbilityBIGGaryAura.
        # They mask the ship's own upgrade-then-overcharge controls. Leave all
        # three real SGY aura commands and the 30-second charge window intact.
        for command in ['Garry_Aura1_OverCharge', 'Garry_Enforce_Aura1', 'Garry_aura2_enforce']:
            _drop(ship, command)
        effects = hulls.get(changes, ar, 'Effect')
        before = hulls.block(effects, 'CEffectApplyBehavior', 'ApplyAura3_act')
        after = once(before, b'<ValidatorArray index="0" value="ApplyAura1_actTargetFilters"/>',
                     b'<ValidatorArray index="0" removed="1"/>')
        changes[hulls.path('Effect')] = once(effects, before, after)
    elif i == 5:
        _drop(ship, 'AnticapWDisable')  # no matching anti-ship weapon
        page = _one(ship, 'CardLayouts[@CardId="0008"]')
        ET.SubElement(page, 'LayoutButtons', Face='Cancel', Type='CancelSubmenu', Row='2', Column='4')
    elif i == 9:
        # Requires a non-trial hybrid lock and would self-destruct/re-roll a
        # regular hybrid, losing the test hull's life and registration.
        _drop(ship, 'UnholyMetamorphosis')
    elif i == 10:
        _drop(ship, 'DeployTwinArtilleryCannon')  # morph target is a regular Liberator
    elif i == 14:
        _one(ship, './/LayoutButtons[@AbilCmd="AbilityBuyUpgradesABN,Research8"]').set(
            'AbilCmd', 'AbilityBuyIMS,Research8')
        menu.remove(_one(menu, 'LayoutButtons[@Face="WeaponSystem"]'))
        for name in ('AnticapWDisable','WeapownDisable'):
            _drop(ship, name)
        _mount(ship, 'ChargeArmada')
        _slot(menu, 1, 3, 'ChargeAbility', 'ChargeArmada,Execute')
    elif i == 15:
        ET.SubElement(ship, 'FlagArray', index='Hero', value='1')
        for buff in ['UPGRADEYOURFLAGSHIP', 'UniversalMinimapDeathMarkerBOUNTY1x']:
            ET.SubElement(ship, 'BehaviorArray', Link=buff)
        # The primary card is full. Use the HAC/BOBC hold position layout,
        # leaving recall in its original cell and moving Move to utilities.
        main.remove(_one(main, 'LayoutButtons[@AbilCmd="move,Move"]'))
        _one(main, 'LayoutButtons[@AbilCmd="move,HoldPos"]').set('Column', '0')
        _slot(menu, 1, 4, 'Move', 'move,Move')


def apply(ch, ar):
    units, raw_a, raw_b = [hulls.get(ch, ar, k) for k in ('Unit','Abil','Button')]
    abilities = {n.get('id'):n for n in ET.fromstring(raw_a)}
    buttons = {n.get('id'):n for n in ET.fromstring(raw_b)}
    new_a, new_b = [], []
    for i, kind in enumerate(HULLS, 1):
        before = hulls.block(units, 'CUnit', kind)
        ship = ET.fromstring(before)
        _configure(ship, i, ch, ar)
        if i in BUY:
            new_a.append(_buy(ship, i, abilities))
        if i == 9:
            new_a.append(_radar(ship, abilities, ch, ar))
        for face, key in KEYS.get(i, {}).items():
            new_b.append(_shortcut(ship, buttons, face, key))
        units = once(units, before, _dump(ship))
    # The BOBC is the sole user of this research. Its main weapon is Yamato,
    # not the EMP warhead on the Raven from which its old tree was copied.
    old = hulls.block(raw_a, 'CAbilResearch', 'LinearUpgradesABOBC')
    new = once(old, b'BaseUpgradeFieldTERRANSLOT4EMPWARHEAD', b'BaseUpgradeFieldTERRANSLOT4YAMATO')
    new = once(new, b'TerranEMPWarheadUpgrade', b'TerranHyperVelocityYamatoCannonUpg')
    raw_a = once(raw_a, old, new)
    ch[hulls.path('Unit')] = units
    ch[hulls.path('Abil')] = hulls.append(raw_a, new_a)
    ch[hulls.path('Button')] = hulls.append(raw_b, new_b)
    gs = hulls.gs.encode()
    table = ch.get(gs) or ar.read_file(gs)
    # Both carriers of this command launch the Zerg missile. It has no
    # Terran missile lifetime buff, and its armor is upgraded separately.
    [old]=[x for x in table.splitlines() if x.startswith(b'Button/Tooltip/InfestationMissileAbility=')]
    assert b'TerranHeavyNuclearMissile' in old
    table=once(table,old,('Button/Tooltip/InfestationMissileAbility=向目标发射感染核导弹，可感染人类单位。'
        '<n/>导弹生命 <d ref="Unit,ZergInfestationMissile,LifeMax"/>，护甲 <d ref="Unit,ZergInfestationMissile,LifeArmor"/>。').encode())
    ch[gs] = table.rstrip(b'\r\n') + '\r\nButton/Tooltip/SA3CmdMainWDisable2=暂停通用武器射击。\r\n'.encode()
    verify(ch, ar)

def verify(ch, ar):
    from fleet import resources
    units = hulls.get(ch, ar, 'Unit')
    resources.verify(units)
    abilities = {n.get('id'):n for n in ET.fromstring(hulls.get(ch, ar, 'Abil'))}
    buttons = {n.get('id'):n for n in ET.fromstring(hulls.get(ch, ar, 'Button'))}
    requirements = {n.get('id'):n for n in ET.fromstring(hulls.get(ch, ar, 'Requirement'))}
    nodes = {n.get('id'):n for n in ET.fromstring(hulls.get(ch, ar, 'RequirementNode'))}

    def required_upgrades(requirement):
        """Trace the actual Show/Use graph, even for multi-branch conditions."""
        if requirement not in requirements:
            return set()
        pending = [e.get('Link') for e in requirements[requirement].findall('NodeArray')]
        visited, required = set(), set()
        while pending:
            key = pending.pop()
            if key in visited or key not in nodes:
                continue
            visited.add(key)
            node = nodes[key]
            if node.tag == 'CRequirementCountUpgrade':
                required.add(_one(node, 'Count').get('Link'))
            pending.extend(e.get('value') for e in node.findall('OperandArray'))
        return required

    for i, kind in enumerate(HULLS, 1):
        u = ET.fromstring(hulls.block(units, 'CUnit', kind))
        for start,limit in [('LifeStart','LifeMax'),('ShieldsStart','ShieldsMax'),('EnergyStart','EnergyMax')]:
            if u.find(start) is not None and u.find(limit) is not None:
                assert float(_field(u,start))<=float(_field(u,limit)),(kind,start)
        mounted = {a.get('Link') for a in u.findall('AbilArray')}
        cards = {n.get('CardId','0001'):n for n in u.findall('CardLayouts')}
        if len(mounted)>32 or not {'attack','move','stop','HoldFireWeaponsFree'}<=mounted:
            raise ValueError(('abilities', kind, mounted))
        assert u.find('FlagArray[@index="Hero"]') is not None, kind
        assert u.find('BehaviorArray[@Link="UPGRADEYOURFLAGSHIP"]') is not None, kind
        assert u.find('Attributes[@index="Heroic"]') is not None, kind
        assert all(_field(u,x)=='Never' for x in ('KillDisplay','RankDisplay')), kind
        seen = {'0001'}
        commands = []
        for _ in range(len(cards)):
            seen |= {_field(b,'SubmenuCardId') for n in seen for b in cards[n] if _field(b,'SubmenuCardId')}
        assert seen == set(cards), (kind, seen ^ set(cards))
        for b in u.iter('LayoutButtons'):
            m = _field(b, 'AbilCmd')
            if not m:
                continue
            link, cmd = m.split(',')
            if link not in mounted:
                raise ValueError((kind, m, 'not mounted'))
            commands.append(m)
            if cmd.startswith(('Train','Research','Ammo')):
                _one(abilities[link], f'InfoArray[@index="{cmd}"]')
        assert {'HoldFireWeaponsFree,On','HoldFireWeaponsFree,Off','move,HoldPos','attack,Execute','stop,Stop'}<=set(commands), kind
        # 14 skill purchases and 14 stat purchases must be accessible from
        # their own pages. Decal purchases must not inflate this count.
        for page in ['0003', '0004']:
            assert sum(',Research' in _field(b, 'AbilCmd') for b in cards[page]) == 14, (kind, page)
        for page, entries in cards.items():
            if page in ('0005','0006','0007'):
                continue  # decal pages have their own navigation system
            seen_keys = {}
            for b in entries:
                face = _field(b, 'Face')
                if face not in buttons or _field(b, 'Type') == 'Passive':
                    continue
                key = _field(buttons[face], 'Hotkey')
                if not key or key == 'X':
                    continue  # shared exit/cancel
                pos = (_field(b, 'Row'), _field(b, 'Column'))
                assert seen_keys.setdefault(key, pos) == pos, (kind, page, key, face)
        research, gated = set(), {}
        for m in commands:
            a, cmd = m.split(',')
            if a not in abilities:
                continue  # engine-supplied actions such as Move
            info = abilities[a].find(f'InfoArray[@index="{cmd}"]')
            if info is not None and info.get('Upgrade'):
                research.add(info.get('Upgrade'))
            elif not a.endswith('Love'):
                b = info.find('Button') if info is not None else abilities[a].find(
                    f'CmdButtonArray[@index="{cmd}"]')
                if b is not None:
                    gated[m] = required_upgrades(b.get('Requirements'))
        if kind == 'AdvancedAssimillatorDrone':
            research.add('TerranALLAbilityWarpDrive')  # native spawn grant
        for m, needed in gated.items():
            assert not needed or needed & research, (kind, m, needed)
