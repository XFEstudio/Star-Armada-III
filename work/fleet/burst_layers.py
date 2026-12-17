"""Slim stacked nuclear visuals only. Preserve damage, warning and blast radius."""
from hashlib import sha256
import re
from xml.etree import ElementTree as ET

EXPECTED = "85ce7b2e96db278ca9d012e214f8de3847da85a3e5550c7103ca59eecba37011"


def apply(raw):
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("Check the affected nuclear visuals again")
    root = ET.fromstring(raw)
    models = {a.get("id"): a for a in root.findall("CActorModel")}
    lights = {a.get("id") for a in root.findall("CActorDoodad")
              if a.find("Model") is not None and a.find("Model").get("value").startswith("LightOmni")}
    edits = {}
    tint = set()
    for unit in root.findall("CActorUnit"):
        name = unit.get("id", "")
        if not name.startswith("Detonation"):
            continue
        children = [e.get("Send")[7:] for e in unit.findall("On")
                    if e.get("Terms") == "ActorCreation" and e.get("Send", "").startswith("Create ")]
        if len(children) < 6 or not all(k in models and models[k].find("Model") is not None
                                       for k in children[:4]):
            continue
        group = [models[k] for k in children[:4]]
        if [a.find("Model").get("value") for a in group] != ["SJHyperionYamatoAttackImpact"]*2 + ["BlastWave"]*2:
            continue
        assert all(a.get("parent") == "ModelAnimationStyleOneShotNoOrphan" for a in group)
        scales = [float(a.find("Scale").get("value")) for a in group]
        assert scales[0] == scales[1] and scales[2] > scales[3]
        # A is the normal impact and C is the larger of the concentric rings.
        # Keep both and every conditional upgrade-dependent scale.
        assert "SOpPointDown" not in group[0].find("HostSiteOps").get("Ops")
        flashes = [k for k in children if k in lights]
        assert len(flashes) == 2 and flashes[0] == flashes[1]
        edits[name] = (children[1], children[3], flashes[0])
        tint.update([children[0], children[2]])
    assert len(edits) == 17
    # Only delete the selected Create lines, never reserialize unrelated XML.
    lines = []
    removed = 0
    changed = 0
    actor = None
    for line in raw.splitlines(keepends=True):
        if line.startswith(b'    <CActor'):
            actor = next(iter(re.findall(rb' id="([^"]+)"', line)), b'').decode()
        if actor in edits and line.startswith(b'        <On '):
            event = ET.fromstring(line)
            if (set(event.attrib) == {"Terms","Send"} and event.get("Terms") == "ActorCreation"
                    and event.get("Send") in {"Create "+k for k in edits[actor]}):
                # Leave exactly one copy of the identical light.
                if event.get("Send") != "Create "+edits[actor][-1] or lines[-1] == line:
                    removed += 1
                    continue
        if actor in tint and b'Terms="ActorCreation" Send="SetTintColorBlendPair {' in line:
            assert line.count(b" 20.000000}") == 1
            line = line.replace(b" 20.000000}", b" 2.000000}")
            changed += 1
        if actor in tint and b'Terms="ActorCreation" Send="GlowStart"' in line:
            # The impact models already contain bright additive particles.
            # Attenuate the center but keep the outer ring at its normal opacity.
            if b'SJHyperionYamatoAttackImpact' in ET.tostring(models[actor]):
                line = line.replace(b"GlowStart", b"SetOpacity 0.500000")
            else:
                continue
        lines.append(line)
    assert removed == len(edits)*3 and changed == len(tint), (removed,changed,len(tint))
    out = b"".join(lines)
    result = ET.fromstring(out)
    for unit in result.findall("CActorUnit"):
        key = unit.get("id")
        if key not in edits:
            continue
        sends = [e.get("Send") for e in unit.findall("On")]
        assert ["Create "+k in sends for k in edits[key]] == [False,False,True]
        assert sends.count("Create "+edits[key][-1]) == 1
    return out,dict(groups=sorted(edits),removed_models=2*len(edits),
                    removed_extra_lights=len(edits),tinted_models=changed)
