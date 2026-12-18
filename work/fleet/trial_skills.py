"""测试舰的选舰提示和舰内说明。图标直接取自各舰主指令卡。"""
import xml.etree.ElementTree as ET


gs = r"zhCN.SC2Data\LocalizedData\GameStrings.txt"
LIMIT = 1_997_500

# 各组依次对应 SA3TestYard 的 Train1 至 Train15，后四组是原生测试舰。
# 每一行列出主面板按钮 ID、中文技能名、效果摘要。只介绍该舰实际装配的能力。
SKILLS = (
    (
        ("StalkerlingAbility", "追踪者", "侦察前方并探测隐形单位"),
        ("TelekineticDevastationAbility", "灵能毁灭", "打击指定区域"),
        ("PsiBuildUpAbility", "灵能聚集", "提高自己或队友的能量上限，可叠加"),
        ("HiveMindDominanceAbility", "母巢心智统治", "暂时接管敌方异虫"),
    ),
    (
        ("HyperVelocityYamatoCannonAbility2", "超高速大和炮", "轰击目标区域"),
        ("StealthMediumNuclearTorpedoAbility", "隐形中型核子鱼雷", "再次施放可引爆"),
        ("LaunchElectricSmokeShell", "带电烟幕弹", "干扰隐形、探测和雷达"),
        ("EnergySiphonBeamAbility", "能量汲取光束", "吸取目标护盾为本舰回充"),
    ),
    (
        ("UnknownButton8", "伽马射线过载", "停止移动，提高射程和伤害"),
        ("IrradiateWarheadAbility", "辐射弹头", "攻击目标位置"),
        ("DefensiveMatrixAbility", "防御矩阵", "短暂保护友军"),
        ("EMShockWaveAbilityASV", "EMP 冲击波", "瘫痪周围敌我单位"),
    ),
    (
        ("Gary_aura1_Change", "支援光环", "切换治疗、充能或加速效果"),
        ("Garry_OverCharge", "光环超载", "启用强化光环"),
        ("PowerSettlete", "动力卫星", "收集并储存附近的零件"),
        ("SuperPower", "如此强大的力量！", "消耗能量重置冷却"),
    ),
    (
        ("CloakAuraOnAbility", "隐形光环", "掩护周围友舰"),
        ("ShadowShieldSurgeAbilityCommander", "暗影浪涌力场", "使友方星灵旗舰隐形并回盾"),
        ("Abnormality", "幻象体", "召唤无法造成伤害的分身"),
        ("ShadowWalk2", "暗影行走", "加速穿越单位，受击后解除"),
    ),
    (
        ("InfestedRagnarokSalvoAbility", "感染龙牙导弹齐射", "发射携带酸液的导弹"),
        ("StartWailsoftheDamnedAbility", "亡魂哀嚎", "沉默周围敌军"),
        ("ParticleBeamCannonAbility", "粒子光束炮", "朝指定方向开火"),
        ("BuildEliteShivaBomberAbilityHAC", "精英湿婆轰炸机", "建造轰炸机协助作战"),
    ),
    (
        ("TentacleGripAbilityLVLarge", "触手捕食", "将自身拉向目标"),
        ("ChargeAbility", "冲锋", "提高移速和攻速，结束后陷入疲惫"),
        ("InfestationMissileAbility", "感染核导弹", "感染人类单位"),
        ("ScourgesAbility", "爆蚊", "孵化限时爆蚊群"),
    ),
    (
        ("AcidBugBombAbility", "酸性飞虫炸弹", "对目标区域造成溅射伤害"),
        ("DormantScourgeEggsAbility", "休眠爆蚊卵", "盟友生命低于一半时孵化"),
        ("HatchBroodlordAbility", "孵化巢虫领主", "召唤另一只巢虫领主"),
        ("InhaleCloudAbilityGas", "吸取云雾", "采集周围的高能瓦斯"),
    ),
    (
        ("HeavyPsiBlastAbilitySolo", "重型灵能冲击", "轰击指定区域"),
        ("VoidTearAbility", "虚空撕裂", "打开裂隙召唤凶灵"),
        ("SightofAmonAbility", "埃蒙的视野", "照亮目标地点"),
        ("VoidTunnelOpeningAbility", "虚空隧道", "为己方舰队连接两地"),
    ),
    (
        ("EMShockWaveCruiseMissileAbility", "EMP 冲击波巡航导弹", "瘫痪爆炸范围内的敌我单位"),
        ("HurricaneMissilePodsAbility", "飓风导弹仓", "发射范围杀伤导弹"),
        ("DropECMSatelliteAbility", "ECM 卫星", "干扰敌舰并拦截导弹"),
        ("ReactorOverdriveability", "反应堆过载", "加快回能和冷却"),
    ),
    (
        ("PhaseShiftAbility", "相位转移", "暂时免疫伤害"),
        ("DestructiveWaveAbility", "毁灭波", "释放缓慢推进的大范围冲击波"),
        ("PsychoticRageAbility", "精神狂暴", "无差别攻击附近敌我单位"),
        ("BuildDeathGateAbility", "死亡之门", "部署防御塔"),
    ),
    (
        ("HeavyHighVelocityPlasmaBombardmentAbility", "重型高速等离子炮轰击", "齐射后主炮会过热"),
        ("MediumNuclearTorpedosAbility2", "堂吉诃德型重型核巡航鱼雷", "再次施放可引爆"),
        ("GaussTurrets", "高斯炮塔部署", "原地架设炮塔"),
        ("DeepSpaceRadarOnAbility", "深空雷达", "探测隐形单位"),
    ),
    (
        ("PrototypeSpectrumYamatoCannonAbli", "原型幻影大和炮", "轰击指定区域"),
        ("ChargedPlasmaClusterBulletAbli", "充能炮组", "增加等离子炮耗能以强化炮击"),
        ("EnergyFastChargerAbli", "快充电池", "迅速恢复能量"),
        ("SpecialRepairBT", "高级维修", "立即修复旗舰"),
    ),
    (
        ("DeployFleetEngineeringModeAbilityOnBOB", "舰队工程模式", "为友军开放修理和升级"),
        ("DeployECMPsiController", "灵能控制器", "指挥范围内的感染舰队"),
        ("ConvertBiomass", "生物质转化", "治疗附近异虫"),
        ("BuildInfestedHerculesAbility2", "感染大力神", "爆破装药需手动装填"),
    ),
    (
        ("BuildShadowObeliskAbility2", "净化者道标", "部署指挥建筑"),
        ("RepairSupportDroneB2", "支援无人机", "最多同时两架"),
        ("SA3CmdSummonNemesisAbility2", "护航舰队", "折跃护卫航母"),
        ("QuantumWaveWarheadAbility", "量子波弹头", "对目标周围造成溅射伤害"),
    ),
    (
        ("AssimilateAbility", "同化", "暂时接管敌方舰船"),
        ("CannibaliseAbility", "饕餮", "拆解敌方巨型单位获取资源"),
        ("RepairAbility", "修理", "让友舰维修和升级"),
        ("TimeJump", "时间跳跃", "暂时消失以规避攻击"),
    ),
    (
        ("ReinforcementsKhalaiCarriersAbility", "卡莱航母支援", "呼叫自主作战的援军"),
        ("MassRecallAbility", "群体召回", "召回指定区域的友军"),
        ("CloakAuraOnAbilityHSOA", "隐形光环", "消耗护盾掩护友舰"),
        ("DeployWarpForgeFieldModeAbility", "折跃锻造力场", "让舰队就地修理和升级"),
    ),
    (
        ("NestAbility", "虫卵", "选择孵化飞蛇或腐化者"),
        ("WormholeAbility", "虫洞", "呼叫异虫增援"),
        ("HiveMindControlNodeAbility", "母巢心智控制节点", "暂时控制附近仆从"),
        ("HiveClusterAbilityQN", "主巢", "生产虫卵并派工蜂采矿"),
    ),
    (
        ("RealityCollapseShell", "现实崩塌弹", "向正前方发射减速弹"),
        ("SummonVoidTunnel", "虚空隧道", "在目标位置开启隧道"),
        ("DefenceMissile", "导弹防御系统", "持续击落来袭导弹"),
        ("BloodDiscipleAbility2", "暗影特战队", "潜入人类或星灵舰船"),
    ),
)

