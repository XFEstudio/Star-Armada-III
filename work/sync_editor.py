"""Synchronize the two deliverables after editor_verify.py and a short Terran test.

From the project root run Python with -B work/sync_editor.py [--tag saved-editor].
No game, editor, network access or map changes are required.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import runpy
import struct
import sys
from xml.etree import ElementTree as ET

WORK = Path(__file__).resolve().parent
ROOT = WORK.parent
EDITOR = WORK / "editor"
MAP = ROOT / "星系舰队III纯净版.SC2Map"
REPORT = ROOT / "星系舰队III-权限核查与改动说明.md"
RECORD = ROOT / "校验记录.json"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / ".deps"))
import mpyq
from google.protobuf import text_format
from s2clientprotocol import sc2api_pb2 as sc


def load(path):
    return path.read_text(encoding="utf-8-sig")


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def verify_map(old, digest, locales=("zhCN", "enUS")):
    # editor_verify.py already read and checked every MPQ block against its CRC and MD5.
    # Bind its manifest to this exact file, then independently check the script and metadata.
    verified = json.loads(load(EDITOR / f"verified-{digest[:10]}.json"))
    require((verified["sha256"], verified["file"], verified["bytes"]) ==
            (digest, MAP.name, MAP.stat().st_size), "地图与归档校验清单不符")
    entries = verified["entry_sha256"]
    ar = mpyq.MPQArchive(str(MAP))

    def read(name):
        data = ar.read_file(name)
        require(hashlib.sha256(data).hexdigest() == entries[name], name)
        return data

    try:
        names = {s.decode() for s in ar.files}
        require(names | {"(listfile)", "(attributes)"} == entries.keys(), "归档目录")
        require({n for n in names if n.lower().endswith((".galaxy", ".sc2lib"))} ==
                {"MapScript.galaxy", "SA3Pure.galaxy"}, "脚本清单")
        require(not any(n.lower().endswith("userdata.xml") for n in names), "出现额外数据表")
        doc = ET.fromstring(read("DocumentInfo"))
        deps = [x.text for x in doc.findall("Dependencies/Value")]
        header = read("DocumentHeader")
        count = struct.unpack_from("<I", header, 44)[0]
        hd = [s.decode() for s in header[48:].split(b"\0")[:count]]
        require(sorted(deps) == sorted(hd) == sorted(verified["dependency_names"]), "依赖声明")
        for locale in locales:
            text = read(locale + r".SC2Data\LocalizedData\GameStrings.txt").decode("utf-8-sig")
            require("DocInfo/Name=" + MAP.stem in text.splitlines() and
                    "欢迎来到" + MAP.stem + "！" in text, locale)
        require(MAP.stem.encode() in header and b"SA3FairLocal" in read("BankList.xml"), "名称或存档")
        components = ET.fromstring(read("ComponentList.SC2Components"))
        require(components.findtext("DataComponent[@Type='trig']") == "Triggers", "触发器组件")
        trigger = ET.fromstring(read("Triggers"))
        element, = trigger.findall("Element")
        require(element.get("Type") == "CustomScript" and element.findtext("InitFunc") ==
                "SA3_Initialize" and element.findtext("ScriptCode").strip() == 'include "SA3Pure"'
                and trigger.find("Root/Item").get("Id") == element.get("Id"), "自定义脚本")
        wrapper = read("MapScript.galaxy").decode("utf-8-sig")
        require(wrapper.count('include "SA3Pure"') == wrapper.count("SA3_Initialize();") == 1
                and "libNtve_InitLib();" in wrapper, "初始化入口")
        before = (WORK / "local.galaxy").read_bytes()
        require(hashlib.sha256(before).hexdigest() == old["entry_sha256"]["MapScript.galaxy"]
                and before.count(b"void InitMap()") == 1, "旧版主脚本")
        code = read("SA3Pure.galaxy")
        require(code == before.replace(b"void InitMap()", b"void SA3_Initialize()"), "主体脚本改动")
        callbacks = re.findall(rb'\bl11llIII1\("([^"]+)"', code)
        require(len(callbacks) == 128 and len(set(callbacks)) == 126 and
                set(callbacks) <= set(re.findall(rb"\bbool\s+(\w+)\(", code)), "固定回调")
        require(not re.search(rb"\b(?:KickFromGame|PlayerHandle|PlayerSetState)\s*\(|\d+-S2-\d+-\d+",
                              code + wrapper.encode()), "出现账号或强制操作调用")
    finally:
        ar.file.close()
    return verified


def verify_run(tag, digest):
    require(re.fullmatch(r"[\w-]+", tag), "测试目录名")
    folder = WORK / "api" / tag
    log = load(WORK / (tag + ".log"))
    info = text_format.Parse(load(folder / "info.txt"), sc.ResponseGameInfo())
    require(info.map_name == MAP.stem and Path(info.local_map_path).name == MAP.name and
            len(info.player_info) == 1 and info.player_info[0].type == sc.Participant, "客户端地图或人数")
    require(f"local map {MAP.name} sha256 {digest}" in log and "test returned True" in log
            and "action errors" not in log and "API error" not in log, "实测日志或哈希不匹配")
    deps = ast.literal_eval(re.search(r"^game " + re.escape(MAP.stem) + r" (\[.*?\]) ", log, re.M)[1])
    require(set(deps) <= {f"Mods/{mod}.SC2Mod" for mod in ["Core", "Liberty", "Swarm", "Void"]}
            | {f"Campaigns/{mod}.SC2Campaign" for mod in ["Liberty", "Swarm", "Void", "VoidStory"]}
            and "Mods/Void.SC2Mod" in deps and "Campaigns/VoidStory.SC2Campaign" in deps, "实测依赖")
    data = sc.ResponseData.FromString((folder / "data.pb").read_bytes())
    names = {u.unit_id: u.name for u in data.units}
    frames = {}
    for path in sorted(folder.glob("loop*.pb")):
        response = sc.Response.FromString(path.read_bytes())
        obs = response.observation
        require(response.status == sc.in_game and not obs.player_result and
                not obs.action_errors and not response.error, path.name)
        state = obs.observation
        loop = state.game_loop
        if loop == 160:
            require(any(c.message == "-vote Terran" for c in obs.chat), "人类投票")
        frames[loop] = dict(minerals=state.player_common.minerals, vespene=state.player_common.vespene,
                            observed_units=len(state.raw_data.units),
                            owned=[names[u.unit_type] for u in state.raw_data.units if u.owner == 1])
    require(list(frames) == [0, 64, 160, 320, 640, 1120] and
            all("FlagshipDock" in f["owned"] for i, f in frames.items() if i >= 160)
            and all(frames[1120][k] > frames[160][k] for k in ("minerals", "vespene")), "实测采样")
    rep = folder / "LocalTest.SC2Replay"
    v = runpy.run_path(str(ROOT / ".deps/s2protocol/versions/protocol98745.py"))
    ar = mpyq.MPQArchive(str(rep))
    try:
        hdr = v["decode_replay_header"](ar.header["user_data_header"]["content"])
        details = v["decode_replay_details"](ar.read_file("replay.details"))
    finally:
        ar.file.close()
    version = ".".join(str(hdr["m_version"]["m_" + k]) for k in ("major", "minor", "revision", "build"))
    require(hdr["m_elapsedGameLoops"] == max(frames) and len(details["m_playerList"]) == 1
            and details["m_title"].decode() == MAP.stem and f'game_version: "{version}"' in log, "回放")
    case = dict(map_sha256=digest, participants=1, client_title=info.map_name, replay_title=MAP.stem,
                replay=rep.relative_to(ROOT).as_posix(), replay_sha256=sha(rep), replay_loops=max(frames),
                in_game_frames=list(frames), vote="-vote Terran", action_errors=0, frames=frames,
                loaded_mods=deps, log=f"work/{tag}.log")
    return dict(client=version, mode="SC2 API, local, one participant, stepped", tests=[case],
                not_tested=["multiplayer", "Battle.net hosting", "complete match result", "cross-game persistence"])


def update_record(old, verified, test):
    entries = verified["entry_sha256"]
    before = old["entry_sha256"]
    checks = old["checks"]
    analysis = {k: checks.pop(k) for k in ("script_parse_errors", "script_bind_errors",
                "typecheck_diagnostics", "top_level_statements", "script_sha256")}
    checks["before_editor"] = dict(sha256=old["sha256"], bytes=old["bytes"],
                                   read_back_entries=checks["read_back_entries"], analysis=analysis)
    checks["before_editor_gameplay_test"] = checks.pop("gameplay_test")
    checks["rename"]["result_sha256"] = old["sha256"]
    checks.update(read_back_entries=len(entries), gameplay_test=test, script="SA3Pure.galaxy",
                  script_sha256=entries["SA3Pure.galaxy"], wrapper_sha256=entries["MapScript.galaxy"])
    checks["editor"] = dict(component_list="ComponentList.SC2Components", trigger_type="CustomScript",
                            init_function="SA3_Initialize", original_gui_recovered=False,
                            main_script_change="void InitMap() -> void SA3_Initialize()",
                            added=sorted(entries.keys() - before.keys()), removed=sorted(before.keys() - entries.keys()),
                            changed=sorted(k for k in before.keys() & entries.keys() if before[k] != entries[k]))
    old.update(verified)
    return old


def make_report(record):
    previous = load(EDITOR / "pre-editor-report.md")
    c = record["checks"]
    diff = c["editor"]
    t = c["gameplay_test"]
    case = t["tests"][0]
    start, end = case["frames"][160], case["frames"][1120]
    declared = [s.split("file:")[-1] for s in record["dependency_names"]]
    require(declared and set(declared) <= set(case["loaded_mods"]), "依赖与本地实测不匹配")
    lines = ["**国服发布**　正在验证国服发布流程。目标为公开、锁定，尚未确认大厅可玩。"]
    if REPORT.exists() and json.loads(load(RECORD))["sha256"] == record["sha256"]:
        lines = [line for line in load(REPORT).splitlines() if line.startswith("**国服发布**")] or lines
    status = lines[0]
    naming = ""
    if record["sha256"].startswith("2386105a67"):
        naming = """**发布前修订**　原图的 5 项武器、投射物和引擎效果名称触发了编辑器的粗俗用语检查。本版改用「重型攻城炮弹」「引擎超载」等名称，同步更新 11 份游戏数据文件及本地化文本、快捷键和预载索引。11 份 XML 撤回名称替换后与上一版逐字节一致，两份 Galaxy 脚本也与上一版一致。以下测试使用改名后再次由编辑器保存的文件。

