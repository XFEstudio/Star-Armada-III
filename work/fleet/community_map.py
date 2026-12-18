"""Build a map-only update from the verified CN 1.3 source."""
import hashlib
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

from editor_pack import dst, gs, mpyq, pack, unpacked, getblock
from fleet import native_trials, epimetheus, trial_skills, trial_icons, trial_markers, trial_research
from fleet.base import code

BASE = Path("国服1.3版") / dst
BASE_SHA = "41035cbeaf6636c403a8b1cb58332d8d9df6da1976c90a6ad78e3b671c85b461"
SITE = "sc.xfe.studio"
DOMAIN = SITE
GROUP = "849531097"
WEBSITE = "DocInfo/Website"
DESCRIPTION = "DocInfo/DescLong"
LOAD = "LoadingScreen/TextBody"
WELCOME = "Param/Value/6761A39D"
HEADER = b"DocumentHeader"
CONTACT = f'玩家社区 <c val="80FFFF">{DOMAIN}</c>　QQ 群 <c val="FFDA77">{GROUP}</c>'


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def parse_text(data):
    lines = data.decode("utf-8-sig").splitlines()
    result = dict(line.split("=", 1) for line in lines)
    assert len(lines) == len(result)
    return result


def update_text(data):
    values = parse_text(data)
    assert WEBSITE not in values and b"sc.xfe.studio" not in data
    changes = {
        DESCRIPTION: values[DESCRIPTION] + "<n/><n/>" + CONTACT,
        LOAD: values[LOAD].replace("如何游玩</s><n/>", "如何游玩</s><n/>" + CONTACT + "<n/>", 1),
        WELCOME: values[WELCOME].replace("查看教程。<n/>", "查看教程。<n/>" + CONTACT + "<n/>", 1),
    }
    for key, val in changes.items():
        assert val.count(CONTACT) == 1
        old = f"{key}={values[key]}\r\n".encode()
        assert data.count(old) == 1
        new = f"{key}={val}\r\n"
        if key == DESCRIPTION:
            new += f"{WEBSITE}={SITE}\r\n"
        data = data.replace(old, new.encode(), 1)
    assert parse_text(data) == {**values, **changes, WEBSITE: SITE}
    return data


def parse_header(data):
    pos = 48
    for _ in range(struct.unpack_from("<I", data, 44)[0]):
        pos = data.index(0, pos) + 1
    prefix = data[:pos]
    count = struct.unpack_from("<I", data, pos)[0]
    pos += 4
    entries = {}
    for _ in range(count):
        length = struct.unpack_from("<H", data, pos)[0]
        key = data[pos+2:pos+2+length].decode()
        pos += length + 2
        assert data[pos:pos+4] == b"NChz"
        length = struct.unpack_from("<H", data, pos+4)[0]
        entries[key] = data[pos+6:pos+6+length].decode()
        pos += length + 6
    assert pos == len(data) and len(entries) == count
    return prefix, entries


def update_header(data, values):
    prefix, entries = parse_header(data)
    assert WEBSITE not in entries and DESCRIPTION in entries and LOAD in entries
    # Remove obsolete forum and donation links from cached loading hints.
    for key in entries:
        if key in (DESCRIPTION, LOAD) or key.startswith("LoadingScreen/Help"):
            entries[key] = values[key]
    entries[WEBSITE] = values[WEBSITE]

    def sized(text):
        b = text.encode()
        return struct.pack("<H", len(b)) + b

    result = prefix + struct.pack("<I", len(entries)) + b"".join(
        sized(k) + b"NChz" + sized(v) for k, v in entries.items()
    )
    assert parse_header(result) == (prefix, entries)
    return result


def build(label):
    assert re.fullmatch(r"[\w-]+", label)
    assert sha(BASE) == BASE_SHA
    dest = Path("work/fleet") / label
    out = dest / dst
    a = mpyq.MPQArchive(str(BASE))
    text = update_text(a.read_file(gs))
    updates = {gs.encode(): text}
    native_trials.apply(updates, a)
    proto = epimetheus.apply(updates, a)
    trial_skills.apply(updates, a)
    icons = trial_icons.apply(updates, a)
    trial_skills.info_cards(updates, a)
    trial_research.apply(updates, a)
    markers = trial_markers.apply(updates, a)
    text = updates[gs.encode()]
    assert len(text) < 2000000
    values = parse_text(text)
    header = update_header(a.read_file(HEADER), values)
    for data in (text, header):
        assert not re.search(b"754496540|stararmada2[.]prophpbb[.]com|patreon[.]com", data, re.I)
    dest.mkdir()
    updates[HEADER] = header
    pack(BASE, out, updates.copy())
    b = mpyq.MPQArchive(str(out))
    assert a.files == b.files
    assert b.read_file(HEADER) == header and b.read_file(gs) == text
    entries = json.loads(out.with_suffix(".contents.json").read_text("utf8"))
    changes = []
    for key, digest in entries.items():
        if key == "(attributes)" or hashlib.sha256(unpacked(*getblock(a, key.encode()))).hexdigest() != digest:
            changes.append(key)
    assert set(changes) == {k.decode() for k in updates} | {"(attributes)"}
    assert b.read_file(code) == trial_markers.hud(native_trials.team_events(a.read_file(code)), icons)
    assert trial_icons.verify({}, b) == icons
    assert trial_markers.verify({}, b) == markers
    trial_skills.verify(b)
    assert b'SA3NativeLog' not in b.read_file(code)
    for key, expected in updates.items():
        assert b.read_file(key) == expected
    a.file.close()
    b.file.close()
    checks = {}
    for tool in ("check_lobby", "team_check"):
        checks[tool] = json.loads(subprocess.check_output([sys.executable, f"work/modes/{tool}.py", str(out)]))
    assert checks["team_check"]["variantRuns"] == 24832 and checks["team_check"]["fallbackRuns"] == 24
    report = dict(base=BASE_SHA, sha256=sha(out), entries=len(entries), changed=changes,
                  website=SITE, group=GROUP, strings_bytes=len(text), checks=checks,
                  native_trials=native_trials.ROUTES, prototype=proto, icons=icons, markers=markers)
    (dest / "verified.json").write_bytes((json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode())
    print("PASS", report["sha256"], changes, len(text))


if __name__ == "__main__":
    build(sys.argv[1])
