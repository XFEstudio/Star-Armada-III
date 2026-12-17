# S003 简中效果说明逐项核对

仅修改简中 GameStrings.txt，不调整单位、武器、技能、升级或脚本。

基准为投票修复版的星系舰队III纯净版。

- 地图 SHA-256 为 `c164948654882488104579f40b6749c3c6b94d3483f804765ff2896028b13463`。
- 简中条目由 1,961,348 字节变为 1,973,274 字节，较已有 1,982,109 字节的参照文件小 8,835 字节。此参照值不代表国服公布的上限。
- 修改 178 行，其中武器提示 100 行，技能及研究提示 78 行。其他行逐字节保留，换行、编码、键顺序不变。
- 输出文本 SHA-256 为 `739ac144ea2bc75ef8c5a42077e88aafccfca150417c6040047cb38458d296bd`。连续生成两次结果相同。

## 验证方法

在工作区根目录运行 `python work/fleet/textfix.py`，Python 搜索路径需包含 mpyq。脚本只读取基准包并更新此报告。武器按 WeaponData 中的 Tip、Cost、MinimumRange、Arc 核对。研究从 UnitData 命令卡追至 AbilData 的 InfoArray.Upgrade，再核对 UpgradeData 目标字段和加法值。同一提示涉及多个可核实舰型时分别列值。表中基值用于核对，游戏内使用动态引用时会随研究变化。数值表示单条数据的增量，最终伤害还会受到装甲、护盾等因素影响。

本轮为归档和目录静态验证，未启动客户端，未逐个检查面板渲染或所有模式下的可用性。未推断没有明确归属的召唤物费用、范围扇区或被动叠加效果。

## 通过的检查