NATIVE = (
    ("AdvancedAssimillatorDrone", ("AAD",),
     "借助小巧的机身潜入舰船，成功入侵可强化自身。装甲薄弱，接近目标时要避开火力网。"
     "<n/><n/>游戏风格：自适应 - 战斗<n/>难度：专家"),
    ("SpearOfAdun", ("BuildSpearOfAdun", "HSOA"),
     "指挥官专用。训练召唤者后，驶出基地和指挥模块范围，待冷却结束按 H 部署，消耗 1 点命数。"
     "建议在安全的矿区附近部署。舰载武器只能对付大型旗舰，请用护航舰队抵御战机。"
     "<n/><n/>游戏风格：防御 - 辅助<n/>难度：中等"),
    ("QueenArmada", ("QN",),
     "指挥官专用。需建造指挥模块。虫后擅长在后方孵化虫群，指挥仆从作战，并远程采矿。"
     "<n/><n/>游戏风格：自适应 - 支援<n/>难度：中等"),
    ("PrototypeBattleship", ("BuildPrototypeBattleShip", "PHBS"),
     "莫比斯舰队的防空战舰，可用密集炮火拦截敌方战机和导弹，借助实验性武器对付大型旗舰。"
     "<n/><n/>游戏风格：防空 - 支援<n/>难度：中等"),
)

