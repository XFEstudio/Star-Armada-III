"""Small, explicit set of command-card and HUD localization fixes."""
import re


_NAMES = {
    'Button/Name/TerranSensorProbeMissileActive': '人类 探测导弹',
    # The researched tech names follow the Chinese names on their own buttons.
    'Upgrade/Name/AbilityBuyTrancendent': '机械异虫 超越极限',
    'Upgrade/Name/AbilityBuyMechWarpDrive': '机械异虫 折跃驱动器',
    'Upgrade/Name/AbilityBuyTimeAcceleration': '机械异虫 金属机能加速',
    'Upgrade/Name/AbilityBuyMakeMechScrap': '机械异虫 机械零件合成',
    'Upgrade/Name/HighSpeedRecycle': '机械异虫 超快速回收',
    'Upgrade/Name/AbilityBuyMechYamato': '机械异虫 斯台特曼炮',
    'Upgrade/Name/BuyAbilityMehcPlates': '机械异虫 几丁钛合金装甲',
    'Upgrade/Name/ProtossTYPAbilityCondensedDisintegration': '星灵 高凝瓦解',
    # Visible weapons, using the existing ship, craft and ability terminology.
    'Weapon/Name/LaunchGriffinABSA': '格里芬战机 ABS A (<c val="FFFF00">战机</c>)',
    'Weapon/Name/LaunchGriffinHACA': '格里芬战机 HAC A (<c val="FFFF00">战机</c>)',
    'Weapon/Name/LaunchPriateWraitDummy': '海盗怨灵战机(<c val="FFFF00">战机</c>)',
    'Weapon/Name/LaunchPirateJackalKRAC': '狐狼轰炸机(<c val="FFFF00">战机</c>)',
    'Weapon/Name/DummyTwinParticleBeamCannonBOC': '双联装粒子光束炮(<c val="FFFF00">特殊</c>)',
    'Weapon/Name/DummySmallRailgunArtilleryBOP': '小型磁轨炮(<c val="FFFF00">特殊</c>)',
    'Weapon/Name/EMShockSpiltMissile': '分裂式EM冲击导弹(<c val="FFFF00">特殊</c>/<c val="FFFF00">反能量</c>)',
    'Weapon/Name/GVSRader': 'G.V.S 雷达',
    'Weapon/Name/GVSRader2': '净化炮台',
}

_BAD_BREAKS = """
ContainmentProcedure2 ProtossHullReinforcement2 ProtossNanoQuantumCoreUpg
ProtossWarpSpaceFeedback TerranNuclearMaterialsExpoUpgMNT TerranNuclearMaterialsExpoUpgNA
TerranNuclearMaterialsExpoUpgSMNT TerranNuclearMaterialsExpoUpgWT
TerranVoidReactorExpoUpgMassive ZergDissectorClawsUpg
""".split()

_BAD_COLORS = """
BladeofSlaynAbility BuildFleetCommandModule BuildPrototypeBattleShip BuildPurifierCommandCarrier
MaterConversionReactorKMS MechPlasmaLinUpg TerranBasicsKineticAmmunationandReload
TerranGaussBatteryUpgIBC TerranHeavyGaussBatteryMKIIUpgBOP TerranHeavyHighVelocityPlasmaBatteryUpgHC1
TerranHeavyHighVelocityPlasmaBatteryUpgTImp TerranHighVelocityPlasmaBatteryUpg
TerranHyperGaussBatteryUpg TerranHyperVelocityYamatoCannonUpg TerranLaserBatteryUpgIBC
TerranTerminatusMissilesUpgIDES TerranYamatoCannonUpgrade GambleoftheScumAbility
MineralCrystal22 ProtossPsionicAlterationFieldUpg SoulBondAbility ZergBladeoftheSwarm
DevourerAcidinfo Passiveincomeinfo
""".split()


def _balanced(value: str) -> str:
    """Keep nested colors. Drop only unmatched end tags and close open spans."""
    depth = 0

    def span(match):
        nonlocal depth
        if match.group() == '</c>':
            if not depth:
                return ''
            depth -= 1
        else:
            depth += 1
        return match.group()

    value = re.sub(r'<c val="[^"]+">|</c>', span, value.replace('<c/>', '</c>'))
    return value + '</c>' * depth


def apply(t: dict[str, str]) -> None:
    prefix = 'Button/Tooltip/'
    for key, name in _NAMES.items():
        if key in t:
            t[key] = name
    for suffix in _BAD_BREAKS:
        key = prefix + suffix
        t[key] = re.sub(r'<(?:n|N/|/n|n /)>', '<n/>', t[key])
    for suffix in _BAD_COLORS:
        key = prefix + suffix
        value = t[key]
        if suffix == 'Passiveincomeinfo':
            value = value.replace('</c><n/><c val="FFFFFF">- 高能瓦斯', '</c></c><n/><c val="FFFFFF">- 高能瓦斯')
        t[key] = _balanced(value)

    # The ship casts SystemVirus. Only the base uses Train2's charge.
    for suffix, cost in (
        ('SystemVirusAbility', '能量消耗　<c val="FFFF00"><d ref="Abil,SystemVirus,Cost[0].Vital[Energy]" precision="2"/></c>'),
        ('SystemVirusAbilityBOB', '充能需求　<c val="FFFF00"><d ref="Abil,TrainBOBStrikesCalldownSpecial,InfoArray[Train2].Charge.CountUse" precision="2"/></c>'),
    ):
        key = prefix + suffix
        old = t[key]
        if 'CHARGE' in old:
            t[key] = old.rsplit('<n/>', 1)[0] + '<n/>' + cost