"""
    deps = "、".join(f"`{s}`" for s in declared)
    report = f"""# 星系舰队III纯净版｜权限核查与改动说明

**交付版本**　[{MAP.name}](./{MAP.name})　·　{record["bytes"]:,} 字节　·　2026 年 12 月 17 日

**核查结论**　原图有按玩家记录强制判负、禁言、指定账号踢人和转移单位的代码。副本已移除下表所列入口和外部管理数据依赖。编辑器重存版已通过本机单人开局测试。更名前的两局长测还覆盖了舰船生成、移动和交战奖励。多人联机与完整结算尚未实测。

{status}

## 编辑器修复与当前版本实测

{naming}**编辑器提示**　保存时日志曾提示 6 处内置界面布局引用缺失。关闭旧文档时还出现过过场动画命令无效的警告。这些提示未阻止加载、保存或单人开局。过场和全部界面尚未逐项验证。

**打开和保存**　补齐缺失的 `ComponentList.SC2Components`、`Triggers`、版本信息及触发器名称后，地图已在编辑器中重新保存。修正字体、颜色和界面装饰引用，移除缺失模板的 8 个角饰。文档声明的官方依赖为 {deps}。实测时客户端加载了 {len(case["loaded_mods"])} 个官方模组和战役组件，未加载外部管理包。

