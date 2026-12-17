"""S003. Reconcile zhCN hints with the *existing* data, without editing game data."""
from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import hashlib
import re
import xml.etree.ElementTree as ET

import mpyq

KEY = b'zhCN.SC2Data\\LocalizedData\\GameStrings.txt'
BASE = Path(__file__).resolve().parents[2] / '投票修复版' / '星系舰队III纯净版.SC2Map'
D = Decimal


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def val(node, key):
    field = node.find(key) if node is not None else None
    return field.get('value') if field is not None else None


def short(n):
    return format(D(n).normalize(), 'f')


def ref(field, digits=2):
    return f'<d ref="{field}" precision="{digits}"/>'


def _plan(ar):
    def data(kind):
        file = ('Base.SC2Data\\GameData\\' + kind + 'Data.xml').encode()
        return {x.get('id'): x for x in ET.fromstring(ar.read_file(file)) if x.get('id')}

    units, weapons, research, buttons, effects, upgrades = map(
        data, ('Unit', 'Weapon', 'Abil', 'Button', 'Effect', 'Upgrade'))
    raw = ar.read_file(KEY)
    check(raw.startswith(b'\xef\xbb\xbf') and raw.endswith(b'\r\n'), 'Unexpected locale encoding')
    lines = raw.decode('utf-8-sig').split('\r\n')
    original = dict(row.split('=', 1) for row in lines if '=' in row)
    texts = original.copy()
    evidence = defaultdict(list)
    bp = 'Button/Tooltip/'
    wp = 'Weapon/Tip/'

    # Include only genuine research commands on a unit's card, following any
    # explicit CButton.Tooltip mapping before using the default catalog key.
    hosts = defaultdict(lambda: defaultdict(set))
    for ship, u in units.items():
        for cmd in u.findall('CardLayouts/LayoutButtons'):
            action, _, slot = cmd.get('AbilCmd', '').partition(',')
            face = cmd.get('Face')
            if not face or not slot.startswith('Research') or action not in research:
                continue
            entry = research[action].find('InfoArray[@index="' + slot + '"]')
            if entry is None or entry.get('Upgrade') not in upgrades:
                continue
            name = val(buttons.get(face), 'Tooltip') or bp + face
            hosts[name][ship].add(entry.get('Upgrade'))
    changes = defaultdict(lambda: defaultdict(list))
    for uid, item in upgrades.items():
        for e in item.findall('EffectArray'):
            changes[uid][e.get('Reference')].append((e.get('Operation', 'Add'), e.get('Value')))

    def added(uid, field):
        rows = changes[uid].get(field, ())
        if len(rows) == 1 and rows[0][0] == 'Add':
            return D(rows[0][1])
        return None

    def expect(key, uid, field, delta):
        check(any(uid in ids for ids in hosts[key].values()), ('unlinked research', key, uid))
        check(added(uid, field) == D(str(delta)), ('wrong upgrade amount', key, uid, field))
        evidence[key].append(f'{uid} · {field} 每级 {D(str(delta)):+f}')

    def sub(key, before, after):
        check(before in texts[key], (key, 'old text not found', before))
        texts[key] = texts[key].replace(before, after)

    # Weapon hints. Only single-owner tips with explicit catalog values.
    # Exclude reconstruction costs, damage cones, projectiles and charge costs.
    owners = defaultdict(list)
    for name, w in weapons.items():
        owners[val(w, 'Tip') or wp + name].append(name)

    fields = {
        'Cost.Vital[Energy]': ('能量消耗', '能量使用', '能量需求', 'Energy Cost', 'Energy Used'),
        'Cost.Vital[Life]': ('装甲消耗', '生命消耗', 'Life Used'),
        'MinimumRange': ('最小范围', '最小射程', '最短攻击距离', '最短射程', 'Minimum Range'),
        'Arc': ('射角',),
    }

    def read_weapon(w, attr):
        if attr.startswith('Cost.Vital'):
            vital = attr.split('[')[-1][:-1]
            return val(w, f'Cost/Vital[@index="{vital}"]')
        return val(w, attr)

    for key, group in sorted(owners.items()):
        if key not in texts or len(group) != 1:
            continue
        name = group[0]
        w = weapons[name]
        if name == 'HeavyPlasmaBatteryBC':
            # A second, unrelated missile block had four dangling references.
            check(val(w, 'DisplayEffect') == 'HeavyPlasmaCannonDamage'
                  and 'RagnarokMissiles' not in weapons and 'Weapon,RagnarokMissiles,' in texts[key], key)
            texts[key] = texts[key].split('<n/><n/><img ', 1)[0]
            evidence[key].append('DisplayEffect 为 HeavyPlasmaCannonDamage，删去不存在的 RagnarokMissiles 附段')
        for attr, labels in fields.items():
            raw_value = read_weapon(w, attr)
            if raw_value is None:
                continue
            value = D(raw_value)
            dynamic = ref('Weapon,' + name + ',' + attr, 0 if attr == 'Arc' else 2)
            # Preserve the original color wrappers and line breaks.
            pattern = (r'(?P<prefix>(?:^|<n/>)-?\s*)(?P<title>' + '|'.join(labels) +
                       r')\s*[:：]?\s*(?P<color><c [^>]*>)?(?P<amount>\d+(?:\.\d+)?)'
                       r'(?=(?:</c>)?(?:<n/>|/360|°|$))')

            def literal(match):
                was = match['amount']
                if abs(D(was) - value) <= (D('0.1') if attr == 'Arc' else 0):
                    return match[0]
                evidence[key].append(f'Weapon,{name},{attr} 原标 {was}，基值 {short(value)}，改为实时读取')
                label = '射角' if attr == 'Arc' else '最小射程' if attr == 'MinimumRange' else labels[0]
                return match['prefix'] + label + '　' + (match['color'] or '') + dynamic

            texts[key] = re.sub(pattern, literal, texts[key])
            for source in re.findall(r'Weapon,(\w+),' + re.escape(attr) + r'(?=")', texts[key]):
                if source == name:
                    continue
                before = read_weapon(weapons.get(source), attr)
                if before is not None and D(before) == value:
                    continue
                evidence[key].append(f'{attr} 从 {source}（{before or "未定义"}）指回 {name}（{short(value)}）')
                sub(key, 'Weapon,' + source + ',' + attr, 'Weapon,' + name + ',' + attr)
        if key in evidence:
            for eng, chinese in (
                ('Heavy Weapon', '重型武器'), ('Anti Capital', '反旗舰'),
                ('High Damage', '高伤害'), ('Low Projectile Health', '弹体耐久较低'),
                ('Medium Weapon', '中型武器'), ('General Purpose', '通用武器'),
                ('All Purpose', '通用武器'), ('Special Target Lock On System', '专用目标锁定系统'),
                ('1 Battery', '单组炮台'), ('1x Batteries', '单组炮台'),
                ('Minimal Range ', '最小射程　'), ('Maximum Arc ', '最大射角　'),
                ('Energy Cost ', '能量消耗　'), ('Hull Usage ', '船体消耗　'),
            ):
                texts[key] = texts[key].replace(eng, chinese)
            if name == 'GattlingArtillery':
                check(read_weapon(w, 'Cost.Vital[Life]') == '150', name)
                texts[key] += '<n/>-装甲消耗　' + ref('Weapon,GattlingArtillery,Cost.Vital[Life]')
                evidence[key].append('Cost.Vital[Life] 基值 150，补充实时装甲消耗')

    # Movement uses the specific research and ship, even for a shared button.
    # Do not claim an unverified turning-speed bonus from another research.
    for key in sorted(hosts):
        text = original.get(key, '')
        if '最大速度:' not in text and '移动速度:' not in text:
            continue
        if 'Unit,' not in text or ',Speed"' not in text and ',TurningRate"' not in text:
            continue
        if not any(token in key for token in ('SpeedExpoUpg', 'EnginesExpoUpg', 'IonEngines', 'GravitonEngines')):
            continue
        pairs = []
        for ship, uids in sorted(hosts[key].items()):
            if len(uids) != 1:
                continue
            uid = next(iter(uids))
            bonuses = []
            for field, title in [('Speed', '最大速度'), ('TurningRate', '转向速度')]:
                target = f'Unit,{ship},{field}'
                d = added(uid, target)
                if d is None or val(units[ship], field) is None:
                    continue
                bonuses.append((target, title, short(d)))
            if bonuses:
                pairs.append((ship, uid, bonuses))
        if not pairs:
            continue
        # Preserve hints already matching all directly identified additions.
        if len(pairs) == 1:
            ship, uid, bonuses = pairs[0]
            numbers = re.findall(r'<d ref="(Unit,\w+,\w+)"[^>]*/>\+(\d+(?:\.\d+)?)', text)
            printed = {f: D(n) for f, n in numbers}
            if all(printed.get(f) == D(d) and name in text for f, name, d in bonuses):
                continue
        rows = []
        for ship, uid, bonuses in pairs:
            title = original.get('Unit/Name/' + ship, ship)
            title = re.sub('<[^>]*>', '', title).split('(')[0].strip()
            if ship == 'PrimalViperPackAlpha':
                title = '原始飞蛇群'
            if len(pairs) > 1:
                rows.append('<c val="FFFF00">' + title + '</c>')
            for f, label, d in bonuses:
                rows.append(label + '　' + ref(f, 3) + '，每级 +' + d)
                evidence[key].append(uid + ' · ' + f + ' +' + d)
            # The main Terran research increases speed, acceleration and
            # deceleration. Keep current turn rate, without attributing a
            # different upgrade's increase to this one.
            if len(bonuses) == 1 and bonuses[0][0].endswith(',Speed') and '转向速度:' in text:
                if val(units[ship], 'TurningRate') is not None:
                    rows.append('当前转向速度　' + ref('Unit,' + ship + ',TurningRate', 2))
        texts[key] = '<n/>'.join(rows)

    # Direct research values. A single unchanged command maps to a single
    # explicit CUpgrade.EffectArray per property in every case below.
    for button, obj, attr, was, now in (
        ('MechEnginesExpoUpgMMSV', 'Unit,MechMadScienceVessel', 'Speed', '0.07', '0.075'),
        ('ProtossVoidInfernoUpg', 'Effect,VoidInfernoDamage', 'Amount', '200', '20'),
        ('ProtossOverflowingVehemenceUpg', 'Behavior,OverflowingVehemenceProtoss', 'Duration', '3', '1.5'),
        ('PsiInterferencefield_UP', 'Effect,PsiInterferenceEM', 'Amount', '2', '1'),
        ('TerranGattlingBatteryUpgADD', 'Effect,GattlingShellAoEDamage', 'Amount', '4', '7'),
        ('TerranMicroPenetratorTorpedosUpg', 'Effect,MicroPenetratorTorpedoMissileDamage', 'Amount', '8', '9'),
        ('TerranSyrexMissileUpg', 'Effect,SyrexMissileDamage', 'Amount', '5', '6'),
        ('TerranWarpSyrexMissileUpgAHR', 'Effect,WarpSyrexMissileDamage', 'Amount', '6', '5'),
        ('ZergCorruptionStreamUpg', 'Effect,CorruptionStreamDamage', 'Amount', '10', '20'),
        ('ZergCorruptionToxinsUpg', 'Effect,BalefireCloudDamage', 'Amount', '3', '2'),
        ('TerranMissileAcceleratorSystemUpgALBT', 'Effect,SyrexNyxMissile', 'Amount', '4', '3'),
        ('MechGaryAuraLinUpg', 'Effect,EnergyT', 'VitalArray[Energy].Change', '1', '0.5'),
    ):
        key = bp + button
        if key in evidence:
            continue
        targets = set().union(*hosts[key].values())
        check(len(targets) == 1, key)
        target = obj + ',' + attr
        expect(key, targets.pop(), target, now)
        pattern = r'(<d ref="' + re.escape(target) + r'"[^>]*/>(?:</c>)?(?:<c [^>]*>)?)\+' + re.escape(was) + r'(?![\d.])'
        new, n = re.subn(pattern, lambda m: m[1] + '+' + now, texts[key])
        check(n == 1, (key, 'unrecognized increment', texts[key]))
        texts[key] = new

    key = bp + 'MechGaryAuraLinUpg'
    expect(key, 'ZergALLLinearUpgrade2', 'Behavior,Gary_Blue_Field,Modification.MoveSpeedMultiplier', '0.003')
    sub(key, '>+0.5%</c>', '>+0.3 个百分点</c>')
    sub(bp + 'TerranMissileAcceleratorSystemUpgALBT', '</c>+<c val="FFFF00">+', '</c><c val="FFFF00">+')

    key = bp + 'ProtossGravitonBeamEmmiterUpg'
    check(units['Lancer'].find('WeaponArray[@Link="GravitonBeamEmmiterDCMLCR"]') is not None, key)
    dmg = val(weapons['GravitonBeamEmmiterDCMLCR'], 'DisplayEffect')
    check(dmg == 'GravitonBeamEmmiterDamageDCMLCR', key)
    expect(key, 'ProtossALLLinearUpgrade2', f'Effect,{dmg},Amount', 3)
    texts[key] = '引力光束伤害　' + ref(f'Effect,{dmg},Amount') + '，每级 +3'

    key = bp + 'ProtossHyperVelocityVoidDisrupterArtilleryUpg'
    rows = []
    for idx, ship, obj in [('3', 'Annihilator', 'HyperVelocityVoidPlasmaDamageB'),
                           ('4', 'LhassirForgeCannonPlatform', 'HyperVelocityVoidPlasmaDamage')]:
        uid = 'ProtossALLLinearUpgrade' + idx
        check(uid in hosts[key][ship], key)
        expect(key, uid, f'Effect,{obj},Amount', 180)
        expect(key, uid, f'Effect,{obj},ShieldFactor', '0.0024')
        name = re.sub('<[^>]*>', '', original['Unit/Name/' + ship]).split('(')[0]
        rows.append(name + '伤害　' + ref(f'Effect,{obj},Amount') + '，每级 +180')
    texts[key] = '<n/>'.join(rows) + '<n/>对护盾伤害系数每级 +0.24 个百分点。'

    key = bp + 'TerranSystemRedundancyProtocolUpgMediumIDES'
    check(set(hosts[key]) == {'ImperialHeavyBattlecruise'}, key)
    for attr, amount in [('LifeMax', 90), ('ShieldsMax', 75), ('LifeArmor', 1),
                         ('ShieldRegenRate', 1), ('ShieldArmor', 1), ('LifeRegenDelay', '-0.15')]:
        expect(key, 'TerranALLLinearUpgrade8A', 'Unit,ImperialHeavyBattlecruise,' + attr, amount)
    sub(key, 'Unit,ImperialBattlecruiser,', 'Unit,ImperialHeavyBattlecruise,')
    sub(key, '针对较高伤害的装甲减免:', '重伤时的装甲系数　')
    sub(key, '针对极高伤害的装甲减免:', '濒危时的装甲系数　')

    key = bp + 'TerranNetworkHackUpg'
    rows = ['干扰持续时间　' + ref('Behavior,NetworkHackTerran,Duration') + '秒，每级 +0.5 秒']
    for race in ('Terran', 'Protoss', 'Zerg'):
        f = 'Behavior,NetworkHack' + race
        expect(key, 'TerranALLLinearUpgrade3', f + ',Duration', '0.5')
        expect(key, 'TerranALLLinearUpgrade3', f + 'Heroic,Modification.AttackSpeedMultiplier',
               '-0.004' if race == 'Terran' else '-0.002')
        expect(key, 'TerranALLLinearUpgrade3', f + 'Heroic,Modification.RangedWeaponRange',
               '-0.002' if race == 'Terran' else '-0.001')
        if race != 'Zerg':
            tag = '人类英雄' if race == 'Terran' else '星灵和异虫英雄'
            rows.append(tag + '受到的影响（每级）')
            speed, distance = ('0.4', '0.002') if race == 'Terran' else ('0.2', '0.001')
            rows.append('攻速系数 −' + speed + ' 个百分点，远程射程 −' + distance)
    texts[key] = '<n/>'.join(rows)

    for name in ('TerranCloakFieldBORUpg', 'TerranCloakFieldBOCUpg'):
        key = bp + name
        f = 'Behavior,CloakBOR,Modification.VitalRegenArray[Energy]'
        expect(key, 'TerranALLLinearUpgrade3', f, '0.5')
        texts[key] = '隐形时每秒消耗能量　' + ref('0-' + f, 2) + '，每级减少 0.5'
        if name.endswith('BOCUpg'):
            texts[key] += '<n/>导弹隐形持续时间　' + ref('Behavior,CloakBOCSyrex,Duration') + '秒'

    # Keep the colored, live projectile/ability values and replace arithmetic
    # expressions or annotations that disagree with the matching upgrade.
    for name, damage, missile, delta in (
        ('MechPlasmaLinUpg', 'MechPlasmaDamage', '', 0),
        ('TerranHeavyHighVelocityPlasmaBatteryUpg', 'HeavyHighVelocityPlasmaCannonDamage', 'TerranHeavyHighVelocityPlasma', 20),
        ('TerranHeavyHighVelocityPlasmaBatteryUpgHC1', 'HeavyHighVelocityPlasmaCannonDamage', 'TerranHeavyHighVelocityPlasma', 20),
        ('TerranHeavyHighVelocityPlasmaBatteryUpgTImp', 'HeavyHighVelocityPlasmaCannonDamage', 'TerranHeavyHighVelocityPlasma', 20),
        ('TerranHighVelocityPlasmaBatteryUpg', 'HighVelocityPlasmaDamage', 'TerranHighVelocityPlasma', 10),
        ('TerranHyperVelocityYamatoCannonUpg', 'HyperVelocityYamatoCannonDamage', 'TerranHyperVelocityYamatoMissile', 50),
        ('TerranLaserBatteryUpgIBC', 'MediumLaserBatteryDamageRED', '', 0),
        ('TerranOverchargedYamatoCannonUpgrade', 'OverchargedYamatoCannonDamage', 'TerranOverchargedYamatoMissile', 300),
        ('TerranTerminatusMissilesUpgIDES', 'TerminatusPlasmaJetDamage', 'TerranTerminatusPlasmaJetMissile', 200),
        ('TerranYamatoCannonUpgrade', 'YamatoCannonDamage', 'TerranYamatoMissile', 200),
    ):
        key = bp + name
        targets = set().union(*hosts[key].values())
        check(len(targets) == 1, (name, targets))
        uid = targets.pop()
        field = 'Effect,' + damage + ',ShieldFactor'
        expect(key, uid, field, '0.0024')
        parts = texts[key].split('<n/>')
        for i, line in enumerate(parts):
            if 'ShieldFactor' in line:
                parts[i] = '-对护盾伤害系数：<c val="FFFF00">' + ref(field + '*100+100', 2) + '%</c>，每级 +0.24 个百分点'
            if missile and 'Unit,' + missile + ',LifeMax' in line:
                expect(key, uid, 'Unit,' + missile + ',LifeMax', delta)
                parts[i] = re.sub(r'>\+[\d.]+%</c>', f'>每级 +{delta}</c>', line)
            if 'AreaArray[' in line and 'Radius' in line and '+0.5%' in line:
                if 'HighVelocityPlasmaDamage,AreaArray[2]' in line:
                    check(len(effects['HighVelocityPlasmaDamage'].findall('AreaArray')) == 2, key)
                    line = line.replace('HighVelocityPlasmaDamage,AreaArray[2]', 'HighVelocityPlasmaDamage,AreaArray[1]')
                    evidence[key].append('HighVelocityPlasmaDamage 实有两圈，外圈从索引 2 改读 1')
                radius = re.search(r'Effect,\w+,AreaArray\[\d+\].Radius', line)[0]
                radius_step = added(uid, radius)
                if radius_step:
                    evidence[key].append(f'{uid} · {radius} 每级 +{short(radius_step)}')
                    line = line.replace('+0.5%', '+' + short(radius_step))
                else:
                    line = re.sub(r'\((?:最大)?(?:路径伤害半径|溅射范围|溅射半径)[:：]\s*(<c [^>]+>)?\+0\.5%(?:</c>)?\s*\)', '', line)
                    line = line.replace('+0.5%', '见当前值')
                if 'HeavyHighVelocityPlasmaCannonFireTrailDamage' in line:
                    expect(key, uid, 'Effect,HeavyHighVelocityPlasmaCannonFireTrailDamage,Amount', 6)
                    line = line.replace('>+7<', '>+6<')
                parts[i] = line
            if '灼烧时长' in line:
                if 'HeavyHighVelocityPlasma' in name:
                    line = line.replace('TerranPlasmaBurnEffect,', 'TerranPlasmaBurnEffectLarge,')
                attr = re.search(r'Behavior,\w+,Duration', line)[0]
                amount = added(uid, attr)
                if amount:
                    evidence[key].append(f'{uid} · {attr} 每级 +{short(amount)} 秒')
                line = line.replace('+-', '±')
                parts[i] = (line.replace('+1%', f'，每级 +{short(amount)} 秒') if amount
                            else line.replace('<c val="FFFF00">+1%</c>', ''))
            if '弹速:' in line or '导弹速度:' in line:
                line = line.replace(' by ', ' ')
                if uid == 'TerranALLLinearUpgrade5':
                    parts[i] = line.replace('<c val="FFFF00">+0.5%</c>', '')
                else:
                    speed_field = re.search(r'Behavior,\w+,Modification\.TimeScale', line)[0]
                    expect(key, uid, speed_field, '0.005')
                    parts[i] = line.replace('+0.5%', '，每级增加基础弹速的 0.5%')
            if 'Unit,TerranTerminatusMissileAMKIII,LifeArmor' in line:
                expect(key, uid, 'Unit,TerranTerminatusMissileAMKIII,LifeArmor', 1)
                parts[i] = line.replace('>1</c>', '>+1</c>')
            if 'Abil,OverchargedYamatoCannon,Cost' in line:
                attribute = re.search(r'Abil,OverchargedYamatoCannon,Cost\[0\].Vital\[\w+\]', line)[0]
                check(not changes[uid].get(attribute), key)
                parts[i] = re.sub(r'<c [^>]+>\+\d+</c>', '', line)
                evidence[key].append(f'{uid} 未调整 {attribute}，仅显示现值')
        texts[key] = '<n/>'.join(parts).replace('>每级 +', '>，每级 +').replace(' ，每级', '，每级')
        if name == 'TerranHyperVelocityYamatoCannonUpg':
            for ability in ('HyperVelocityYamatoCannon', 'HyperVelocityYamatoCannon2', 'HyperVelocityYamatoCannonIPOA'):
                for resource, amount in [('Energy', 5), ('Life', 15)]:
                    expect(key, uid, f'Abil,{ability},Cost[0].Vital[{resource}]', amount)
            sub(key, '>+45</c>', '>+15</c>')
            sub(key, '>+10</c>', '>+5</c>')
        if name == 'TerranLaserBatteryUpgIBC':
            expect(key, uid, 'Weapon,LaserBatteryIBC,Cost.Vital[Energy]', '0.05')
            sub(key, '>+1%</c>', '>+0.05</c>')

    updates = {k for k in original if texts[k] != original[k]}
    check(updates == set(evidence), ('unverified changes', updates ^ set(evidence)))
    edited = []
    for row in lines:
        key = row.partition('=')[0]
        if key in updates:
            check(row == key + '=' + original[key], ('duplicate key', key))
            after = texts[key]
            check(not re.search(r'[\r\n\x00]', after), key)
            check(after.count('<c ') == after.count('</c>'), ('unbalanced color', key))
            check('100(Effect,' not in after and '见当前值</c></c>' not in after, key)
            edited.append(key + '=' + after)
        else:
            edited.append(row)
    result = '\r\n'.join(edited).encode('utf-8-sig')
    check(len(result) < 1_982_109, ('localization budget', len(result)))
    return result, evidence, original, texts


