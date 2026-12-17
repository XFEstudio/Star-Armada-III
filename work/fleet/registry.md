# 测试船登记与重建

研究基准为「投票修复版」成品内的 SA3Pure.galaxy。已从 MPQ 直接读取，与 work/ballot/build01/SA3Pure.galaxy 逐字节核对一致。下文行号均指这个版本。

## 接入

调用 registry.apply(raw) 并使用其返回的脚本字节。只改第 19652、19746 行，保留原行号。二次应用或找不到原来的事件边界会报错。这个模块本身不写地图。

调用方须在更早处声明全局 bool SA3_TestFleetOn、unit SA3_TrialBase(int p)、string SA3_TrialIcon(int index)。若选船界面位置更早，再提前声明 bool SA3_TrialCanSelect(int p,int index)。投票通过后才给参赛玩家 SA3TrialAccess 升级。单人测试、沙盒和普通对局都要满足本局投票条件。

公开给选船界面的入口是 SA3_TrialCanSelect(p,index)，index 为 1 至 15。显示界面和实际点选时均应检查，在同步触发器内向该玩家存活的基地下达 AbilityCommand("SA3TestYard",index-1) 训练命令，避免清空已有队列。不要直接创建单位，也不要在界面按钮里先给锁定升级。函数检查资格、己方基地、当前队列、已选舰、同队互斥和能力许可。最终能否支付与开工由原生订单和 XML 要求判断。

SA3_TrialChoice[p] 为 0 时尚未成功建成测试舰。建成后保存 1 至 15 的选舰编号，SA3_TrialHull[p] 保存最近建成的单位。死亡保留编号，原单位死亡且队列空闲后可以按同一入口重建。重建仍须支付命数和资源，重建不会再发首次升级。没有额外的免费自动重生、退款或加命函数。

## 原图入口与修改理由

| 所在位置 | 核对结果与接入方式 |
| --- | --- |
| 14354–14358 | l111llIll 包装 TechTreeUpgradeAddLevel，并把第一个 LOCKFLAGSHIP 前缀的升级后缀写入 HashIterationCount。这个标记不能只靠 TechTreeUpgradeAddLevel 替代。 |
| 17738 | 原来在限时选舰结束后会检查标记和训练队列，空闲才发随机选舰命令。测试舰按原队列训练，完成后由锁升级写入标记。 |
| 18200–18284、18626–18720、18737–18738 | 普通按钮在执行与取消阶段用 BlockDupSelect、BlockCancelDupSelect 改写队友按钮，受 GameEventList 控制。测试入口读取同一个开关、实际分队名单、在训数量和已选编号。开工占用队列，取消后原生队列释放，未完成前不永久锁舰。无需再挂一组可能覆盖正式按钮要求的升级。 |
| 19653–19746 | 原创建事件限定英雄类单位，按 AsymmetricKeyAlgorithm.Il1l111I 中的 2 队各 6 个槽位找到拥有者。保留编队、选中、闪烁、镜头。新增分支只处理 EventUnitCreatedAbil() 为 SA3TestYard 的实例，旧训练、随机、技能生成和指挥舰沿用原代码。 |
| 19749–19834 | 原分支给升级、设阵营，先显示阵营图标，等待 150 游戏秒后显示舰图。测试舰立刻写入 DefaultResourceRegeneration.lII1l1lI[team][slot]，保留 150 秒舰图延迟。换图前重新检查当前单位，旧舰的等待任务不能覆盖新舰。三层原护盾线框用原透明图占位，避免串用其他舰的贴图。 |
| 17312–17329、20393–20394 | 生命、护盾面板与伤害记录都读上述旗舰槽。提前登记可让测试舰在首次交战就进入该链路。 |
| 20237–20373 | 击杀、助攻和战绩沿用英雄单位的原死亡触发器，保留自毁、复制和控制等过滤。不要在新分支额外加分。 |

## 数据依赖