| 原文件行 | 文本键 | 数据依据 |
|---:|---|---|
| 6598 | `Button/Tooltip/MechEnginesExpoUpgMMSV` | ZergALLExponetionalUpgrade1 · Unit,MechMadScienceVessel,Speed +0.075 |
| 6599 | `Button/Tooltip/MechGaryAuraLinUpg` | ZergALLLinearUpgrade2 · Effect,EnergyT,VitalArray[Energy].Change 每级 +0.5<br>ZergALLLinearUpgrade2 · Behavior,Gary_Blue_Field,Modification.MoveSpeedMultiplier 每级 +0.003 |
| 6605 | `Button/Tooltip/MechPlasmaLinUpg` | ZergALLLinearUpgrade2 · Effect,MechPlasmaDamage,ShieldFactor 每级 +0.0024 |
| 6965 | `Button/Tooltip/ProtossGravitonBeamEmmiterUpg` | ProtossALLLinearUpgrade2 · Effect,GravitonBeamEmmiterDamageDCMLCR,Amount 每级 +3 |
| 6966 | `Button/Tooltip/ProtossGravitonEnginesDCM` | ProtossALLLinearUpgrade7 · Unit,CybrosBeamPlatform,Speed +0.01<br>ProtossALLLinearUpgrade7 · Unit,Decimator,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,Decimator,TurningRate +20<br>ProtossALLLinearUpgrade7 · Unit,Megalith,Speed +0.015<br>ProtossALLLinearUpgrade7 · Unit,Megalith,TurningRate +4.9218<br>ProtossALLLinearUpgrade7 · Unit,MothershipCoreArmada,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,MothershipCoreArmada,TurningRate +10.9218 |
| 6967 | `Button/Tooltip/ProtossGravitonEnginesDCMPMS` | ProtossALLLinearUpgrade7 · Unit,PurifierMothershipStarArmada,Speed +0.01<br>ProtossALLLinearUpgrade7 · Unit,PurifierMothershipStarArmada,TurningRate +2.9218 |
| 6968 | `Button/Tooltip/ProtossGravitonEnginesDCMPMS2` | ProtossALLLinearUpgrade7 · Unit,SolarRay,Speed +0.025<br>ProtossALLLinearUpgrade7 · Unit,SolarRay,TurningRate +15 |
| 6969 | `Button/Tooltip/ProtossGravitonEnginesDCMPMS3` | ProtossALLLinearUpgrade7 · Unit,CommandCarrier,Speed +0.01<br>ProtossALLLinearUpgrade7 · Unit,CommandCarrier,TurningRate +3 |
| 6970 | `Button/Tooltip/ProtossGravitonEnginesHMS` | ProtossALLLinearUpgrade7 · Unit,MothershipArmada,Speed +0.01<br>ProtossALLLinearUpgrade7 · Unit,MothershipArmada,TurningRate +2.9218 |
| 6971 | `Button/Tooltip/ProtossGravitonEnginesKMS` | ProtossALLLinearUpgrade7 · Unit,DaelaamMothership,Speed +0.01<br>ProtossALLLinearUpgrade7 · Unit,DaelaamMothership,TurningRate +2.9218<br>ProtossALLLinearUpgrade7 · Unit,MothershipKhalai,Speed +0.01<br>ProtossALLLinearUpgrade7 · Unit,MothershipKhalai,TurningRate +2.9218<br>ProtossALLLinearUpgrade7 · Unit,SummonerWNP,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,SummonerWNP,TurningRate +60 |
| 6972 | `Button/Tooltip/ProtossGravitonEnginesLFCP` | ProtossALLLinearUpgrade7 · Unit,LhassirForgeCannonPlatform,TurningRate +0.5273 |
| 6973 | `Button/Tooltip/ProtossGravitonEnginesWS` | ProtossALLLinearUpgrade7 · Unit,Typoon,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,Typoon,TurningRate +10<br>ProtossALLLinearUpgrade7 · Unit,WarpShard,Speed +0.015<br>ProtossALLLinearUpgrade7 · Unit,WarpShard,TurningRate +2.9218 |
| 7004 | `Button/Tooltip/ProtossHyperVelocityVoidDisrupterArtilleryUpg` | ProtossALLLinearUpgrade3 · Effect,HyperVelocityVoidPlasmaDamageB,Amount 每级 +180<br>ProtossALLLinearUpgrade3 · Effect,HyperVelocityVoidPlasmaDamageB,ShieldFactor 每级 +0.0024<br>ProtossALLLinearUpgrade4 · Effect,HyperVelocityVoidPlasmaDamage,Amount 每级 +180<br>ProtossALLLinearUpgrade4 · Effect,HyperVelocityVoidPlasmaDamage,ShieldFactor 每级 +0.0024 |
| 7006 | `Button/Tooltip/ProtossIonEnginesANH` | ProtossALLLinearUpgrade7 · Unit,Annihilator,Speed +0.015<br>ProtossALLLinearUpgrade7 · Unit,Annihilator,TurningRate +4.9218 |
| 7008 | `Button/Tooltip/ProtossIonEnginesDCMLCR` | ProtossALLLinearUpgrade7 · Unit,Lancer,Speed +0.025<br>ProtossALLLinearUpgrade7 · Unit,Lancer,TurningRate +30 |
| 7009 | `Button/Tooltip/ProtossIonEnginesDCMLT` | ProtossALLLinearUpgrade7 · Unit,TempestArmadaPuri,Speed +0.015<br>ProtossALLLinearUpgrade7 · Unit,TempestArmadaPuri,TurningRate +3 |
| 7010 | `Button/Tooltip/ProtossIonEnginesDCMTRN` | ProtossALLLinearUpgrade7 · Unit,Transcendent,Speed +0.015<br>ProtossALLLinearUpgrade7 · Unit,Transcendent,TurningRate +4.9218 |
| 7011 | `Button/Tooltip/ProtossIonEnginesECAR` | ProtossALLLinearUpgrade7 · Unit,EclipseCarrier,Speed +0.015<br>ProtossALLLinearUpgrade7 · Unit,EclipseCarrier,TurningRate +4.9218<br>ProtossALLLinearUpgrade7 · Unit,SkyBlade,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,SkyBlade,TurningRate +30<br>ProtossALLLinearUpgrade7 · Unit,SummonerLFCP,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,SummonerLFCP,TurningRate +60 |
| 7012 | `Button/Tooltip/ProtossIonEnginesETE` | ProtossALLLinearUpgrade7 · Unit,Eternal,Speed +0.015<br>ProtossALLLinearUpgrade7 · Unit,Eternal,TurningRate +4.9218 |
| 7013 | `Button/Tooltip/ProtossIonEnginesHSOA` | ProtossALLLinearUpgrade7 · Unit,SpearOfAdun,Speed +0.005<br>ProtossALLLinearUpgrade7 · Unit,SpearOfAdun,TurningRate +0.05<br>ProtossALLLinearUpgrade7 · Unit,SummonerHSOA,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,SummonerHSOA,TurningRate +60 |
| 7014 | `Button/Tooltip/ProtossIonEnginesJCAR` | ProtossALLLinearUpgrade7 · Unit,JudicatorCarrier,Speed +0.015<br>ProtossALLLinearUpgrade7 · Unit,JudicatorCarrier,TurningRate +4.9218<br>ProtossALLLinearUpgrade7 · Unit,ScoutFighterSquadron,Speed +0.025<br>ProtossALLLinearUpgrade7 · Unit,ScoutFighterSquadron,TurningRate +15 |
| 7015 | `Button/Tooltip/ProtossIonEnginesLSR` | ProtossALLLinearUpgrade7 · Unit,ShadowRay,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,ShadowRay,TurningRate +20 |
| 7016 | `Button/Tooltip/ProtossIonEnginesLT` | ProtossALLLinearUpgrade7 · Unit,TempestArmada,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,TempestArmada,TurningRate +10 |
| 7019 | `Button/Tooltip/ProtossIonEnginesSCAR` | ProtossALLLinearUpgrade7 · Unit,SuperCarrier,Speed +0.015<br>ProtossALLLinearUpgrade7 · Unit,SuperCarrier,TurningRate +4.9218 |
| 7020 | `Button/Tooltip/ProtossIonEnginesSMRG` | ProtossALLLinearUpgrade7 · Unit,ShadowMirage,Speed +0.0175<br>ProtossALLLinearUpgrade7 · Unit,ShadowMirage,TurningRate +2.9218<br>ProtossALLLinearUpgrade7 · Unit,ShadowMotherShips,Speed +0.01<br>ProtossALLLinearUpgrade7 · Unit,ShadowMotherShips,TurningRate +2.9218 |
| 7021 | `Button/Tooltip/ProtossIonEnginesSO` | ProtossALLLinearUpgrade7 · Unit,ShadowOracle,Speed +0.01<br>ProtossALLLinearUpgrade7 · Unit,ShadowOracle,TurningRate +2.9218 |
| 7022 | `Button/Tooltip/ProtossIonEnginesSTHC` | ProtossALLLinearUpgrade7 · Unit,ShadowCarrier,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,ShadowCarrier,TurningRate +10<br>ProtossALLLinearUpgrade7 · Unit,ShadowOmen,Speed +0.02<br>ProtossALLLinearUpgrade7 · Unit,ShadowOmen,TurningRate +15 |
| 7023 | `Button/Tooltip/ProtossIonEnginesVoidLSER` | ProtossALLLinearUpgrade7 · Unit,Servitor,Speed +0.025<br>ProtossALLLinearUpgrade7 · Unit,Servitor,TurningRate +30 |
| 7060 | `Button/Tooltip/ProtossOverflowingVehemenceUpg` | ProtossALLLinearUpgrade5 · Behavior,OverflowingVehemenceProtoss,Duration 每级 +1.5 |
| 7290 | `Button/Tooltip/ProtossVoidInfernoUpg` | ProtossALLLinearUpgrade4 · Effect,VoidInfernoDamage,Amount 每级 +20 |
| 7345 | `Button/Tooltip/PsiInterferencefield_UP` | TerranHDDLinearUpgrade3 · Effect,PsiInterferenceEM,Amount 每级 +1 |
| 7897 | `Button/Tooltip/TerranCloakFieldBOCUpg` | TerranALLLinearUpgrade3 · Behavior,CloakBOR,Modification.VitalRegenArray[Energy] 每级 +0.5 |
| 7898 | `Button/Tooltip/TerranCloakFieldBORUpg` | TerranALLLinearUpgrade3 · Behavior,CloakBOR,Modification.VitalRegenArray[Energy] 每级 +0.5 |
| 7963 | `Button/Tooltip/TerranEnginesExpoUpgAAD` | TerranUMexponeUP1A · Unit,AdvancedAssimillatorDrone,Speed +0.2<br>TerranUMexponeUP1A · Unit,AdvancedAssimillatorDrone,TurningRate +90 |
| 7969 | `Button/Tooltip/TerranEnginesExpoUpgANR` | TerranALLExponentialUpgrade1 · Unit,AnnesRevenge,Speed +0.075 |
| 7970 | `Button/Tooltip/TerranEnginesExpoUpgASV` | TerranDEexponeUP1A · Unit,AdvancedScienceVessel,Speed +0.075<br>TerranDEexponeUP1A · Unit,AdvancedScienceVessel,TurningRate +9.8437 |
| 7971 | `Button/Tooltip/TerranEnginesExpoUpgBC` | TerranALLExponentialUpgrade1 · Unit,MinotaurBattlecruiser,Speed +0.1515 |
| 7972 | `Button/Tooltip/TerranEnginesExpoUpgBOA` | TerranALLExponentialUpgrade1 · Unit,BlackOpsAnonymous,Speed +0.1015 |
| 7974 | `Button/Tooltip/TerranEnginesExpoUpgBOC` | TerranALLExponentialUpgrade1 · Unit,BlackOpsCerberus,Speed +0.1484 |
| 7976 | `Button/Tooltip/TerranEnginesExpoUpgBOP` | TerranALLExponentialUpgrade1 · Unit,BlackOpsPredator,Speed +0.1484 |
| 7977 | `Button/Tooltip/TerranEnginesExpoUpgBOR` | TerranALLExponentialUpgrade1 · Unit,BlackOpSMinotaurBattlecruiser,Speed +0.1515<br>TerranALLExponentialUpgrade1 · Unit,BlackOpsRaven,Speed +0.1484 |
| 7979 | `Button/Tooltip/TerranEnginesExpoUpgDD` | TerranALLExponentialUpgrade1 · Unit,Devastator,Speed +0.1015 |
| 7980 | `Button/Tooltip/TerranEnginesExpoUpgFSV` | TerranALLExponentialUpgrade1 · Unit,Fahrenheit451ScienceVessel,Speed +0.05 |
| 7982 | `Button/Tooltip/TerranEnginesExpoUpgHAC` | TerranALLExponentialUpgrade1 · Unit,MorrosHeavyCarrier,Speed +0.0757 |
| 7983 | `Button/Tooltip/TerranEnginesExpoUpgHBC` | TerranALLExponentialUpgrade1 · Unit,HeavyBattlecruiser,Speed +0.09 |
| 7984 | `Button/Tooltip/TerranEnginesExpoUpgHBS` | TerranIMexponeUP1A · Unit,Battleship,Speed +0.0507<br>TerranIMexponeUP1A · Unit,Battleship,TurningRate +9.8437 |
| 7986 | `Button/Tooltip/TerranEnginesExpoUpgHDD` | TerranALLExponentialUpgrade1 · Unit,Dreadnought,Speed +0.0507 |
| 7988 | `Button/Tooltip/TerranEnginesExpoUpgIBC` | TerranALLExponentialUpgrade1 · Unit,ImperialBattlecruiser,Speed +0.0742<br>TerranALLExponentialUpgrade1 · Unit,ImperialPrideofAugustgrad,Speed +0.0742 |
| 7989 | `Button/Tooltip/TerranEnginesExpoUpgIDES` | TerranALLExponentialUpgrade1 · Unit,ImperialHeavyBattlecruise,Speed +0.1 |
| 7990 | `Button/Tooltip/TerranEnginesExpoUpgIFEK` | TerranALLExponentialUpgrade1 · Unit,IronfistoftheElKang,Speed +0.0507 |
| 7991 | `Button/Tooltip/TerranEnginesExpoUpgIHDD` | TerranALLExponentialUpgrade1 · Unit,ImperialDreadnought,Speed +0.0507 |
| 7994 | `Button/Tooltip/TerranEnginesExpoUpgMBS` | TerranALLExponentialUpgrade1 · Unit,MobileBaseShip,Speed +0.0507 |
| 7996 | `Button/Tooltip/TerranEnginesExpoUpgPHBC` | TerranALLExponentialUpgrade1 · Unit,PrototypeBattleship,Speed +0.0507<br>TerranALLExponentialUpgrade1 · Unit,PrototypeHeavyBattlecruiser,Speed +0.075 |
| 7999 | `Button/Tooltip/TerranEnginesExpoUpgSCV` | TerranALLExponentialUpgrade1 · Unit,Scavenger,Speed +0.1484 |
| 8000 | `Button/Tooltip/TerranEnginesExpoUpgSPCH` | TerranDEexponeUP1A · Unit,SPCHeavyBattlecruiser,Speed +0.1<br>TerranDEexponeUP1A · Unit,SPCHeavyBattlecruiser,TurningRate +24.961 |
| 8023 | `Button/Tooltip/TerranGattlingBatteryUpgADD` | TerranALLLinearUpgrade3 · Effect,GattlingShellAoEDamage,Amount 每级 +7 |
| 8042 | `Button/Tooltip/TerranHeavyHighVelocityPlasmaBatteryUpg` | TerranHDDLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonDamage,ShieldFactor 每级 +0.0024<br>TerranHDDLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonDamage,AreaArray[2].Radius 每级 +0.01125<br>TerranHDDLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonFireTrailDamage,AreaArray[0].Radius 每级 +0.0025<br>TerranHDDLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonFireTrailDamage,Amount 每级 +6<br>TerranHDDLinearUpgrade3 · Behavior,TerranLargeMissileDamageResistanceUniversal,Modification.TimeScale 每级 +0.005<br>TerranHDDLinearUpgrade3 · Unit,TerranHeavyHighVelocityPlasma,LifeMax 每级 +20<br>TerranHDDLinearUpgrade3 · Behavior,TerranPlasmaBurnEffectLarge,Duration 每级 +0.03 秒 |
| 8043 | `Button/Tooltip/TerranHeavyHighVelocityPlasmaBatteryUpgHC1` | TerranALLLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonDamage,ShieldFactor 每级 +0.0024<br>TerranALLLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonDamage,AreaArray[2].Radius 每级 +0.01125<br>TerranALLLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonFireTrailDamage,AreaArray[0].Radius 每级 +0.0025<br>TerranALLLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonFireTrailDamage,Amount 每级 +6<br>TerranALLLinearUpgrade3 · Behavior,TerranLargeMissileDamageResistanceUniversal,Modification.TimeScale 每级 +0.005<br>TerranALLLinearUpgrade3 · Unit,TerranHeavyHighVelocityPlasma,LifeMax 每级 +20<br>TerranALLLinearUpgrade3 · Behavior,TerranPlasmaBurnEffectLarge,Duration 每级 +0.03 秒 |
| 8044 | `Button/Tooltip/TerranHeavyHighVelocityPlasmaBatteryUpgTImp` | TerranALLLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonDamage,ShieldFactor 每级 +0.0024<br>TerranALLLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonDamage,AreaArray[2].Radius 每级 +0.01125<br>TerranALLLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonFireTrailDamage,AreaArray[0].Radius 每级 +0.0025<br>TerranALLLinearUpgrade3 · Effect,HeavyHighVelocityPlasmaCannonFireTrailDamage,Amount 每级 +6<br>TerranALLLinearUpgrade3 · Behavior,TerranLargeMissileDamageResistanceUniversal,Modification.TimeScale 每级 +0.005<br>TerranALLLinearUpgrade3 · Unit,TerranHeavyHighVelocityPlasma,LifeMax 每级 +20<br>TerranALLLinearUpgrade3 · Behavior,TerranPlasmaBurnEffectLarge,Duration 每级 +0.03 秒 |
| 8057 | `Button/Tooltip/TerranHighVelocityPlasmaBatteryUpg` | TerranALLLinearUpgrade2 · Effect,HighVelocityPlasmaDamage,ShieldFactor 每级 +0.0024<br>HighVelocityPlasmaDamage 实有两圈，外圈从索引 2 改读 1<br>TerranALLLinearUpgrade2 · Behavior,TerranMediumMissileDamageResistanceUniversal,Modification.TimeScale 每级 +0.005<br>TerranALLLinearUpgrade2 · Unit,TerranHighVelocityPlasma,LifeMax 每级 +10 |
| 8088 | `Button/Tooltip/TerranHyperVelocityYamatoCannonUpg` | TerranALLLinearUpgrade4 · Effect,HyperVelocityYamatoCannonDamage,ShieldFactor 每级 +0.0024<br>TerranALLLinearUpgrade4 · Behavior,TerranMassiveMissileDamageResistanceUniversal,Modification.TimeScale 每级 +0.005<br>TerranALLLinearUpgrade4 · Unit,TerranHyperVelocityYamatoMissile,LifeMax 每级 +50<br>TerranALLLinearUpgrade4 · Behavior,TerranPlasmaBurnEffectMassive,Duration 每级 +0.04 秒<br>TerranALLLinearUpgrade4 · Abil,HyperVelocityYamatoCannon,Cost[0].Vital[Energy] 每级 +5<br>TerranALLLinearUpgrade4 · Abil,HyperVelocityYamatoCannon,Cost[0].Vital[Life] 每级 +15<br>TerranALLLinearUpgrade4 · Abil,HyperVelocityYamatoCannon2,Cost[0].Vital[Energy] 每级 +5<br>TerranALLLinearUpgrade4 · Abil,HyperVelocityYamatoCannon2,Cost[0].Vital[Life] 每级 +15<br>TerranALLLinearUpgrade4 · Abil,HyperVelocityYamatoCannonIPOA,Cost[0].Vital[Energy] 每级 +5<br>TerranALLLinearUpgrade4 · Abil,HyperVelocityYamatoCannonIPOA,Cost[0].Vital[Life] 每级 +15 |
| 8131 | `Button/Tooltip/TerranLaserBatteryUpgIBC` | TerranALLLinearUpgrade2 · Effect,MediumLaserBatteryDamageRED,ShieldFactor 每级 +0.0024<br>TerranALLLinearUpgrade2 · Weapon,LaserBatteryIBC,Cost.Vital[Energy] 每级 +0.05 |
| 8156 | `Button/Tooltip/TerranMicroPenetratorTorpedosUpg` | TerranALLLinearUpgrade3 · Effect,MicroPenetratorTorpedoMissileDamage,Amount 每级 +9 |
| 8164 | `Button/Tooltip/TerranMissileAcceleratorSystemUpgALBT` | TerranALLLinearUpgrade3 · Effect,SyrexNyxMissile,Amount 每级 +3 |
| 8173 | `Button/Tooltip/TerranNetworkHackUpg` | TerranALLLinearUpgrade3 · Behavior,NetworkHackTerran,Duration 每级 +0.5<br>TerranALLLinearUpgrade3 · Behavior,NetworkHackTerranHeroic,Modification.AttackSpeedMultiplier 每级 -0.004<br>TerranALLLinearUpgrade3 · Behavior,NetworkHackTerranHeroic,Modification.RangedWeaponRange 每级 -0.002<br>TerranALLLinearUpgrade3 · Behavior,NetworkHackProtoss,Duration 每级 +0.5<br>TerranALLLinearUpgrade3 · Behavior,NetworkHackProtossHeroic,Modification.AttackSpeedMultiplier 每级 -0.002<br>TerranALLLinearUpgrade3 · Behavior,NetworkHackProtossHeroic,Modification.RangedWeaponRange 每级 -0.001<br>TerranALLLinearUpgrade3 · Behavior,NetworkHackZerg,Duration 每级 +0.5<br>TerranALLLinearUpgrade3 · Behavior,NetworkHackZergHeroic,Modification.AttackSpeedMultiplier 每级 -0.002<br>TerranALLLinearUpgrade3 · Behavior,NetworkHackZergHeroic,Modification.RangedWeaponRange 每级 -0.001 |
| 8200 | `Button/Tooltip/TerranOverchargedYamatoCannonUpgrade` | TerranALLLinearUpgrade4 · Effect,OverchargedYamatoCannonDamage,ShieldFactor 每级 +0.0024<br>TerranALLLinearUpgrade4 · Effect,OverchargedYamatoCannonDamage,AreaArray[2].Radius 每级 +0.045<br>TerranALLLinearUpgrade4 · Behavior,TerranMassiveMissileDamageResistanceUniversal,Modification.TimeScale 每级 +0.005<br>TerranALLLinearUpgrade4 · Unit,TerranOverchargedYamatoMissile,LifeMax 每级 +300<br>TerranALLLinearUpgrade4 · Behavior,TerranPlasmaBurnEffectMassive,Duration 每级 +0.04 秒<br>TerranALLLinearUpgrade4 未调整 Abil,OverchargedYamatoCannon,Cost[0].Vital[Life]，仅显示现值<br>TerranALLLinearUpgrade4 未调整 Abil,OverchargedYamatoCannon,Cost[0].Vital[Energy]，仅显示现值 |
| 8384 | `Button/Tooltip/TerranSyrexMissileUpg` | TerranALLLinearUpgrade2 · Effect,SyrexMissileDamage,Amount 每级 +6 |
| 8393 | `Button/Tooltip/TerranSystemRedundancyProtocolUpgMediumIDES` | TerranALLLinearUpgrade8A · Unit,ImperialHeavyBattlecruise,LifeMax 每级 +90<br>TerranALLLinearUpgrade8A · Unit,ImperialHeavyBattlecruise,ShieldsMax 每级 +75<br>TerranALLLinearUpgrade8A · Unit,ImperialHeavyBattlecruise,LifeArmor 每级 +1<br>TerranALLLinearUpgrade8A · Unit,ImperialHeavyBattlecruise,ShieldRegenRate 每级 +1<br>TerranALLLinearUpgrade8A · Unit,ImperialHeavyBattlecruise,ShieldArmor 每级 +1<br>TerranALLLinearUpgrade8A · Unit,ImperialHeavyBattlecruise,LifeRegenDelay 每级 -0.15 |
| 8409 | `Button/Tooltip/TerranTerminatusMissilesUpgIDES` | TerranALLLinearUpgrade5 · Effect,TerminatusPlasmaJetDamage,ShieldFactor 每级 +0.0024<br>TerranALLLinearUpgrade5 · Effect,TerminatusPlasmaJetDamage,AreaArray[2].Radius 每级 +0.03<br>TerranALLLinearUpgrade5 · Unit,TerranTerminatusPlasmaJetMissile,LifeMax 每级 +200<br>TerranALLLinearUpgrade5 · Unit,TerranTerminatusMissileAMKIII,LifeArmor 每级 +1 |
| 8446 | `Button/Tooltip/TerranWarpSyrexMissileUpgAHR` | TerranALLLinearUpgrade2 · Effect,WarpSyrexMissileDamage,Amount 每级 +5 |
| 8455 | `Button/Tooltip/TerranYamatoCannonUpgrade` | TerranALLLinearUpgrade4 · Effect,YamatoCannonDamage,ShieldFactor 每级 +0.0024<br>TerranALLLinearUpgrade4 · Behavior,TerranMassiveMissileDamageResistanceUniversal,Modification.TimeScale 每级 +0.005<br>TerranALLLinearUpgrade4 · Unit,TerranYamatoMissile,LifeMax 每级 +200<br>TerranALLLinearUpgrade4 · Behavior,TerranPlasmaBurnEffectMassive,Duration 每级 +0.04 秒 |
| 8741 | `Button/Tooltip/ZergCorruptionStreamUpg` | ZergALLLinearUpgrade4 · Effect,CorruptionStreamDamage,Amount 每级 +20 |
| 8743 | `Button/Tooltip/ZergCorruptionToxinsUpg` | ZergALLLinearUpgrade3 · Effect,BalefireCloudDamage,Amount 每级 +2 |
| 8842 | `Button/Tooltip/ZergSpeedExpoUpgABN` | ZergALLExponetionalUpgrade1 · Unit,Abomination,Speed +0.1<br>ZergALLExponetionalUpgrade1 · Unit,Abomination,TurningRate +24.961 |
| 8844 | `Button/Tooltip/ZergSpeedExpoUpgBVP` | ZergALLExponetionalUpgrade1 · Unit,BroodViperArmada,Speed +0.15<br>ZergALLExponetionalUpgrade1 · Unit,BroodViperArmada,TurningRate +15<br>ZergALLExponetionalUpgrade1A · Unit,PrimalViperPackAlpha,Speed +0.15<br>ZergALLExponetionalUpgrade1A · Unit,PrimalViperPackAlpha,TurningRate +50 |
| 8846 | `Button/Tooltip/ZergSpeedExpoUpgGSWC` | ZergALLExponetionalUpgrade1 · Unit,GrandSwarmCore,Speed +0.1<br>ZergALLExponetionalUpgrade1 · Unit,GrandSwarmCore,TurningRate +30 |
| 8848 | `Button/Tooltip/ZergSpeedExpoUpgINFMS` | ZergALLExponetionalUpgrade1A · Unit,InfestedMobileShipyard,Speed +0.05<br>ZergALLExponetionalUpgrade1A · Unit,InfestedMobileShipyard,TurningRate +24.961 |
| 8849 | `Button/Tooltip/ZergSpeedExpoUpgLV` | ZergALLExponetionalUpgrade1 · Unit,LeviathanMale,Speed +0.1<br>ZergALLExponetionalUpgrade1 · Unit,LeviathanMale,TurningRate +9.8437 |
| 14187 | `Weapon/Tip/AL97PPTHide` | Weapon,AL97PPTHide,Cost.Vital[Energy] 原标 1，基值 4，改为实时读取 |
| 14198 | `Weapon/Tip/AgonyBolt` | Weapon,AgonyBolt,Cost.Vital[Energy] 原标 30，基值 25，改为实时读取 |
| 14200 | `Weapon/Tip/AgonyBoltHiden` | Weapon,AgonyBoltHiden,Cost.Vital[Energy] 原标 30，基值 25，改为实时读取 |
| 14226 | `Weapon/Tip/BladesoftheVoid` | Weapon,BladesoftheVoid,Cost.Vital[Energy] 原标 5，基值 45，改为实时读取 |
| 14227 | `Weapon/Tip/BladesoftheVoidAvatar` | Weapon,BladesoftheVoidAvatar,Cost.Vital[Energy] 原标 5，基值 30，改为实时读取 |
| 14229 | `Weapon/Tip/BladesoftheVoidLSB` | Weapon,BladesoftheVoidLSB,Cost.Vital[Energy] 原标 5，基值 15，改为实时读取 |
| 14241 | `Weapon/Tip/CorruptionSaliva` | Weapon,CorruptionSaliva,Cost.Vital[Energy] 原标 50，基值 40，改为实时读取 |
| 14244 | `Weapon/Tip/DUSyrexMissileRackHidden` | Weapon,DUSyrexMissileRackHidden,Cost.Vital[Energy] 原标 8，基值 288，改为实时读取 |
| 14245 | `Weapon/Tip/DUSyrexMissileRackShow` | Weapon,DUSyrexMissileRackShow,Cost.Vital[Energy] 原标 288，基值 24，改为实时读取 |
| 14249 | `Weapon/Tip/DefenceMissiles` | Cost.Vital[Energy] 从 RagnarokMissilesABS（50）指回 DefenceMissiles（150） |
| 14250 | `Weapon/Tip/DefenceMissiles2` | Cost.Vital[Energy] 从 RagnarokMissilesABS（50）指回 DefenceMissiles2（150） |
| 14429 | `Weapon/Tip/EldritchTentaclesMelee` | Weapon,EldritchTentaclesMelee,Cost.Vital[Energy] 原标 150，基值 100，改为实时读取 |
| 14437 | `Weapon/Tip/FlakBatteryBC1` | Weapon,FlakBatteryBC1,Cost.Vital[Energy] 原标 1，基值 2，改为实时读取<br>Weapon,FlakBatteryBC1,MinimumRange 原标 5，基值 1，改为实时读取 |
| 14438 | `Weapon/Tip/FlakBatteryBC2` | Weapon,FlakBatteryBC2,Cost.Vital[Energy] 原标 1，基值 2，改为实时读取<br>Weapon,FlakBatteryBC2,MinimumRange 原标 5，基值 1，改为实时读取 |
| 14439 | `Weapon/Tip/FlakBatteryBaseTurret` | Weapon,FlakBatteryBaseTurret,Cost.Vital[Energy] 原标 1，基值 3，改为实时读取 |
| 14446 | `Weapon/Tip/GattlingArtillery` | Weapon,GattlingArtillery,Cost.Vital[Energy] 原标 50，基值 450，改为实时读取<br>Cost.Vital[Life] 基值 150，补充实时装甲消耗 |
| 14449 | `Weapon/Tip/GattlingArtillerySpawn` | Weapon,GattlingArtillerySpawn,Cost.Vital[Energy] 原标 50，基值 450，改为实时读取 |
| 14468 | `Weapon/Tip/GravitonBeamEmmiterDCMLCR` | Weapon,GravitonBeamEmmiterDCMLCR,Cost.Vital[Energy] 原标 25，基值 40，改为实时读取 |
| 14475 | `Weapon/Tip/HeavyHighVelocityPlasmaBatteryHBS` | Weapon,HeavyHighVelocityPlasmaBatteryHBS,Cost.Vital[Energy] 原标 400，基值 150，改为实时读取 |
| 14476 | `Weapon/Tip/HeavyHighVelocityPlasmaBatteryHC1` | Weapon,HeavyHighVelocityPlasmaBatteryHC1,Cost.Vital[Energy] 原标 150，基值 80，改为实时读取 |
| 14479 | `Weapon/Tip/HeavyPhotonCannonBattery` | Weapon,HeavyPhotonCannonBattery,Cost.Vital[Energy] 原标 90，基值 125，改为实时读取<br>Weapon,HeavyPhotonCannonBattery,MinimumRange 原标 1.5，基值 3，改为实时读取 |
| 14480 | `Weapon/Tip/HeavyPhotonCannonBattery2` | Weapon,HeavyPhotonCannonBattery2,MinimumRange 原标 1.5，基值 0.5，改为实时读取 |
| 14482 | `Weapon/Tip/HeavyPhotonCannonBatteryKMS1` | Weapon,HeavyPhotonCannonBatteryKMS1,MinimumRange 原标 1.5，基值 2.5，改为实时读取 |
| 14483 | `Weapon/Tip/HeavyPhotonCannonBatteryKMS2` | Weapon,HeavyPhotonCannonBatteryKMS2,MinimumRange 原标 1.5，基值 2.5，改为实时读取 |
| 14485 | `Weapon/Tip/HeavyPhotonCannonBatteryKMS3` | Weapon,HeavyPhotonCannonBatteryKMS3,MinimumRange 原标 1.5，基值 2.5，改为实时读取 |
| 14486 | `Weapon/Tip/HeavyPlasmaBatteryBC` | DisplayEffect 为 HeavyPlasmaCannonDamage，删去不存在的 RagnarokMissiles 附段<br>Weapon,HeavyPlasmaBatteryBC,Cost.Vital[Energy] 原标 50，基值 150，改为实时读取 |
| 14492 | `Weapon/Tip/HeavyPsiBlastBase` | Weapon,HeavyPsiBlastBase,MinimumRange 原标 6，基值 5，改为实时读取 |
| 14493 | `Weapon/Tip/HeavyPsiBlastBaseHNGM` | Weapon,HeavyPsiBlastBaseHNGM,MinimumRange 原标 6，基值 10，改为实时读取 |
| 14499 | `Weapon/Tip/HeavyVoidCannonBattery` | Weapon,HeavyVoidCannonBattery,Cost.Vital[Energy] 原标 250，基值 150，改为实时读取<br>Weapon,HeavyVoidCannonBattery,Cost.Vital[Life] 原标 500，基值 150，改为实时读取 |
| 14501 | `Weapon/Tip/HighVelocityPlasmaBattery` | Weapon,HighVelocityPlasmaBattery,Cost.Vital[Energy] 原标 40，基值 60，改为实时读取 |
| 14503 | `Weapon/Tip/HighVelocityPlasmaBatteryBC` | Weapon,HighVelocityPlasmaBatteryBC,MinimumRange 原标 1.5，基值 0.5，改为实时读取 |
| 14505 | `Weapon/Tip/HighVelocityPlasmaBatteryBOL` | Weapon,HighVelocityPlasmaBatteryBOL,Cost.Vital[Energy] 原标 60，基值 15，改为实时读取<br>Cost.Vital[Life] 从 HighVelocityPlasmaBatteryBC（30）指回 HighVelocityPlasmaBatteryBOL（15） |
| 14510 | `Weapon/Tip/HighVelocityPlasmaBatteryIAC` | Weapon,HighVelocityPlasmaBatteryIAC,Cost.Vital[Energy] 原标 20，基值 30，改为实时读取<br>Weapon,HighVelocityPlasmaBatteryIAC,Cost.Vital[Life] 原标 10，基值 15，改为实时读取 |
| 14511 | `Weapon/Tip/HighVelocityPlasmaBatteryIDES1` | Cost.Vital[Life] 从 HighVelocityPlasmaBatteryPHBC1（5）指回 HighVelocityPlasmaBatteryIDES1（15） |
| 14512 | `Weapon/Tip/HighVelocityPlasmaBatteryIPOA` | Weapon,HighVelocityPlasmaBatteryIPOA,Cost.Vital[Energy] 原标 30，基值 45，改为实时读取 |
| 14513 | `Weapon/Tip/HighVelocityPlasmaBatteryIPOAHidden` | Weapon,HighVelocityPlasmaBatteryIPOAHidden,Cost.Vital[Energy] 原标 30，基值 45，改为实时读取 |
| 14522 | `Weapon/Tip/InfestedRagnarokMissilesA2` | MinimumRange 从 RagnarokMissilesA（2）指回 InfestedRagnarokMissilesA2（1） |
| 14525 | `Weapon/Tip/IonMissiles2` | Weapon,IonMissiles2,Cost.Vital[Energy] 原标 50，基值 100，改为实时读取 |
| 14528 | `Weapon/Tip/IonPlasmaBatteryBaseTower` | Weapon,IonPlasmaBatteryBaseTower,Cost.Vital[Energy] 原标 60，基值 45，改为实时读取 |
| 14534 | `Weapon/Tip/LaserBatteryIBChidden` | Weapon,LaserBatteryIBChidden,Arc 原标 270，基值 360，改为实时读取 |
| 14560 | `Weapon/Tip/LaunchMinionsBroodlordA` | Weapon,LaunchMinionsBroodlordA,Cost.Vital[Energy] 原标 150，基值 30，改为实时读取 |
| 14561 | `Weapon/Tip/LaunchMinionsBroodlordB` | Weapon,LaunchMinionsBroodlordB,Cost.Vital[Energy] 原标 150，基值 30，改为实时读取 |
| 14606 | `Weapon/Tip/LightMassDriveBatteryANRHidden` | Cost.Vital[Energy] 从 CannonBatteryANR（未定义）指回 LightMassDriveBatteryANRHidden（15）<br>Cost.Vital[Life] 从 CannonBatteryANR（未定义）指回 LightMassDriveBatteryANRHidden（35） |
| 14630 | `Weapon/Tip/NeutronBladeMelee` | Weapon,NeutronBladeMelee,Cost.Vital[Energy] 原标 200，基值 75，改为实时读取 |
| 14631 | `Weapon/Tip/NeutronBladeMeleeHidden` | Weapon,NeutronBladeMeleeHidden,Cost.Vital[Energy] 原标 200，基值 75，改为实时读取 |
| 14633 | `Weapon/Tip/NuclearGattlingBattery` | Weapon,NuclearGattlingBattery,Cost.Vital[Energy] 原标 5，基值 25，改为实时读取 |
| 14658 | `Weapon/Tip/PlasmaBatteryBC3` | Weapon,PlasmaBatteryBC3,Cost.Vital[Energy] 原标 20，基值 6，改为实时读取 |
| 14659 | `Weapon/Tip/PlasmaBatteryBC32` | Weapon,PlasmaBatteryBC32,Cost.Vital[Energy] 原标 20，基值 6，改为实时读取 |
| 14661 | `Weapon/Tip/PlasmaBatteryBOB` | Weapon,PlasmaBatteryBOB,Cost.Vital[Energy] 原标 6，基值 7，改为实时读取 |
| 14678 | `Weapon/Tip/PlasmaBatterySHBC` | Weapon,PlasmaBatterySHBC,Cost.Vital[Energy] 原标 24，基值 18，改为实时读取 |
| 14679 | `Weapon/Tip/PlasmaBatterySHBCGHIDE` | Weapon,PlasmaBatterySHBCGHIDE,Cost.Vital[Energy] 原标 24，基值 18，改为实时读取 |
| 14681 | `Weapon/Tip/PluseLanceBeamCannonDMS1` | Weapon,PluseLanceBeamCannonDMS1,Cost.Vital[Energy] 原标 60，基值 75，改为实时读取 |
| 14682 | `Weapon/Tip/PluseLanceBeamCannonDMS2` | Weapon,PluseLanceBeamCannonDMS2,Cost.Vital[Energy] 原标 150，基值 75，改为实时读取 |
| 14683 | `Weapon/Tip/PluseLanceBeamCannonDMS3` | Weapon,PluseLanceBeamCannonDMS3,Cost.Vital[Energy] 原标 150，基值 75，改为实时读取 |
| 14686 | `Weapon/Tip/PointDefenseLaserVP` | Weapon,PointDefenseLaserVP,Cost.Vital[Energy] 原标 10，基值 30，改为实时读取 |
| 14691 | `Weapon/Tip/PsiDrainStreamHVPB` | Weapon,PsiDrainStreamHVPB,Cost.Vital[Energy] 原标 150，基值 300，改为实时读取 |
| 14692 | `Weapon/Tip/PsiDrainStreamHWRH` | Weapon,PsiDrainStreamHWRH,Cost.Vital[Energy] 原标 150，基值 300，改为实时读取 |
| 14693 | `Weapon/Tip/PsiDrainStreamHWRH2` | Weapon,PsiDrainStreamHWRH2,Cost.Vital[Energy] 原标 150，基值 300，改为实时读取 |
| 14696 | `Weapon/Tip/PsiInterferencefield` | Weapon,PsiInterferencefield,MinimumRange 原标 0.5，基值 2，改为实时读取 |
| 14706 | `Weapon/Tip/PurificationCannonSFS` | Weapon,PurificationCannonSFS,Cost.Vital[Energy] 原标 90，基值 50，改为实时读取 |
| 14711 | `Weapon/Tip/QuantumBolt360` | Weapon,QuantumBolt360,MinimumRange 原标 5，基值 10，改为实时读取 |
| 14712 | `Weapon/Tip/QuantumBoltHiddenA` | Weapon,QuantumBoltHiddenA,Cost.Vital[Energy] 原标 30，基值 50，改为实时读取 |
| 14713 | `Weapon/Tip/QuantumBoltHiddenB` | Weapon,QuantumBoltHiddenB,Cost.Vital[Energy] 原标 30，基值 50，改为实时读取 |
| 14724 | `Weapon/Tip/RagnarokMissilesB` | Weapon,RagnarokMissilesB,Cost.Vital[Energy] 原标 800，基值 200，改为实时读取 |
| 14726 | `Weapon/Tip/RagnarokMissilesBarrage` | Weapon,RagnarokMissilesBarrage,Cost.Vital[Energy] 原标 50，基值 300，改为实时读取 |
| 14728 | `Weapon/Tip/RavagerWurm` | Weapon,RavagerWurm,Cost.Vital[Life] 原标 50，基值 75，改为实时读取 |
| 14730 | `Weapon/Tip/RiftBeamCannonCB2` | Weapon,RiftBeamCannonCB2,Cost.Vital[Energy] 原标 150，基值 500，改为实时读取 |
| 14731 | `Weapon/Tip/RiftBeamCannonCB3` | Weapon,RiftBeamCannonCB3,Cost.Vital[Energy] 原标 150，基值 500，改为实时读取 |
| 14733 | `Weapon/Tip/RiftBeamCannonHMC` | Weapon,RiftBeamCannonHMC,Cost.Vital[Energy] 原标 150，基值 75，改为实时读取 |
| 14737 | `Weapon/Tip/ScatterBoltJCARMainB` | Cost.Vital[Energy] 从 PsionicBoltHSOAMainA（500）指回 ScatterBoltJCARMainB（75） |
| 14738 | `Weapon/Tip/ScatterBoltSFSMainB` | Cost.Vital[Energy] 从 ScatterPsionicBoltJCARMainA（75）指回 ScatterBoltSFSMainB（50）<br>Cost.Vital[Life] 从 ScatterPsionicBoltJCARMainA（25）指回 ScatterBoltSFSMainB（15）<br>Weapon,ScatterBoltSFSMainB,Arc 原标 140，基值 119.9926，改为实时读取 |
| 14740 | `Weapon/Tip/ScatterPsionicBoltDMS2` | Weapon,ScatterPsionicBoltDMS2,Arc 原标 140，基值 180，改为实时读取 |
| 14741 | `Weapon/Tip/ScatterPsionicBoltDMS3` | Weapon,ScatterPsionicBoltDMS3,Arc 原标 140，基值 180，改为实时读取 |
| 14742 | `Weapon/Tip/ScatterPsionicBoltJCARMainA` | Weapon,ScatterPsionicBoltJCARMainA,Arc 原标 140，基值 119.9926，改为实时读取 |
| 14748 | `Weapon/Tip/ShadowLance` | Weapon,ShadowLance,Cost.Vital[Energy] 原标 5，基值 30，改为实时读取 |
| 14767 | `Weapon/Tip/SyrexMissileBattery` | Weapon,SyrexMissileBattery,Cost.Vital[Energy] 原标 8，基值 4，改为实时读取 |
| 14768 | `Weapon/Tip/SyrexMissileBattery2` | Weapon,SyrexMissileBattery2,Cost.Vital[Energy] 原标 16，基值 4，改为实时读取 |
| 14773 | `Weapon/Tip/SyrexMissilesHAC` | Weapon,SyrexMissilesHAC,Cost.Vital[Energy] 原标 8，基值 10，改为实时读取 |
| 14775 | `Weapon/Tip/TacticalNuclearMissileBOP` | Weapon,TacticalNuclearMissileBOP,Cost.Vital[Energy] 原标 500，基值 250，改为实时读取 |
| 14776 | `Weapon/Tip/TacticalNuclearMissileBase` | Weapon,TacticalNuclearMissileBase,Cost.Vital[Energy] 原标 500，基值 750，改为实时读取 |
| 14779 | `Weapon/Tip/TacticalNuclearMissileCreepBomberAS` | Weapon,TacticalNuclearMissileCreepBomberAS,Cost.Vital[Energy] 原标 500，基值 525，改为实时读取 |
| 14783 | `Weapon/Tip/TargetDesignatorBOA` | Weapon,TargetDesignatorBOA,Cost.Vital[Energy] 原标 8，基值 4，改为实时读取 |
| 14784 | `Weapon/Tip/TargetDesignatorBOAHidden` | Weapon,TargetDesignatorBOAHidden,Cost.Vital[Energy] 原标 8，基值 4，改为实时读取 |
| 14787 | `Weapon/Tip/TelekineticCrushAS` | Weapon,TelekineticCrushAS,Cost.Vital[Energy] 原标 500，基值 525，改为实时读取 |
| 14788 | `Weapon/Tip/TelekineticCrushHCRB` | Weapon,TelekineticCrushHCRB,Cost.Vital[Energy] 原标 500，基值 750，改为实时读取 |
| 14799 | `Weapon/Tip/TransWarpRipple` | Weapon,TransWarpRipple,MinimumRange 原标 15，基值 5，改为实时读取 |
| 14800 | `Weapon/Tip/TransWarpRippleBaseTower` | Cost.Vital[Energy] 从 TransWarpRipple（200）指回 TransWarpRippleBaseTower（100）<br>Weapon,TransWarpRippleBaseTower,MinimumRange 原标 15，基值 20，改为实时读取 |
| 14801 | `Weapon/Tip/TransWarpRippleLWA` | Cost.Vital[Energy] 从 TransWarpRipple（200）指回 TransWarpRippleLWA（100） |
| 14802 | `Weapon/Tip/TransWarpRippleWSSpawn` | Cost.Vital[Energy] 从 TransWarpRipple（200）指回 TransWarpRippleWSSpawn（100）<br>Weapon,TransWarpRippleWSSpawn,MinimumRange 原标 15，基值 5，改为实时读取 |
| 14806 | `Weapon/Tip/TwinLightMassDriveArtilleryDecoy` | Cost.Vital[Life] 从 PsionicBoltWNPMainA（125）指回 TwinLightMassDriveArtilleryDecoy（100）<br>MinimumRange 从 PsionicBoltWNPMainA（3）指回 TwinLightMassDriveArtilleryDecoy（5） |
| 14807 | `Weapon/Tip/TwinLightMassDriveArtilleryPT` | MinimumRange 从 PsionicBoltWNPMainA（3）指回 TwinLightMassDriveArtilleryPT（5） |
| 14810 | `Weapon/Tip/VBMisslie` | Weapon,VBMisslie,Cost.Vital[Energy] 原标 32，基值 50，改为实时读取 |
| 14815 | `Weapon/Tip/VoidCannonBatteryHMS1` | Weapon,VoidCannonBatteryHMS1,Cost.Vital[Energy] 原标 20，基值 10，改为实时读取 |
| 14816 | `Weapon/Tip/VoidCannonBatteryWS` | Weapon,VoidCannonBatteryWS,Cost.Vital[Energy] 原标 20，基值 10，改为实时读取 |
| 14817 | `Weapon/Tip/VoidDisruptorBeamCannonECAR` | Weapon,VoidDisruptorBeamCannonECAR,Cost.Vital[Energy] 原标 150，基值 75，改为实时读取 |
| 14818 | `Weapon/Tip/VoidDisruptorBeamCannonECAR2` | Weapon,VoidDisruptorBeamCannonECAR2,Cost.Vital[Energy] 原标 150，基值 75，改为实时读取 |
| 14819 | `Weapon/Tip/VoidDisruptorBeamCannonHMS1` | Weapon,VoidDisruptorBeamCannonHMS1,Cost.Vital[Energy] 原标 150，基值 60，改为实时读取 |
| 14820 | `Weapon/Tip/VoidDisruptorBeamCannonHMS2` | Weapon,VoidDisruptorBeamCannonHMS2,Cost.Vital[Energy] 原标 150，基值 60，改为实时读取 |
| 14821 | `Weapon/Tip/VoidDisruptorBeamCannonHMS3` | Weapon,VoidDisruptorBeamCannonHMS3,Cost.Vital[Energy] 原标 150，基值 60，改为实时读取 |
| 14825 | `Weapon/Tip/WarpSyrexMissiles` | Weapon,WarpSyrexMissiles,Cost.Vital[Energy] 原标 25，基值 500，改为实时读取 |
