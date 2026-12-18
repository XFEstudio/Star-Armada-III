"""Private research faces for test ships whose commands use another hull's text."""
from decimal import Decimal
from xml.etree import ElementTree as ET

from fleet.cards import append, block, encode, get, gs, once, path


ENGINES = {
    "SA3ReplicatorOverlord": ("ZergSpeedExpoUpgHCRB", "SA3Engine01"),
    "MayhemCarrier": ("TerranEnginesExpoUpgHDD", "SA3Engine06"),
    "InfectionMimesis": ("ZergSpeedExpoUpgBL", "SA3Engine07"),
    "PrimalBroodlord": ("ZergSpeedExpoUpgBL", "SA3Engine08"),
    "Malignancy": ("TerranEnginesExpoUpgLBT", "SA3Engine10"),
    "Phantasm": ("ProtossIonEnginesECAR", "SA3Engine11"),
}
ADUN = {
    "ProtossReinforcementsPsiBoltDrones": (
        "SA3AdunPsiSupport", "在目标位置召唤灵能闪电无人机。增援单位独立行动，数量随升级增加。"),
    "ProtossReinforcementsKhalaiCarriers": (
        "SA3AdunKhalaiSupport", "在目标位置召唤携带侦察机的卡莱航母。增援单位独立行动，数量随升级增加。"),
}


def _engine_text(unit, cmd, abilities, upgrades):
    # Follow this slot's command, even when two hulls share the original button.
    ability, index = cmd.split(",")
    slot = abilities[ability].find(f"InfoArray[@index='{index}']")
    upgrade = upgrades[slot.get("Upgrade")]
    lines = []
    for field, label in (("Speed", "最大速度"), ("TurningRate", "转向速度")):
        ref = f"Unit,{unit},{field}"
        effects = upgrade.findall(f"EffectArray[@Reference='{ref}']")
        if not effects:
            continue
        [effect] = effects
        assert effect.get("Operation", "Add") == "Add"
        delta = format(Decimal(effect.get("Value")).normalize(), "f")
        lines.append(f'{label}　<d ref="{ref}" precision="4"/>，每级 +{delta}')
    assert lines, (unit, cmd)
    return "<n/>".join(lines)


def apply(ch, ar):
    def catalog(kind):
        return {x.get("id"): x for x in ET.fromstring(get(ch, ar, kind))}

    units, buttons = get(ch, ar, "Unit"), get(ch, ar, "Button")
    abilities, upgrades = catalog("Abil"), catalog("Upgrade")
    raw = ch.get(gs.encode()) or ar.read_file(gs)
    texts = {}
    additions = []

    def bind(unit, page, old, new, text=None):
        nonlocal units
        before = block(units, "CUnit", unit)
        card = ET.fromstring(before).find(f"CardLayouts[@CardId='{page}']")
        [slot] = [x for x in card if x.get("Face") in (old, new)]
        assert slot.get("Type") == "AbilCmd"
        tip = "Button/Tooltip/" + new
        content = text or _engine_text(unit, slot.get("AbilCmd"), abilities, upgrades)
        if tip in texts:
            assert content == texts[tip]
        elif f'id="{new}"'.encode() not in buttons:
            button = ET.fromstring(block(buttons, "CButton", old))
            assert button.find("Name") is None and button.find("Hotkey") is not None
            button.set("id", new)
            ET.SubElement(button, "Name", value="Button/Name/" + old)
            if button.find("HotkeyAlias") is None:
                ET.SubElement(button, "HotkeyAlias", value=old)
            for tag in ("Tooltip", "AlertTooltip"):
                node = button.find(tag)
                if node is None:
                    node = ET.SubElement(button, tag)
                node.set("value", tip)
            additions.append(encode(button))
        texts[tip] = content
        if slot.get("Face") == old:
            after = once(before, f'Face="{old}"'.encode(), f'Face="{new}"'.encode())
            units = once(units, before, after)

    for unit, (old, new) in ENGINES.items():
        bind(unit, "0003", old, new)
    for unit in ("SummonerHSOA", "SpearOfAdun"):
        for old, (new, text) in ADUN.items():
            bind(unit, "0004", old, new, text)

    lines = raw.decode("utf-8-sig").splitlines()
    pending = dict(texts)
    for i, line in enumerate(lines):
        key = line.partition("=")[0]
        if key in pending:
            lines[i] = key + "=" + pending.pop(key)
    lines.extend(k + "=" + v for k, v in pending.items())
    result = ("\r\n".join(lines) + "\r\n").encode("utf-8-sig")
    assert len(result) - len(raw) < 4000 and len(result) <= 1_997_500
    ch[path("Unit")] = units
    ch[path("Button")] = append(buttons, additions) if additions else buttons
    ch[gs.encode()] = result
