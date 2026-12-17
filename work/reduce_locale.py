"""Propose two in-memory localization changes for the cntext01 map.

Run python -B work/reduce_locale.py for a read-only self-test. The caller may
pass an open mpyq archive to change(). No files are packed or written here.
"""
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "editor" / "cntext01" / "星系舰队III纯净版.SC2Map"
GS = br"zhCN.SC2Data\LocalizedData\GameStrings.txt"
BUTTON = br"Base.SC2Data\GameData\ButtonData.xml"
SCRIPT = b"SA3Pure.galaxy"
PREFIX = b"Button/Tooltip/"
EFFECT = b"Effect/Name/"
PUBLISH_HEADER = b"GameStringsData"
LIMIT = 1_990_000
ORIGINAL = {
    GS: "566a03fac30b3d5a9fcd1e44a40200b2d78d913a943524b996546745cfa149f2",
    BUTTON: "9c456862f1f8d97b1eb56cfd8694ae487f26617a679b3acf81a10c25c7d25c0f",
    SCRIPT: "35cb4d657c1fc8dd2bbc677c8b8dec150a63a51e728be26a24c57276b1e0b38d",
}
OPEN = re.compile(rb'^    <CButton id="([^"]+)">\r\n', re.M)


def require(condition, why):
    if not condition:
        raise ValueError(why)


def parse_strings(data):
    require(data.startswith(b"\xef\xbb\xbf"), "Missing UTF-8 BOM")
    raw = data[3:].splitlines(keepends=True)
    require(all(row.endswith(b"\r\n") and b"=" in row for row in raw), "Unexpected string table")
    values = dict(row[:-2].split(b"=", 1) for row in raw)
    require(len(values) == len(raw), "Duplicate text keys")
    return values


def reference_index(ar, values):
    # The decoded script hash is pinned to the version reviewed for dynamic
    # lookups. Its two button-field lookups are Name and Icon (table slot 86).
    # Slot 67 queries a behavior Name. No button name, icon or behavior changes.
    docs = [b"\n".join(values.values())]
    suffixes = (b".xml", b".txt", b".galaxy", b".sc2layout", b".sc2style",
                b".sc2cutscene", b".sc2lib", b".sc2components")
    for name in ar.files:
        if name == GS:
            continue
        if name.lower().endswith(suffixes) or name in (b"DocumentInfo", b"DocumentHeader",
                                                     b"MapInfo", b"Objects", b"Triggers"):
            data = ar.read_file(name)
            if name.lower().endswith(b".galaxy"):
                # Decode escaped bytes inside each literal before testing fragments.
                fragments = []
                for literal in re.findall(rb'"((?:[^"\\]|\\.)*)"', data):
                    literal = re.sub(rb'\\x([0-9a-fA-F]{2})', lambda m: bytes([int(m[1], 16)]), literal)
                    fragments.append(literal.lower())
                require(not any(s.strip(b"/") in (b"button", b"tooltip", b"effect", b"but", b"ton",
                                                  b"tool", b"tip", b"eff", b"ect")
                                for s in fragments), "Review dynamic lookup fragments")
                docs.append(b"\n".join(fragments))
            docs.append(data)
    blob = b"\n".join(docs).lower().replace(b"\0", b"")
    require(b"effect/name/" not in blob and not re.search(rb"\beffect\s*,[^,\r\n]+,\s*name\b", blob),
            "An effect label may be displayed")
    # Keep complete suffixes, even for non-ASCII names and names with spaces.
    n = max(len(k) for k in values)
    windows = [blob[m.start():m.start()+n] for m in re.finditer(rb"button/tooltip/", blob)]
    return b"\n".join(windows)


def resolve_buttons(xml, values):
    root = ET.fromstring(xml)
    result = {}
    for entry in root:
        require(entry.tag == "CButton" and set(entry.attrib) == {"id"}, "Unexpected button inheritance")
        button_id = entry.get("id").encode()
        require(button_id not in result and len(entry.findall("Tooltip")) <= 1, "Ambiguous button")
        field = entry.find("Tooltip")
        key = field.get("value", "").encode() if field is not None else PREFIX + button_id
        result[button_id] = (key, values.get(key), field is not None)
    return result


