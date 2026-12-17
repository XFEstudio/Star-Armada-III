"""Verify local test data and export statistics. Never open a player's own bank."""
import ast
import hashlib
import json
import math
import sys
from pathlib import Path
from statistics import median, mean
from xml.etree import ElementTree as ET

ROOT = Path("work/fleet")
OUT = Path("团战优化测试版")
MAP = "星系舰队III纯净版.SC2Map"


def read(path):
    return json.loads(path.read_text("utf8"))


def sample(name):
    rows = read(Path("work/api") / ("fleet-" + name) / "results.json")
    return [dict(session=name, **row) for row in rows]


def phases(row):
    # Time a sample by its *end* loop. Spawning the fleet at loop 832
    # counts towards battle; the first extra volley at 1088 counts as peak.
    t = row["times"]
    assert row["step"] == 4 and row["render"]
    assert [len(t[k]) for k in ("Base", "Fight", "Peak", "After")] == [64, 64, 64, 28]
    wave = t["Base"][-1:] + t["Fight"][:-1]
    peak = t["Fight"][-1:] + t["Peak"][:-1]
    return {"空闲": t["Base"][:-1], "首轮交火": wave, "密集弹着": peak,
            "团战合计": wave + peak, "后段": t["Peak"][-1:] + t["After"]}


def summarize(rows, names):
    def core(row):
        return {k: v for k, v in row["bank"].items()
                if "Writes" not in k and "TowerCallbacks" not in k}
    first = rows[0]
    assert len(first["states"]) == 28
    assert all(r["states"] == first["states"] and core(r) == core(first) for r in rows)
    assert first["bank"]["Sum"] == 43958 and first["bank"]["Errors"] == 0
    output = {}
    for version, name in zip(("国服1.2", "优化版"), names):
        selected = [r for r in rows if r["map"] == name]
        assert len(selected) * 2 == len(rows)
        assert all(s["bank"] == selected[0]["bank"] for s in selected)
        result = {}
        for phase in phases(first):
            groups = [phases(s)[phase] for s in selected]
            totals = [sum(t) for t in groups]
            values = sorted(n for t in groups for n in t)
            result[phase] = {
                "批次数": len(values), "每批中位数": round(median(values), 3),
                "每批P95": round(values[math.ceil(len(values)*.95)-1], 3),
                "最慢批次": round(max(values), 3),
                "每局总耗时中位数": round(median(totals), 3),
                "每局总耗时均值": round(mean(totals), 3),
                "各局总耗时": [round(n, 3) for n in totals],
            }
        output[version] = dict(局数=len(selected), 毫秒=result, 计数=selected[0]["bank"])
    return output


def bank(name, section):
    assert name in ("PanelOldG", "PanelNewG", "BountiesG", "DockG", "HangarG2", "PairEcho")
    file = Path.home() / "Documents/StarCraft II/Banks" / f"SA3Fleet{name}.SC2Bank"
    return {k.get("name"): int(k.find("Value").get("int"))
            for k in ET.parse(file).findall(f'.//Section[@name="{section}"]/Key')}


def tower(name):
    line = (ROOT / (name + ".log")).read_text("utf8").strip().splitlines()[-1]
    return dict(ast.literal_eval(line))


def verify(candidate):
    checks = read(ROOT / candidate / "verified.json")
    old = read(ROOT / "BattleG" / MAP.replace(".SC2Map", ".contents.json"))
    new = read(ROOT / "BattleH" / MAP.replace(".SC2Map", ".contents.json"))
    assert old.keys() == new.keys()
    assert {k for k in old if old[k] != new[k]} == {r"Base.SC2Data\GameData\ActorData.xml","(attributes)"}
    for d, key in [(Path("国服1.2版"), "base"), (OUT, "sha256")]:
        with (d / MAP).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == checks[key]
    hud = [bank(n, "Checks") for n in ("PanelOldG", "PanelNewG")]
    for v, writes in zip(hud, [84, 0]):
        assert v == dict(checks=1188, errors=0, unchanged=writes, shieldA=5000, shieldB=30000)
    dock = bank("DockG", "Test")
    ref = read(Path("国服1.2版/客户端验证.json"))["专项对照"]["DockTime"]
    assert dock == dict(ref, panel=dock["panel"]) and dock["panel"] > 0
    bounty = bank("BountiesG", "Bounty")
    assert bounty["samples"] == 306 and bounty["errors"] == 0 and bounty["done"] == 1
    assert "Verified: 306" in (ROOT / "BountiesG-verify.log").read_text("utf8")
    assert any(line.startswith("1350 ") for line in (ROOT / (candidate+".log")).read_text("utf8").splitlines())
    towers = tower("PerfTowerG")
    assert len(towers) == 156 and towers == tower("TowerB")
    assert "PASS:" in (ROOT / "HangarG2-verify.log").read_text("utf8")
    release = read(ROOT / candidate / MAP.replace(".SC2Map", ".contents.json"))
    assert release.keys() == new.keys()
    assert {k for k in new if new[k] != release[k]} == {"SA3Pure.galaxy","(attributes)"}
    original = (ROOT / "BattleH/SA3Pure.galaxy").read_bytes()
    restored = (ROOT / candidate / "SA3Pure.galaxy").read_bytes()
    panel = (ROOT / "link_panel.galaxy").read_bytes().replace(b'\r\n',b'\n')
    assert restored.count(panel)==1
    assert original == restored.replace(panel+b'\n',b'').replace(
        b' TriggerAddEventTimeElapsed(TriggerCreate("SA3_LinkInit"),15.0,c_timeGame);',b'')
    return dict(构建=checks, 加面板前脚本SHA256=old["SA3Pure.galaxy"], 血盾面板=hud,
                船坞=dock, 赏金校验数量=bounty["samples"], 塔身生成和槽位复用=bank("HangarG2","Hangar"),
                防御塔一致项=len(towers), 交付包测试终点=1350)


