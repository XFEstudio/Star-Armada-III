"""Use the native world-space build marker lifecycle for the voted fleet."""
import re
from xml.etree import ElementTree as ET

from fleet.base import code
from fleet.cards import DOCKS, append, block, encode, get, gs, keys, once, path
from fleet.native_trials import ROUTES
from fleet.registry import FLEET
from fleet.trial_icons import icons


ABBR = ("RPL", "BOBC", "ASV", "GRY", "SMS", "MAY", "MIM", "PBL", "EBT",
        "MAL", "PHM", "HBS", "SHBC", "IFMBS", "PCC")
STAGES = (("Start", "Create"), ("Cancel", "Destroy"), ("Finish", "Destroy"))
COLORS = {"Zerg": "DA9BFF", "Protoss": "61D9FF", "Terran": "FF7878"}
NATIVE = [("BuildAdvancedAssimilatorDrone", "TrainFlagshipDockTerranUmojan", 3,
           "AdvancedAssimillatorDrone"), *ROUTES.values()]


def hud(script, art):
    # Only change the icon literals, leaving the score panel's reveal rules intact.
    original = re.search(rb"string SA3_TrialIcon\(int i\)\{.*?\n\}", script, re.S)[0]
    changed = original
    for idx, unit in enumerate(keys, 1):
        icon = art[unit].replace("\\", "/").encode("ascii")
        pattern = rb'(if\(i==' + str(idx).encode() + rb'\)\{return ")[^"]+(";\})'
        changed, count = re.subn(pattern, lambda m: m[1] + icon + m[2], changed)
        assert count == 1
    return once(script, original, changed)


def terms(train, stage, unit):
    return f"AbilTrain.{train}.{stage}; AbilTrainProduced {unit}"


def displayed(art, unit):
    return art["SpearOfAdun" if unit == "SummonerHSOA" else unit]


def apply(ch, ar):
    art = icons(ch, ar)
    actors = get(ch, ar, "Actor")
    data = ch[gs.encode()]
    template = block(actors, "CActorText", "TerranBuildBCImageText")
    new = []
    for idx, (unit, short) in enumerate(zip(keys, ABBR, strict=True), 1):
        name = f"SA3BuildF{idx:02}"
        marker = ET.fromstring(template)
        marker.set("id", name + "ImageText")
        marker.find("Text").set("value", name + "Text")
        for (stage, send), event in zip(STAGES, marker.findall("On")):
            assert event.get("Send") == send
            event.set("Terms", terms("SA3TestYard", stage, unit))
        new.append(encode(marker))
        color = COLORS[FLEET[idx - 1][2]]
        data += (f'{name}Text=<img path="{art[unit]}"/><n/>'
                 f'<s val="AchievementFramePoints_Terr"><c val="{color}">{short}</c></s>\r\n').encode()
    old = block(actors, "CActorText", "TerranBuildPEPImageText")
    assert old.count(b"AbilTrain.TrainHiveNestZergMoebius.") == 3
    actors = once(actors, old, old.replace(b"AbilTrain.TrainHiveNestZergMoebius.",
                                          b"AbilTrain.TrainQuantumGateSec."))
    ch[path("Actor")] = append(actors, new)
    for (_, _, _, unit), short in zip(NATIVE, ("AAD", "PEP", "HSOA", "QN"), strict=True):
        key = f'TerranBuild{short}Text=<img path="'.encode()
        assert data.count(key) == 1
        prev = data.split(key)[1].split(b'"', 1)[0]
        data = once(data, key + prev, key + displayed(art, unit).encode())
        line = next(line for line in data.splitlines() if line.startswith(key))
        bright = {"AAD": "Terran", "PEP": "Terran", "QN": "Zerg", "HSOA": "Protoss"}
        data = once(data, line, re.sub(rb'<c val="[0-9A-Fa-f]{6}">',
                                      f'<c val="{COLORS[bright[short]]}">'.encode(), line))
    ch[gs.encode()] = data
    ch[code] = hud(ch[code], art)
    return verify(ch, ar)


def verify(ch, ar):
    art = icons(ch, ar)
    catalog = {k: ET.fromstring(get(ch, ar, k)) for k in ("Actor", "Abil")}
    events = {}
    for actor in catalog["Actor"]:
        if actor.tag == "CActorText":
            for event in actor.findall("On"):
                events.setdefault(event.get("Terms"), []).append((actor, event.get("Send")))
    data = ch.get(gs.encode()) or ar.read_file(gs)
    strings = dict(line.split("=", 1) for line in data.decode("utf-8-sig").splitlines())
    docks = [ET.fromstring(block(get(ch, ar, "Unit"), "CUnit", dock)) for dock in DOCKS]
    routes = [(f"SA3F{i:02}", "SA3TestYard", i, unit) for i, unit in enumerate(keys, 1)] + NATIVE
    result = {}
    for face, train, idx, unit in routes:
        item = catalog["Abil"].find(f"./*[@id='{train}']/InfoArray[@index='Train{idx}']")
        assert item.find("Unit").get("value") == unit
        for dock in docks:
            [button] = [b for c in dock.findall("CardLayouts") for b in c if b.get("Face") == face]
            assert button.get("AbilCmd") == f"{train},Train{idx}"
        for stage, send in STAGES:
            [(actor, actual)] = events[terms(train, stage, unit)]
            assert actual == send
            if stage == "Start":
                marker = actor
            assert actor is marker
        text = strings[marker.find("Text").get("value")]
        assert text.startswith(f'<img path="{displayed(art, unit)}"/><n/>')
        result[unit] = marker.get("id")
    assert len(set(result.values())) == 19
    return result