1. 三种基地均挂载 SA3TestYard。Train1 至 Train15 依次放入表中的单位。各条目须消耗 1 份 Custom 命数，使用同一训练队列和 SA3TrialFlagshipLimit。F07 老的特殊命令缺少该扣费项，不能直接照搬。
2. SA3TrialFlagshipLimit 同时要求 SA3TrialAccess 和原 FlagshipBuildLimit 的无占用条件。原条件遍历到 146 个节点，漏掉 F01、F08、F09、F10、F11。五种都应以 QueuedOrBetter 加入原 NotOr 下的 Or 计数，避免普通与测试命令互相穿透。原有 14 个单位都已有 Heroic 属性，F01 也要保留。
3. 新建 LOCKFLAGSHIPSA3Trial，按 LOCKFLAGSHIPHBS 模板复制正常舰船锁、反滥用及关闭 AFK 随机生成的效果。保留黑色行动 Train9、感染者 Train3、净化者 Train8 三个原弃用入口为 COMMINGSOON。测试舰玩家另禁用 12 条指向候选舰的旧训练命令，对其余玩家不施加这类改动。
4. 原来有登记的七艘使用的 LOCKFLAGSHIP 后缀是 BOBC、ASV、SMS、HBS、SHBC、IMS、DCMPCC。所查字段只将这些锁用于对应训练要求。原生锁会改写上述三个旧入口，DCMPCC 还会将 QuantumReconstituteArbiter 两种资源价格置零。因此测试入口统一用独立锁。原单位在其他来源生成时不改变其旧登记逻辑。
5. 初次建成发放 PLAYERAFK180SPAWNERSpecial、独立锁、ANTICHEESEBASE、FlagshipSelected。F02 保留 TerranALLAbilityBioSteel 和 TerranALLAbilityShieldGenerator，F05 保留 ProtossSTHCAbilityCloakModule。开局只发所需的已有被动，其他能力仍需按原升级菜单购买。

## 单位及升级核对

| 编号 | 训练单位 | 玩家阵营 | 原单位升级菜单参考 |
| --- | --- | --- | --- |
| F01 | SA3ReplicatorOverlord | Zerg | HiveCerebro 的升级链需补入新 ID |
| F02 | BlackOpSMinotaurBattlecruiser | Bop | BOBC、BOR |
| F03 | AdvancedScienceVessel | Terr | ASV |
| F04 | AdvProspectorVessel | Terr | SGY |
| F05 | ShadowMotherShips | DPrt | SMS |
| F06 | MayhemCarrier | Zerg | HAC |
| F07 | InfectionMimesis | Zerg | ABN |
| F08 | PrimalBroodlord | PZrg | BL |
| F09 | EbonyTerror | ZHyb | HWRH |
| F10 | Malignancy | Terr | LBT |
| F11 | Phantasm | ZHyb | ECAR |
| F12 | Battleship | Terr | HBS |
| F13 | SPCHeavyBattlecruiser | Terr | SHBC |
| F14 | InfestedMobileShipyard | Zerg | ABN、INFMS |
| F15 | CommandCarrier | Puri | DCM、PCC |

F06 至 F11 的原 UpgradeData.xml 没有直接指向这些单位属性的 EffectArray。仅有按钮不足以证明升级有效，需要在数据补丁内核对同模板的生命、护盾、护甲、奖励与技能效果。F09、F11 原单位的 HybR、HybP 未见于本图 RaceData，玩家阵营选用已有的 ZHyb。F14 保留原生登记使用的 Zerg。

## 验证范围

内存中应用补丁，给外部接口提供同签名占位定义，用工程现有 Galaxy 检查器核对，解析与绑定错误均为 0，未新增类型诊断。上线前仍须在真实训练路径验证下列情况。

- 未通过投票时无法发出训练命令。普通舰、随机舰、旧指挥舰的创建保持原路径。
- 同一队在开启互斥后，一个玩家排队会挡住队友的同型号，取消可恢复。另一队不受影响。
- 造好 15 艘舰各一次，记录 EventUnitCreatedAbil()、SA3_TrialChoice、实际旗舰槽、选舰升级、命数变化与升级前后属性。
- 首舰死亡后按原扣费规则重造同型号，禁止活舰重复训练和跨型号重造。首次死亡早于 150 秒时，旧舰延时换图不能覆盖重建舰。
- 存活、伤害、击杀与助攻按原规则变化，检查 F02、F05 的特殊被动和 F15 的仲裁者费用。