def multi(candidate, benchmark):
    from fleet.link_test import verify as check_signal
    from fleet.link_layout_test import verify as check_layout
    from fleet.lc4_check import evidence
    suffix = candidate.removeprefix("Battle")
    signals = check_signal("Signal" + suffix)
    layout = check_layout("List" + suffix)
    test = sample("PanelPair"+suffix)[0]
    assert test["label"]=="Signal"+suffix and sorted(test["players"])==[1,2]
    assert test["rows"][-1]["loop"]==912 and all(len(row["clients"])==2 for row in test["rows"])
    clock = bank("PairEcho","Clock")
    assert clock["active"]==2 and clock["pow23"]==clock["pow20"]==524287
    assert clock["pausedUnits"]>0 and clock["pauseElapsedX100"]==0 and clock["normalElapsedX100"]>0
    assert clock["scaleAfterX10000"]==10000 and clock["seen1"]>0 and clock["seen2"]>0
    proof=evidence()
    proof["actual_branch_and_event_rate"]="第三分支，依据同一版本独立测试中 Pow2I 的两个返回值推断。未执行原版管理脚本。"
    # Keep the measured build explicit when only the presentation changes.
    measured=benchmark.removeprefix("Battle")
    records=sample("PanelPair"+measured)
    assert len(records)==5 and records[0]["label"]=="Signal"+measured
    pairs=records[1:]
    assert [x["label"] for x in pairs]==["Pair120","Pair"+measured,"Pair"+measured,"Pair120"]
    report=[]
    raw=[]
    for game in pairs:
        assert sorted(game["players"])==[1,2]
        rows=game["rows"]
        assert [r["loop"] for r in rows]==[64,320,576]+list(range(580,1457,4))
        assert all(len(r["clients"])==2 for r in rows)
        # The observations are participant-scoped, including with map fog disabled.
        # Both must reach the requested loop. Do not treat a player's view as
        # an authoritative global list of all effects and invisible units.
        deltas=[abs(r["clients"][0][1]-r["clients"][1][1]) for r in rows]
        assert all(max(r["clients"][i][1] for r in rows)>250 for i in range(2))
        vals=[r["wall_ms"] for r in rows if 832<=r["loop"]<1344]
        assert len(vals)==128
        report.append(dict(地图=game["label"], 游戏循环终点=rows[-1]["loop"],
                           参与者=game["players"], 两端观察数量不同批次=sum(d>0 for d in deltas),
                           两端观察数量最大差=max(deltas), 参测单位数峰值=max(x[1] for r in rows for x in r["clients"]),
                           团战合计毫秒=round(sum(vals),3), 批次中位数毫秒=round(median(vals),3),
                           批次P95毫秒=sorted(vals)[math.ceil(len(vals)*.95)-1]))
        raw.append(dict(地图=game["label"], 列=["模拟循环","双端批次耗时毫秒","客户端1单位数","客户端2单位数"],
                        采样=[[r["loop"],r["wall_ms"],r["clients"][0][1],r["clients"][1][1]] for r in rows]))
    output=dict(客户端="5.0.15.98370",环境="同一台主机，两独立客户端，本地回环，非实时，同步推进，无额外图像回传",
                原图静态检查=proof, 独立时钟测试=clock, 提示版本=candidate, 面板测试=signals,
                单客户端十二人排版模拟=layout, 双端交战版本=benchmark, 双端交战=report, 双端原始记录=raw)
    (OUT/"多人同步测试.json").write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n","utf8")


if __name__ == "__main__":
    candidate = sys.argv[1]
    benchmark = sys.argv[2] if len(sys.argv)>2 else candidate
    assert candidate.startswith("Battle") and benchmark.startswith("Battle")
    normal = sample("FinalG") + sample("RepeatG1") + sample("RepeatG2") + sample("ReverseG")
    bursts = sample("BurstsG")
    second = sample("FinalH")
    effects = sample("BurstsH") + sample("ReburstsH")
    assert [len(x) for x in (normal,bursts,second,effects)] == [24,4,8,8]
    assert normal[0]["states"] == second[0]["states"] and bursts[0]["states"] == effects[0]["states"]
    summary = dict(客户端="5.0.15.98370", 随机种子=2701,
                   计时单位="毫秒，每批包含四个模拟循环、一次图像和状态回传，无实时锁步",
                   计时分段="按每批结束循环划分，空闲 580 至 828，交火 832 至 1084，密集弹着 1088 至 1340，后段 1344 至 1456",
                   交付版本=candidate, 专项=verify(candidate),
                   提示=f"此文件记录添加提示前的单客户端试验。{candidate} 的同步提示测试及 {benchmark} 的双端交战计时见多人同步测试.json。",
                   G常规=summarize(normal, ("Ref120", "FastG")),
                   G额外爆炸=summarize(bursts, ("Flare120", "FlareG")),
                   H常规=summarize(second, ("Ref120", "FastH")),
                   H额外爆炸=summarize(effects, ("Flare120", "FlareH")))
    (OUT / "对照测试.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2)+"\n","utf8")
    # Preserve every timing including outliers. Only the first game of each
    # scenario needs its state hashes as all other games match exactly.
    for series in (normal, bursts, second, effects):
        for r in series[1:]:
            del r["states"]
    (OUT / "原始采样.json").write_text(json.dumps(normal+bursts+second+effects, indent=2)+"\n","utf8")
    multi(candidate, benchmark)
