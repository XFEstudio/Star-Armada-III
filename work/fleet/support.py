"""Restore the two native Purifier support-drone orders and their cards."""
from copy import deepcopy
from xml.etree import ElementTree as ET
import re

from fleet import hulls
from fleet.commons import _dump, _field, _mount, _one
from fleet.outfit import once

DRONE = 'PurifierSupportDrone'
HANGAR = 'RoguePurifierShieldDroneHangar2'
SHIELD = 'PurifierSupportDroneBShieldRepair'
HULL = SHIELD + '2'
# Ability, native effect, private face, icon source, key, vital, label, sort.
REPAIRS = (
    (SHIELD, 'RoguePurifierSupportDroneBShieldRepair2', 'SA3SupportShield',
     'VoidSentryShieldRepair2', 'C', 'Shields', '回充护盾', 'TSShieldsFraction'),
    (HULL, 'RoguePurifierSupportDroneBShieldRepair22', 'SA3SupportHull',
     'SpecialRepairBT', 'V', 'Life', '修复舰体', 'TSLifeFraction'),
)


def _localized(table, labels):
    for key, value in labels.items():
        prefix = (key + '=').encode()
        line = prefix + value.encode('utf8')
        matches = re.findall(br'(?m)^' + re.escape(prefix) + br'[^\r\n]*', table)
        if matches:
            assert len(matches) == 1, key
            table = once(table, matches[0], line)
        else:
            table = table.rstrip(b'\r\n') + b'\r\n' + line + b'\r\n'
    return table


def apply(ch, ar):
    data = {cat: hulls.get(ch, ar, cat) for cat in ('Unit', 'Abil', 'Effect', 'Button')}

    def entry(cat, tag, name):
        return ET.fromstring(hulls.block(data[cat], tag, name))

    def replace(cat, obj):
        old = hulls.block(data[cat], obj.tag, obj.get('id'))
        data[cat] = once(data[cat], old, _dump(obj))

    ship = entry('Unit', 'CUnit', DRONE)
    _one(ship, 'FlagArray[@index="Unselectable"]').set('value', '0')
    ET.SubElement(ship, 'Description', value='Button/Tooltip/PurifierSupportDrone')
    _mount(ship, SHIELD)
    labels = {
        'Unit/Name/' + DRONE: '净化者支援无人机',
        'Button/Tooltip/' + DRONE: '自动修复附近友军的舰体，并为满生命值的友军回充护盾。可选中无人机指定目标。',
        'Button/Name/ProtossSupportDrone': '研究支援无人机',
        'Button/Tooltip/ProtossSupportDrone': '在基地升级区研究后，可制造至多 2 架支援无人机。研究需要 2000 点能量，能量上限不足时请先升级核心扩展。',
        'Upgrade/Name/BuyProtossSupportDrone': '支援无人机',
        'Button/Name/RepairSupportDroneB2': '建造支援无人机',
        'Button/Tooltip/RepairSupportDroneB2': '消耗 100 晶体矿、100 高能瓦斯和 500 能量，制造 1 架支援无人机。最多 2 架，冷却 60 秒。',
    }
    # The two action slots already exist. Avoid altering shared battery icons
    # and text on unrelated units. Both native abilities are drone-specific.
    for col, (ability, effect, face, icon_src, key, vital, caption, sort) in enumerate(REPAIRS):
        cmd = _one(ship, f'.//LayoutButtons[@AbilCmd="{ability},Execute"]')
        assert (_field(cmd, 'Row'), _field(cmd, 'Column')) == ('2', str(col))
        cmd.set('Face', face)
        btn = deepcopy(entry('Button', 'CButton', icon_src))
        btn.set('id', face)
        for child in list(btn):
            if child.tag not in ('Icon', 'AlertIcon'):
                btn.remove(child)
        ET.SubElement(btn, 'Hotkey', value=key)
        data['Button'] = hulls.append(data['Button'], [_dump(btn)])
        action = entry('Abil', 'CAbilEffectTarget', ability)
        _one(action, 'CmdButtonArray[@index="Execute"]').set('DefaultButtonFace', face)
        assert _field(action, 'Effect') == effect
        _one(action, 'AINotifyEffect').set('value', effect)
        _one(action, 'TargetSorts/SortArray[@value="TSShieldsFraction"]').set('value', sort)
        needed = vital + 'NotFull'
        ET.SubElement(action, 'AutoCastValidatorArray', value=needed)
        replace('Abil', action)
        # The life channel used to stop whenever shields were full. Retain
        # the original energy drain, rate and all hull-specific upgrade links.
        channel = entry('Effect', 'CEffectCreateHealer', effect)
        _one(channel, f'ValidatorArray[@value="{needed}"]')
        _one(channel, 'PeriodicValidator').set('value', needed)
        if vital == 'Life':
            assert channel.find('RechargeVital') is None
            ET.SubElement(channel, 'RechargeVital', value='Life')
        assert _field(channel, 'RechargeVital') == vital
        assert _field(channel, 'DrainVital') == 'Energy'
        replace('Effect', channel)
        target = '生命值已满的友军回充护盾' if vital == 'Shields' else '受损的友军修复舰体'
        labels['Button/Name/' + face] = caption
        labels['Button/Tooltip/' + face] = (
            '持续消耗无人机的能量，为' + target + '。每秒恢复 '
            + f'<d ref="Effect,{effect},RechargeVitalRate"/> 点。<n/>'
            + '自动施放范围 15，手动施放范围 20。右键切换自动施放。')
        labels['Abil/Name/' + ability] = '支援无人机' + caption
        labels['Effect/Name/' + effect] = '支援无人机' + caption
    replace('Unit', ship)
    # PCC is private to the Command Carrier. Preserve every price and base
    # requirement, including the energy expansion needed for this purchase.
    buy = entry('Abil', 'CAbilResearch', 'AbilityBuyPCC')
    for index in ('Research2', 'Research7'):
        button = _one(buy, f'InfoArray[@index="{index}"]/Button')
        for flag in button.findall('Flags[@index="Hidden"]'):
            button.remove(flag)
    replace('Abil', buy)
    launch = entry('Button', 'CButton', 'RepairSupportDroneB2')
    _one(launch, 'AlertIcon').set('value', _field(launch, 'Icon'))
    replace('Button', launch)
    for cat, raw in data.items():
        ch[hulls.path(cat)] = raw
    text = hulls.gs.encode()
    ch[text] = _localized(ch.get(text) or ar.read_file(text), labels)
    verify(ch, ar)