**脚本维护**　触发器编辑器中有一个自定义脚本项。原有纯净版的逻辑放在 `SA3Pure.galaxy` 中。逐字节对比发现，唯一改动是将入口 `InitMap` 改名为 `SA3_Initialize`。`MapScript.galaxy` 负责加载脚本、初始化原生库并调用一次该入口。原图逐项可视化的触发器树没有恢复。

**单人测试**　客户端 {t["client"]} 载入本页末尾指纹对应的重存版。`{case["vote"]}` 投票后，第 160 帧已有旗舰船坞（`FlagshipDock`）。到第 1,120 帧，矿物从 {start["minerals"]:,} 增至 {end["minerals"]:,}，瓦斯从 {start["vespene"]} 增至 {end["vespene"]}。6 次采样均处于对局中，未收到动作错误。[本局回放](./{case["replay"]})记录了相同的地图名、1 名参与者和 1,120 帧。此局只验证开局及早期运行。

## 编辑器修复前的名称核验

"""
    history = previous.split("## 纯净版名称核验\n\n", 1)[1].split("## 副本的变化与复核结果", 1)[0]
    history = history.replace("地图文件名、文档头中英韩", "当时的地图文件名、文档头中英韩")
    history = history.replace("[新回放]", "[更名后、修复前的回放]")
    history = history.replace("本文件没有发布到战网，也没有改变战网的房间权限或账号状态。",
                              "本地改动不改变战网的房间权限或账号状态。")
    report += history
    findings = previous.split("## 副本的变化与复核结果", 1)[1].split("- 重新打开归档", 1)[0]
    findings = findings.replace("成品只含一个 Galaxy 脚本。", "当前归档有主体脚本和初始化脚本各一份。")
    findings = findings.replace("仅声明本机自带的 Void 和 VoidStory 依赖。", "官方依赖见上文。")
    count = c["read_back_entries"]
    report += "## 副本的变化与复核结果" + findings
    report += (f"- 已重新读取并校验重存版的 {count - 2:,} 个内容文件和 2 个归档内部条目。与编辑器修复前相比，"
               f"新增 {len(diff['added'])} 项、修改 {len(diff['changed'])} 项、删除 {len(diff['removed'])} 项。"
               "逐项 SHA-256 和变更清单见[校验记录](./校验记录.json)。\n"
               "- 在重存版主体脚本中重新核对了 128 处固定名称引用，涉及的 126 个回调均有定义。\n")
    analysis = previous.split("- 使用 [Plaxtony]", 1)[1].split("## 文件指纹", 1)[0]
    analysis = analysis.replace("128 处固定名称引用涉及 126 个不同回调，均有定义。", "")
    report += "- 编辑器修复前使用 [Plaxtony]" + analysis.replace("解析成品", "解析当时的纯净版脚本")
    table = previous.split("## 文件指纹", 1)[1]
    table = table.replace("纯净版主图", "编辑器修复前主图").replace("纯净版脚本（与更名前一致）", "编辑器修复前脚本（与更名前一致）")
    rows = [("编辑器重存版主图", record["sha256"]), ("主体 SA3Pure.galaxy", c["script_sha256"]),
            ("入口 MapScript.galaxy", c["wrapper_sha256"]), ("重存版单人回放", case["replay_sha256"])]
    current = "".join(f"| {name} | `{value}` |\n" for name, value in rows)
    return report + "## 文件指纹" + table.replace("| 编辑器修复前主图", current + "| 编辑器修复前主图")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", default="saved-editor")
    args = parser.parse_args()
    old = json.loads(load(EDITOR / "pre-editor-checks.json"))
    digest = sha(MAP)
    verified = verify_map(old, digest)
    test = verify_run(args.tag, digest)
    record = update_record(old, verified, test)
    report = make_report(record)
    data = json.dumps(record, ensure_ascii=False, indent=2) + "\n"
    require(report.count("\n| ") >= 34 and digest in report and record["checks"]["script_sha256"] in report,
            "报告完整性")
    require(not re.search(r"[a-z]:[\\/]Users[\\/]|[0-9]+-S2-[0-9]+-[0-9]+", data + report, re.I),
            "报告中含个人路径或账号标识")
    require(sha(MAP) == digest, "核验期间地图已变更")
    RECORD.write_text(data, encoding="utf-8")
    REPORT.write_text(report, encoding="utf-8")
    print("Verified", record["sha256"], len(record["entry_sha256"]), test["tests"][0]["replay_sha256"])


if __name__ == "__main__":
    main()
