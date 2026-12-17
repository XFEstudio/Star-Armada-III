"""Attach the 15 test-hull descriptions to their own passive help slots.

Called after fleet.hulls.strings. Reuses the new SA3Fxx buttons exactly, so the
trial picker and help page agree on the title, icon and text. No training
button or requirement is added to a command card here.
"""
from __future__ import annotations

from pathlib import Path
import re
from xml.etree import ElementTree as ET

from fleet import hulls

GS = br'zhCN.SC2Data\LocalizedData\GameStrings.txt'
SMOKE = 'ElectricSmokeShellAbilityBOBC'
BASICS = {
    2: 'BasicsBattlecruiser', 3: 'BasicsAdvancedScienceVessel',
    4: 'BasicsAdvancedScienceVessel', 6: 'BasicsMorrosHeavyCarrier',
    7: 'BasicsHeavyBattlecruiser', 10: 'BasicsLiberator',
    12: 'BasicsDreadnought', 13: 'BasicsHeavyBattlecruiser',
    14: 'BasicsHeavyBattlecruiser',
}


def _check(ok, message):
    if not ok:
        raise ValueError(message)


def _table(raw):
    return dict(s.split('=', 1) for s in raw.decode('utf-8-sig').splitlines() if '=' in s)


def _get(node, key):
    if key in node.attrib:
        return node.get(key)
    item = node.find(key)
    return item.get('value') if item is not None else None


def _slot(menu):
    return [x for x in menu.findall('LayoutButtons')
            if _get(x, 'Row') == '0' and _get(x, 'Column') == '3']


def _replace(buffer, src, dst):
    _check(buffer.count(src) == 1, 'Ambiguous edit ' + str(src[:72]))
    return buffer.replace(src, dst, 1)


def _patch(unit, i, face):
    original = ET.fromstring(unit)
    name = original.get('id')
    old = _get(original, 'Description')
    _check(old and old.startswith('Button/Tooltip/'), name)
    before = ('<Description value="' + old + '"/>').encode()
    after = ('<Description value="Button/Tooltip/' + face + '"/>').encode()
    edited = _replace(unit, before, after)
    menu = original.find('CardLayouts[@CardId="0002"]')
    _check(menu is not None, name)
    slots = _slot(menu)
    pattern = br'<CardLayouts CardId="0002">.*?</CardLayouts>'
    block, = re.findall(pattern, edited, re.S)
    target = f'<LayoutButtons Face="{face}" Type="Passive" Row="0" Column="3"/>'.encode()
    if i in BASICS:
        _check(len(slots) == 1 and slots[0].get('Type') == 'Passive'
               and slots[0].get('Face') == BASICS[i], name)
        old_button = target.replace(face.encode(), BASICS[i].encode(), 1)
        changed = _replace(block, old_button, target)
    else:
        _check(not slots, 'Occupied help position on ' + name)
        changed = _replace(block, b'</CardLayouts>', b'    ' + target + b'\r\n        </CardLayouts>')
    edited = _replace(edited, block, changed)

    # In addition to the byte-restricted edit, verify the full catalog node,
    # including every ability, submenu, charge, stat and channel reference.
    expected = original
    expected.find('Description').set('value', 'Button/Tooltip/' + face)
    if slots:
        slots[0].set('Face', face)
    else:
        menu.append(ET.fromstring(target))
    left = ET.canonicalize(ET.tostring(expected, encoding='unicode'), strip_text=True)
    right = ET.canonicalize(edited, strip_text=True)
    _check(left == right, 'Unexpected mutation on ' + name)
    return edited


def apply(changes, ar) -> None:
    raw = changes.get(GS) or ar.read_file(GS)
    labels = _table(raw)
    units = hulls.get(changes, ar, 'Unit')
    buttons = hulls.get(changes, ar, 'Button')
    abils = hulls.get(changes, ar, 'Abil')
    yard = ET.fromstring(hulls.block(abils, 'CAbilTrain', 'SA3TestYard'))
    for i, ship in enumerate(hulls.keys, 1):
        face = 'SA3F%02d' % i
        info = yard.find(f'InfoArray[@index="Train{i}"]')
        _check(info is not None and _get(info, 'Unit') == ship and
               info.find('Button').get('DefaultButtonFace') == face, ship)
        btn = ET.fromstring(hulls.block(buttons, 'CButton', face))
        icon = _get(btn, 'Icon')
        _check(icon and icon == _get(btn, 'AlertIcon') == _get(btn, 'TooltipImage'), face)
        _check(labels.get('Button/Name/' + face, '').endswith(hulls.names[i-1])
               and labels.get('Button/Tooltip/' + face, '').strip(), face)
        original = hulls.block(units, 'CUnit', ship)
        units = _replace(units, original, _patch(original, i, face))

    # This is a reload command, separate from LaunchElectricSmokeShell.
    smoke = ET.fromstring(hulls.block(buttons, 'CButton', SMOKE))
    icon = _get(smoke, 'Icon')
    _check(icon and _get(smoke, 'AlertIcon') == icon and ar.read_file(icon.encode())[:4] == b'DDS ', SMOKE)
    _check(smoke.find('Name') is None and smoke.find('Tooltip') is None, SMOKE)
    ship = ET.fromstring(hulls.block(units, 'CUnit', 'BlackOpSMinotaurBattlecruiser'))
    button = ship.find(f'CardLayouts/LayoutButtons[@Face="{SMOKE}"]')
    _check(button is not None and button.get('AbilCmd') == 'TrainAmmoReloadBOBC,Train1', SMOKE)
    ability = ET.fromstring(hulls.block(abils, 'CAbilTrain', 'TrainAmmoReloadBOBC'))
    slot = ability.find('InfoArray[@index="Train1"]')
    charge = slot.find('Charge')
    _check(slot.get('Effect') == 'ApplyAmmoReloadingStandardBOBC'
           and _get(charge, 'Link') == 'TrainAmmoReloadBOBCElectricSmokeShell'
           and _get(charge, 'CountUse') == '-3' and _get(charge, 'CountMax') == '9', SMOKE)
    additions = {
        'Button/Name/' + SMOKE: '装填带电烟幕弹',
        'Button/Tooltip/' + SMOKE: '补充带电烟幕弹的可用次数。每次装填 3 发，最多储存 9 发。',
    }
    _check(not set(labels).intersection(additions), 'Electric smoke keys already exist')
    _check(raw.endswith(b'\r\n'), 'Expected CRLF table')
    new = raw + ''.join(k + '=' + s + '\r\n' for k, s in additions.items()).encode('utf8')
    _check(len(new) + 15 < 1_990_000, 'Check localization budget for test hulls')
    ET.fromstring(units)
    changes[hulls.path('Unit')] = units
    changes[GS] = new