def verify(ch, ar):
    def entry(cat, tag, name):
        return ET.fromstring(hulls.block(hulls.get(ch, ar, cat), tag, name))

    ship = entry('Unit', 'CUnit', DRONE)
    assert _one(ship, 'FlagArray[@index="Unselectable"]').get('value') == '0'
    text = ch[hulls.gs.encode()].decode('utf8')
    for ability, effect, face, _, key, vital, caption, sort in REPAIRS:
        _one(ship, f'AbilArray[@Link="{ability}"]')
        cmd = _one(ship, f'.//LayoutButtons[@AbilCmd="{ability},Execute"]')
        assert _field(cmd, 'Face') == face
        btn = entry('Button', 'CButton', face)
        assert _field(btn, 'Hotkey') == key
        assert f'Button/Name/{face}={caption}' in text
        action = entry('Abil', 'CAbilEffectTarget', ability)
        assert _field(action, 'Effect') == effect
        assert _one(action, 'CmdButtonArray').get('DefaultButtonFace') == face
        _one(action, f'TargetSorts/SortArray[@value="{sort}"]')
        for flag in ('AutoCast', 'AutoCastOn'):
            assert _one(action, f'Flags[@index="{flag}"]').get('value') == '1'
        assert (_field(action, 'Range'), _field(action, 'AutoCastRange')) == ('20', '15')
        channel = entry('Effect', 'CEffectCreateHealer', effect)
        assert _field(channel, 'RechargeVital') == vital
        assert _field(channel, 'PeriodicValidator') == vital + 'NotFull'
        assert _field(channel, 'RechargeVitalRate') == '18'
    buy = entry('Abil', 'CAbilResearch', 'AbilityBuyPCC')
    tech = _one(buy, 'InfoArray[@index="Research7"]')
    assert tech.get('Upgrade') == 'BuyProtossSupportDrone'
    assert tech.find('Button/Flags[@index="Hidden"]') is None
    bay = entry('Abil', 'CAbilArmMagazine', HANGAR)
    assert _field(bay, 'MaxCount') == '2'
    order = _one(bay, 'InfoArray[@index="Ammo1"]')
    assert order.get('Unit') == DRONE
    assert _one(order, 'Cooldown').get('TimeUse') == '60'
    for item, price in ((tech, ('750', '750', '2000')), (order, ('100', '100', '500'))):
        assert tuple(_one(item, f'{t}[@index="{k}"]').get('value') for t, k in
                     [('Resource', 'Minerals'), ('Resource', 'Vespene'), ('Vital', 'Energy')]) == price
