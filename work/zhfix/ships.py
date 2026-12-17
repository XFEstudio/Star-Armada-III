"""Chinese command-card descriptions. Mutate localized strings only."""


def _ref(field: str, digits: int | None = None) -> str:
    suffix = '' if digits is None else f' precision="{digits}"'
    return f'<d ref="{field}"{suffix}/>'


def _value(field: str, digits: int | None = None) -> str:
    return '<c val="FFFF00">' + _ref(field, digits) + '</c>'


def apply(text: dict[str, str]) -> None:
    prefix = 'Button/Tooltip/'

    def fix(name: str, old: str, new: str) -> None:
        key = prefix + name
        if old not in text[key] and new not in text[key]:
            raise ValueError(f'Unexpected original reference in {key}: {old!r}')
        text[key] = text[key].replace(old, new)

    # C03. All unit stats must follow the ship shown by the train button.
    fix('BuildImperialPrideofAugustgrad', 'Unit,ImperialBattlecruiser,',
        'Unit,ImperialPrideofAugustgrad,')

    # C08. The real train slots (1, 5, 8, 9) and their Charge.CountUse are intact.
    for name in ('CallInSkyFuryAlphaSquadron', 'ISESMPStrikeAbility',
                 'SystemHackAbilityIBC', 'JointInterStellarPlasmaBeamCannonPlatformBarrageStrikeAbility'):
        fix(name, 'Abil,TrainIBCStrikesCalldownSpecial,', 'Abil,TrainIBCStrikesCalldownSpecialIBC,')

    # C09. ZergALLExponetionalUpgrade1 grants speed +0.1 and turn rate +7.5.
    fix('ZergSpeedExpoUpgSG', 'Unit,SwarmGuardian,', 'Unit,SwarmTitan,')

    # C10. The two active endpoints have different IDs but matching durations.
    for name in ('VoidTunnelOpeningAbility', 'VoidTunnelOpeningAbilityRed'):
        fix(name, 'TimedLife30SecVoidTunnelA,Duration', 'TimedLife80SecVoidTunnelA,Duration')
        fix(name, 'TimedLife6SecVoidTunnelAB,Duration', 'TimedLife24SecVoidTunnelAB,Duration')

    # C11. One initial effect set runs two overlapping searches with identical
    # filters. Heavy/Medium identify the searches, not classes of ship.
    text[prefix + 'HyperCondensedDisintegraionAbility'] = (
        '向指定地点发射高凝瓦解，命中的目标眩晕'
        + _value('Behavior,CondensedDisintegrationStun,Duration') + '秒。'
        + '<n/>半径' + _value('Effect,CondensedDisintegrationSearchMedium15,AreaArray[0].Radius')
        + '内施加' + _value('Effect,CondensedDisintegrationApplyBehaviorMedium,Count') + '层瓦解。'
        + '<n/>半径' + _value('Effect,CondensedDisintegrationSearchHeavy10,AreaArray[0].Radius')
        + '内额外施加' + _value('Effect,CondensedDisintegrationApplyBehaviorHeavy,Count') + '层。'
    )

    # C12. The behavior has one t, the two effects have two.
    text[prefix + 'MaterConversionReactor'] = (
        '每' + _ref('Behavior,MaterConversionReactor,Period', 1)
        + '秒消耗1水晶，恢复' + _ref('Effect,MatterConversionReactorModifyUnitHeal,VitalArray[Energy].Change')
        + '点能量。<n/>持续' + _ref('Behavior,MaterConversionReactor,Duration', 1) + '秒。'
    )

    # C13. Values in the data are negative energy deltas. All three ships
    # share a single button, so list the models instead of choosing one.
    text[prefix + 'MechWarp'] = '折跃期间每秒消耗的能量' + ''.join(
        '<n/>' + title + '　' + _value('0-Behavior,WarpDriveMechZerg' + size + ',Modification.VitalRegenArray[Energy]')
        for title, size in (('机械腐化者', 'Medium'), ('机械科学球', 'Large'), ('机械巢式战列空母', 'Massive'))
    )

    # C14. TerranALLLinearUpgrade3 includes trail +4, damage +30 and the
    # missile time-scale increment +0.005. TerranHeavyPlasma uses MissileSpeed12.
    text[prefix + 'TerranHeavyPlasmaBatteryUpg'] = (
        '重型等离子炮'
        + '<n/>伤害　' + _value('Effect,HeavyPlasmaCannonDamage,Amount', 2) + '，每级 +30'
        + '<n/>最大溅射半径　' + _value('Effect,HeavyPlasmaCannonDamage,AreaArray[2].Radius', 5) + '，每级 +0.00375'
        + '<n/>路径伤害　' + _value('Effect,HeavyPlasmaCannonFireTrailDamage,Amount', 2) + '，每级 +4'
        + '<n/>路径伤害半径　' + _value('Effect,HeavyPlasmaCannonFireTrailDamage,AreaArray[0].Radius', 5) + '，每级 +0.00125'
        + '<n/>对护盾伤害系数　' + _value('Effect,HeavyPlasmaCannonDamage,ShieldFactor*100+100', 2) + '%，每级 +0.24 个百分点'
        + '<n/>弹速　' + _value('Mover,MissileSpeed12,MotionPhases[0].MaxSpeed*Behavior,TerranLargeMissileDamageResistanceUniversal,Modification.TimeScale', 4)
        + '，每级增加基础弹速的0.5%'
        + '<n/>弹丸强度　' + _value('Unit,TerranHeavyPlasma,LifeMax') + '，每级 +20'
        + '<n/><n/>中型磁轨炮'
        + '<n/>路径伤害　' + _value('Effect,MediumRailgunArtilleryMissileFireTrailDamage,Amount', 2) + '，每级 +2'
        + '<n/>路径伤害半径　' + _value('Effect,MediumRailgunArtilleryMissileFireTrailDamage,AreaArray[1].Radius', 3)
    )

    # C15. TerranALLLinearUpgrade2 does not apply a flat percent cost to
    # all plasma weapons. Standard plasma has two splash rings. Both
    # equipped weapons below deal PlasmaBatteryDamage but have different costs.
    plasma = (
        '等离子炮'
        + '<n/>伤害　' + _value('Effect,PlasmaBatteryDamage,Amount', 2) + '，每级 +5'
        + '<n/>最大溅射半径　' + _value('Effect,PlasmaBatteryDamage,AreaArray[1].Radius', 3)
        + '<n/>对护盾伤害系数　' + _value('Effect,PlasmaBatteryDamage,ShieldFactor*100+100', 2) + '%，每级 +0.24 个百分点'
        + '<n/>弹速　' + _value('Mover,MissileSpeed1875,MotionPhases[0].MaxSpeed*Behavior,TerranMediumMissileDamageResistanceUniversal,Modification.TimeScale', 4)
        + '，每级增加基础弹速的0.5%'
        + '<n/>弹丸强度　' + _value('Unit,TerranMediumPlasma,LifeMax') + '，每级 +5'
        + '<n/>灼烧时长　' + _value('Behavior,TerranPlasmaBurnEffect,Duration', 2)
        + ' ± ' + _ref('Behavior,TerranPlasmaBurnEffect,DurationRandomMin', 2) + '秒，每级 +0.02 秒'
        + '<n/>单次射击能耗因舰型而异。战列巡洋舰消耗'
        + _value('Weapon,PlasmaBatteryBC,Cost.Vital[Energy]', 2) + '点，黑色行动祭燃者消耗'
        + _value('Weapon,PlasmaBatteryBOI,Cost.Vital[Energy]', 2) + '点。'
    )
    for name in ('TerranPlasmaBatteryUpg', 'TerranPlasmaBatteryUpgIHDD', 'TerranPlasmaBatteryUpgTimp'):
        text[prefix + name] = plasma

    # C16. Both ships use these two health-dependent behavior multipliers.
    name = 'TerranSystemRedundancyProtocolUpgMediumIBC'
    fix(name, 'Behavior,TerranHeavyDamageTImp,', 'Behavior,HeavyDamage,')
    fix(name, 'Behavior,TerranCriticalDamageTImp,', 'Behavior,CriticalDamageBurnOut,')
    fix(name, '针对较高伤害的装甲减免:', '重伤时的装甲系数　')
    fix(name, '针对极高伤害的装甲减免:', '濒危时的装甲系数　')

    # C17. Kraken's Research4 requires Slaver. Its light cannons use
    # LightMassDriveArtilleryDamage, upgraded by slot 3, not slot 4.
    # The unrelated PT dummy weapon would be an incorrect damage reference.
    text[prefix + 'TerranTwinLightMassDriveArtilleryUpg'] = (
        '需要先解锁奴隶主级动能炮艇。<n/>炮艇当前的轻型动能炮伤害　'
        + _value('Effect,LightMassDriveArtilleryDamage,Amount', 2)
        + '<n/>此项研究不会直接提高该炮的伤害。'
    )

    # D10. PlanetCrackerWarheadPresistent -> SystemErrorEffectAct -> SystemError.
    fix('PlanetCrackerWarhead', 'Behavior,PowerOffline,Duration', 'Behavior,SystemError,Duration')