def verify():
    from fleet import textfix
    ar = hulls.src()
    try:
        changes = textfix.apply(ar)
        icons = hulls.apply(changes, ar)
        before = changes.copy()
        apply(changes, ar)
        uk = hulls.path('Unit')
        _check({k for k in changes if changes[k] != before[k]} == {GS, uk}, 'Unexpected changed files')
        # Replacing the affected hull blocks with their original bytes must
        # reproduce the exact pre-patch Unit XML including the three shipyards.
        restored = changes[uk]
        entries = []
        for i, ship in enumerate(hulls.keys, 1):
            prior = hulls.block(before[uk], 'CUnit', ship)
            patched = hulls.block(changes[uk], 'CUnit', ship)
            restored = _replace(restored, patched, prior)
            face = 'SA3F%02d' % i
            unit = ET.fromstring(patched)
            slots = _slot(unit.find('CardLayouts[@CardId="0002"]'))
            _check(len(slots) == 1 and slots[0].get('Face') == face and
                   slots[0].get('Type') == 'Passive' and slots[0].get('AbilCmd') is None, face)
            _check(_get(unit, 'Description') == 'Button/Tooltip/' + face, face)
            icon = _get(ET.fromstring(hulls.block(changes[hulls.path('Button')], 'CButton', face)), 'Icon')
            _check(icon.replace('\\', '/') == icons[i-1], 'Icon mismatch ' + face)
            old = _get(ET.fromstring(prior), 'Description').split('/')[-1]
            entries.append(f'| {face} | {hulls.names[i-1]} | {old} | {BASICS.get(i, "空位")} | {icon.split(chr(92))[-1]} |')
        _check(restored == before[uk], 'Unrelated unit edits')
        _check(changes[GS].startswith(before[GS]), 'Unexpected existing text change')
        size = len(changes[GS])
        report = [
            '# 试舰说明及按钮核对', '',
            '以投票修复版为基准，在内存中依次应用 S003 文本、试舰配置和说明补丁。下表按 SA3TestYard 的实际训练顺序核对舰种、名称、图标、单位说明及帮助菜单。',
            '', '15 艘舰的 Description 均指向本舰 Button/Tooltip/SA3Fxx。原先已有 1 项正确，另 14 项重新指向。'
            '命令卡 0002 第 0 行第 3 列的 9 个旧说明换成本舰说明，其余 6 处空位增补同类被动帮助。帮助图标和名称直接复用对应试舰按钮。'
            '没有添加可操作指令。旧的共享介绍、各族基础指南、造舰选项、冷却、费用及解锁条件保持原样。', '',
            '| 按钮 | 舰名 | 原说明后缀 | 原被动按钮 | 与试舰菜单一致的图标 |',
            '|---|---|---|---|---|', *entries, '',
            '黑色行动阿尔忒弥斯的 ElectricSmokeShellAbilityBOBC 补齐“装填带电烟幕弹”标题及说明。'
            'TrainAmmoReloadBOBC 的 Train1 连接 ApplyAmmoReloadingStandardBOBC，充能消耗为 −3，上限为 9。图标沿用地图内带电烟幕弹 DDS，已核对文件头。',
            '', '逐舰比较 XML，允许的差异仅为说明引用和被动帮助按钮。还原这 15 个区块后 UnitData.xml 与补丁前逐字节一致。'
            '三个原基地的 F02、F14、F15 旧入口及全部能力与升级表均未改动。'
            f'此组合的简中表为 {size:,} 字节，另加 15 字节发布标记后为 {size + 15:,} 字节。', '',
            '本次核对不包含其他并行补丁。图标路径的一致性已核实，外部依赖中的纹理是否正常渲染仍需游戏内确认。'
        ]
        Path(__file__).with_name('evidence_descriptions.md').write_text('\n'.join(report) + '\n', 'utf8')
        print('Verified 15 descriptions and passive help entries.', size, '+ 15 bytes')
    finally:
        ar.file.close()


if __name__ == '__main__':
    verify()
