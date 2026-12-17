# 试舰说明及按钮核对

以投票修复版为基准，在内存中依次应用 S003 文本、试舰配置和说明补丁。下表按 SA3TestYard 的实际训练顺序核对舰种、名称、图标、单位说明及帮助菜单。

15 艘舰的 Description 均指向本舰 Button/Tooltip/SA3Fxx。原先已有 1 项正确，另 14 项重新指向。命令卡 0002 第 0 行第 3 列的 9 个旧说明换成本舰说明，其余 6 处空位增补同类被动帮助。帮助图标和名称直接复用对应试舰按钮。没有添加可操作指令。旧的共享介绍、各族基础指南、造舰选项、冷却、费用及解锁条件保持原样。

| 按钮 | 舰名 | 原说明后缀 | 原被动按钮 | 与试舰菜单一致的图标 |
|---|---|---|---|---|
| SA3F01 | 复制者大君主 | SA3F01 | 空位 | Wireframe-Collection-Mecha-Overlord.dds |
| SA3F02 | 黑色行动阿尔忒弥斯 | BOBC | BasicsBattlecruiser | wireframe-collection-covertops-battlecruiser.dds |
| SA3F03 | 先进科学球 | ASV | BasicsAdvancedScienceVessel | wireframe-terran-sciencevessel.dds |
| SA3F04 | 盖瑞 | APV | BasicsAdvancedScienceVessel | btn-unit-stetmann-supergary.dds |
| SA3F05 | 暗影母舰 | KMS | 空位 | wireframe-protoss-mothership-nerazim.dds |
| SA3F06 | 混乱航母 | MAY | BasicsMorrosHeavyCarrier | wireframe-terran-infestedmorros.dds |
| SA3F07 | 拟态者 | ABN | BasicsHeavyBattlecruiser | InfectionMimesis_wireframe.dds |
| SA3F08 | 原始巢虫领主 | BL | 空位 | wireframe-collection-webby-broodlord.dds |
| SA3F09 | 黯黑恐惧 | HWRH | 空位 | wireframe-partparcel-hybrid-moebiushybrid.dds |
| SA3F10 | 恶性体 | LBT | BasicsLiberator | wireframe-zerg-stukov-infestedliberator.dds |
| SA3F11 | 幻象航母 | ECAR | 空位 | wireframe-collection-amonbrood-carrier.dds |
| SA3F12 | 重型战列舰 | HBS | BasicsDreadnought | wireframe-terran-battleship.dds |
| SA3F13 | 幻影战列舰 | SHBC | BasicsHeavyBattlecruiser | wireframe-terran-battlecruiserhyperion.dds |
| SA3F14 | 感染船坞 | IMS | BasicsHeavyBattlecruiser | wireframe-zerg-stukov-infestedstarport.dds |
| SA3F15 | 净化者禁卫航母 | DCMPCC | 空位 | wireframe-collection-purifier-carrier.dds |

黑色行动阿尔忒弥斯的 ElectricSmokeShellAbilityBOBC 补齐“装填带电烟幕弹”标题及说明。TrainAmmoReloadBOBC 的 Train1 连接 ApplyAmmoReloadingStandardBOBC，充能消耗为 −3，上限为 9。图标沿用地图内带电烟幕弹 DDS，已核对文件头。

逐舰比较 XML，允许的差异仅为说明引用和被动帮助按钮。还原这 15 个区块后 UnitData.xml 与补丁前逐字节一致。三个原基地的 F02、F14、F15 旧入口及全部能力与升级表均未改动。此组合的简中表为 1,976,122 字节，另加 15 字节发布标记后为 1,976,137 字节。

本次核对不包含其他并行补丁。图标路径的一致性已核实，外部依赖中的纹理是否正常渲染仍需游戏内确认。