TOOLTIPS = {
    "SA3BeaconInfo": "同化、饕餮、修理等技能会在出发点留下标记。稍后生成召回信标，满足召回条件时，无人机在信标处重生。信标存在时无法重复建造无人机。",
    "NeutralSubMenuResourceManagement": "选择兑换数量，在晶体矿与高能瓦斯之间转换资源，或抛出资源箱供队友拾取。",
    "TerranUmojSubMenuABILITIES": "研究同化、饕餮、修理和折跃等主动及被动技能。",
    "CloakFieldOnAbilityTBOp": "开启隐形力场。持续期间，移速降低 10%，护盾上限降低 50%，每秒额外消耗 45 点能量。",
    "LaunchElectricSmokeShell": "向指定区域发射 3 枚带电烟幕弹。烟幕使机械和机器人单位减速，干扰隐形、探测和雷达，敌我均受影响。",
    "EnergySiphonBeamAbility": "攻击巨型单位，削弱其护盾并为本舰回充护盾。",
    "TerranShieldSuperCapacitors": "护盾上限提高 3000 点，护盾护甲提高 30 点。能量汲取光束的护盾增益最多叠加 100 层。",
    "TerranElectricSmokeShell": "解锁带电烟幕弹。每次齐射消耗 3 发，最多储备 9 发。",
    "TerranThermitePlasmaPassive": "强化等离子炮，命中时有几率引燃目标，持续造成伤害。",
    "RealityCollapse": "减速带有现实崩塌标记的敌方巨型旗舰，短暂延迟后造成巨额伤害。",
    "RealityCollapseShell": "向正前方发射现实崩塌弹，减速命中的敌人，并标记生命低于 30% 的目标。",
    "BuildAbyssFieldCoreAbility": "建造深渊护盾核心，使区域内的敌我双方均无法交战。",
    "RotateInDirectionAbilityHSOA": "让舰体转向指定方向。",
    "psiInterferencemodlue": "每级使受干扰目标的护盾护甲再降低 0.5 点。",
}


def _value(node, attr):
    if attr in node.attrib:
        return node.get(attr)
    child = node.find(attr)
    return child.get("value", "") if child is not None else ""


def apply(ch, ar):
    def catalog(name):
        path = fr"Base.SC2Data\GameData\{name}Data.xml".encode()
        raw = ch.get(path) or ar.read_file(path)
        return {e.get("id"): e for e in ET.fromstring(raw) if e.get("id")}

    units, buttons, abilities = map(catalog, ("Unit", "Button", "Abil"))
    raw = ch.get(gs.encode()) or ar.read_file(gs.encode())
    lines = raw.decode("utf-8-sig").splitlines()
    strings = dict(row.split("=", 1) for row in lines if "=" in row)
    changes = {"Button/Tooltip/" + face: text for face, text in TOOLTIPS.items()}
    changes["Button/Name/SA3BeaconInfo"] = "先进召回信标（被动）"
    changes["Button/Name/CloakFieldOffAbility2"] = "关闭隐形力场"
    changes["Button/Name/ShadowShieldSurgeAbilityCommander"] = "暗影浪涌力场"

    ships = []
    for n in range(1, 16):
        alias = f"SA3F{n:02d}"
        slot = abilities["SA3TestYard"].find(f"InfoArray[@index='Train{n}']")
        intro = strings["Button/Tooltip/" + alias].split("<n/><n/><img ", 1)[0]
        if alias == "SA3F06":
            intro = "舰载机在外线牵制，用导弹压制远处目标，靠近敌舰后可用亡魂哀嚎干扰施法。"
        if alias == "SA3F10":
            intro = ("每 2 秒对 7 范围内的敌方旗舰造成 90 点酸蚀伤害。阵亡时在 10 范围内引发 300 点酸爆。"
                     "研究 EMP 后在基地按 E → R → G 装填，研究和装填各需 1000 能量。返回主面板按 R 选中敌舰发射，需 500 能量。")
        ships.append((_value(slot, "Unit"), (alias,), intro))
    ships.extend(NATIVE)
    for (unit_id, aliases, intro), skills in zip(ships, SKILLS, strict=True):
        unit = units[unit_id]
        links = {_value(x, "Link") for x in unit.findall("AbilArray")}
        main = {_value(x, "Face"): _value(x, "AbilCmd").split(",")[0]
                for x in unit.find("CardLayouts")}
        sections = [intro]
        for face, name, summary in skills:
            icon = _value(buttons[face], "Icon")
            cmd = main.get(face)
            if cmd not in links or cmd not in abilities or not icon:
                raise ValueError(f"{unit_id} 的技能或图标缺失 {face}")
            sections.append(f'<img path="{icon}"/>{name}　{summary}')
        for alias in aliases:
            changes["Button/Tooltip/" + alias] = "<n/><n/>".join(sections) + "<n/>"

    for i, line in enumerate(lines):
        key = line.partition("=")[0]
        if key in changes:
            lines[i] = key + "=" + changes[key]
    lines.extend(k + "=" + v for k, v in changes.items() if k not in strings)
    result = ("\r\n".join(lines) + "\r\n").encode("utf-8-sig")
    if len(result) > LIMIT:
        raise ValueError(f"简体中文文本超出预算 {len(result)} > {LIMIT}")
    ch[gs.encode()] = result