def _proposal(ar):
    require([name for name in ar.files if name.lower().endswith(b"gamestrings.txt")] == [GS],
            "Review additional languages before merging text")
    original = {name: ar.read_file(name) for name in ORIGINAL}
    for name, digest in ORIGINAL.items():
        require(hashlib.sha256(original[name]).hexdigest() == digest, f"Review changed input {name!r}")
    table = original[GS]
    xml = original[BUTTON]
    values = parse_strings(table)
    refs = reference_index(ar, values)
    buttons = resolve_buttons(xml, values)
    count = Counter(k.lower() for k in values)
    # Preserve mixed-language labels, markup, ambiguous case and all names
    # visible through button, behavior, unit, upgrade and weapon catalogs.
    effects = {k for k, v in values.items() if k.startswith(EFFECT) and k.isascii()
               and v and v.isascii() and b"<" not in v and count[k.lower()] == 1}
    groups = defaultdict(list)
    editable = set()
    for k, v in values.items():
        if not k.startswith(PREFIX) or not v or count[k.lower()] != 1:
            continue
        ident = k[len(PREFIX):]
        if not re.fullmatch(rb"[A-Za-z0-9_]+", ident):
            continue
        # A key already used as a unit description can be the canonical copy.
        # Never delete that key or change a button with an explicit Tooltip.
        if k.lower() in refs:
            groups[v].append(k)
        elif ident in buttons and not buttons[ident][2]:
            editable.add(k)
            groups[v].append(k)
    mapping = {}
    for group in groups.values():
        canonical = min(group, key=lambda k: (k in editable, len(k), k))
        for key in group:
            if key != canonical and key in editable and len(key) + len(values[key]) + 3 >= 200:
                mapping[key] = canonical
    removed = effects | set(mapping)
    require(not removed.intersection(mapping.values()), "Alias chain")
    require(all(k.lower() not in refs and values[k] == values[v] for k, v in mapping.items()),
            "Changed or directly referenced tooltip")
    reduced = table[:3] + b"".join(row for row in table[3:].splitlines(keepends=True)
                                    if row.split(b"=", 1)[0] not in removed)
    new_values = parse_strings(reduced)
    require(new_values == {k: v for k, v in values.items() if k not in removed}, "Changed retained text")
    require(len(PUBLISH_HEADER) + len(reduced) < LIMIT, "Not enough safe text savings")

    def insert(match):
        key = PREFIX + match[1]
        if key not in mapping:
            return match[0]
        return match[0] + b'        <Tooltip value="' + mapping[key] + b'"/>\r\n'

    updated = OPEN.sub(insert, xml)
    after = resolve_buttons(updated, new_values)
    require(buttons.keys() == after.keys(), "Changed set of buttons")
    for ident, (key, text, explicit) in buttons.items():
        expected = (mapping.get(key, key), text, explicit or key in mapping)
        require(after[ident] == expected, f"Changed button text {ident!r}")
    # Reversing only the known insertions must recover every byte, including
    # all original numerical fields, selectors, hotkeys and XML formatting.
    pattern = re.compile(OPEN.pattern + rb'        <Tooltip value="([^"]+)"/>\r\n', re.M)

    def reverse(match):
        if mapping.get(PREFIX + match[1]) == match[2]:
            return match[0].split(b"\r\n", 1)[0] + b"\r\n"
        return match[0]

    require(pattern.sub(reverse, updated) == xml, "Other XML changes detected")
    stats = dict(checked_buttons=len(buttons), removed_ascii_effect_labels=len(effects),
                 identical_tooltips_merged=len(mapping), game_strings_bytes=len(reduced),
                 publish_bytes_with_prefix=len(PUBLISH_HEADER) + len(reduced))
    return {GS: reduced, BUTTON: updated}, stats


def change(ar):
    """Return proposed MPQ overrides only. The caller owns the archive."""
    return _proposal(ar)[0]


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(HERE.parent / ".deps"))
    import mpyq
    archive = mpyq.MPQArchive(str(SOURCE))
    try:
        changes, report = _proposal(archive)
        print(report)
        for filename, content in changes.items():
            print(filename.decode(), len(content), hashlib.sha256(content).hexdigest())
    finally:
        archive.file.close()