def apply(ar: mpyq.MPQArchive) -> dict[bytes, bytes]:
    """The only changed archive entry is the zhCN localized text table."""
    return {KEY: _plan(ar)[0]}


def verify():
    ar = mpyq.MPQArchive(str(BASE))
    try:
        before = ar.read_file(KEY)
        after, evidence, original, texts = _plan(ar)
        check(apply(ar) == {KEY: after}, 'non-deterministic edit')
    finally:
        ar.file.close()
    oldrows, newrows = before.splitlines(), after.splitlines()
    check(len(oldrows) == len(newrows), 'line count changed')
    changed = [(i, a.split(b'=', 1)[0].decode('utf8')) for i, (a, b) in
               enumerate(zip(oldrows, newrows), 1) if a != b]
    check(len(changed) == len(evidence) and set(k for _, k in changed) == set(evidence), 'line verification')
    weapon_count = sum(k.startswith('Weapon/') for k in evidence)
    result = [
        '# S003 简中效果说明逐项核对', '',
        '仅修改简中 GameStrings.txt，不调整单位、武器、技能、升级或脚本。',
        '', '基准为投票修复版的星系舰队III纯净版。', '',
        f'- 地图 SHA-256 为 `{hashlib.sha256(BASE.read_bytes()).hexdigest()}`。',
        f'- 简中条目由 {len(before):,} 字节变为 {len(after):,} 字节，较已有 1,982,109 字节的参照文件小 {1_982_109-len(after):,} 字节。此参照值不代表国服公布的上限。',
        f'- 修改 {len(changed)} 行，其中武器提示 {weapon_count} 行，技能及研究提示 {len(changed)-weapon_count} 行。其他行逐字节保留，换行、编码、键顺序不变。',
        f'- 输出文本 SHA-256 为 `{hashlib.sha256(after).hexdigest()}`。连续生成两次结果相同。',
        '', '## 验证方法', '',
        '在工作区根目录运行 `python work/fleet/textfix.py`，Python 搜索路径需包含 mpyq。脚本只读取基准包并更新此报告。'
        '武器按 WeaponData 中的 Tip、Cost、MinimumRange、Arc 核对。研究从 UnitData 命令卡追至 AbilData 的 InfoArray.Upgrade，再核对 UpgradeData 目标字段和加法值。'
        '同一提示涉及多个可核实舰型时分别列值。表中基值用于核对，游戏内使用动态引用时会随研究变化。'
        '数值表示单条数据的增量，最终伤害还会受到装甲、护盾等因素影响。', '',
        '本轮为归档和目录静态验证，未启动客户端，未逐个检查面板渲染或所有模式下的可用性。未推断没有明确归属的召唤物费用、范围扇区或被动叠加效果。', '',
        '## 通过的检查', '',
        '| 原文件行 | 文本键 | 数据依据 |', '|---:|---|---|'
    ]
    for i, k in changed:
        result.append(f'| {i} | `{k}` | ' + '<br>'.join(dict.fromkeys(evidence[k])) + ' |')
    Path(__file__).with_name('evidence_text.md').write_text('\n'.join(result) + '\n', 'utf8')
    print(len(changed), 'lines,', weapon_count, 'weapon tips,', len(before), '->', len(after), 'bytes')


if __name__ == '__main__':
    verify()