def info_cards(ch, ar):
    """Use the same passive E-page info tile as the 15 shared-yard ships."""
    from fleet.cards import append, block, encode, get, once, path
    from fleet.trial_icons import FACES

    data = get(ch, ar, 'Unit')
    beacon = ET.Element('CButton', id='SA3BeaconInfo')
    for field in ('Icon', 'AlertIcon', 'TooltipImage'):
        ET.SubElement(beacon, field, value=r'Assets\Textures\btn-ability-terran-scannersweep.dds')
    ch[path('Button')] = append(get(ch, ar, 'Button'), [encode(beacon)])
    data = once(data, b'Face="AdvdroneEvacbeacon"', b'Face="SA3BeaconInfo"')
    for unit, before in [('AdvancedAssimillatorDrone', None),
                         ('PrototypeBattleship', 'BasicsHeavyBattlecruiser'),
                         ('SummonerHSOA', None), ('SpearOfAdun', None), ('QueenArmada', None)]:
        face = FACES['SpearOfAdun' if unit == 'SummonerHSOA' else unit]
        raw = block(data, 'CUnit', unit)
        card = ET.fromstring(raw).find("CardLayouts[@CardId='0002']")
        if before:
            old = card.find(f"LayoutButtons[@Face='{before}']")
            assert old.get('Type') == 'Passive' and old.get('AbilCmd') is None
            changed = once(raw, f'Face="{before}"'.encode(), f'Face="{face}"'.encode())
        else:
            def pos(b, key):
                return b.get(key) if key in b.attrib else b.find(key).get('value')
            row, col = ('1', '3') if unit == 'AdvancedAssimillatorDrone' else ('0', '4')
            assert all((pos(b, 'Row'), pos(b, 'Column')) != (row, col) for b in card)
            item = ET.Element('LayoutButtons', Face=face, Type='Passive', Row=row, Column=col)
            i = raw.index(b'</CardLayouts>', raw.index(b'<CardLayouts CardId="0002"'))
            changed = raw[:i] + encode(item) + b'\r\n        ' + raw[i:]
        data = once(data, raw, changed)
    ch[path('Unit')] = data


def verify(ar):
    from fleet.trial_icons import FACES
    from fleet.cards import path
    units, btns = [{v.get("id"): v for v in ET.fromstring(ar.read_file(path(k)))} for k in ("Unit", "Button")]
    text = dict(row.split("=", 1) for row in ar.read_file(gs).decode("utf-8-sig").splitlines())
    for unit, face in {**FACES, 'SummonerHSOA': 'BuildSpearOfAdun'}.items():
        ship = units[unit]
        page = ship.find("CardLayouts[@CardId='0002']")
        [tile] = [v for v in page if v.get('Face') == face]
        assert tile.get("Type") == "Passive"
        tooltip = btns[face].find("Tooltip")
        intro = text[tooltip.get("value") if tooltip is not None else "Button/Tooltip/" + face]
        assert intro == text[ship.find("Description").get("value")]
        assert intro.count("<img ") == 4
