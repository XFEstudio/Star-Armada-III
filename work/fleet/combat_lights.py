"""Small, deterministic presentation-only patch for the CN 1.2 actor catalog.

Call check_terrain(archive) before apply(archive.read_file(ACTORS)).
No frame timers, game-speed changes or player-specific simulation state.
"""
from collections import Counter
from hashlib import sha256
import re
from xml.etree import ElementTree as ET


ACTORS = rb'Base.SC2Data\GameData\ActorData.xml'
SOURCE = 'd6b28236aa5cf6f8ca57bf8ed6c222b3545500ae3e6a7653bb3226a6299ab0fd'
TERRAIN = 'ef275089a4b72b1f5db8a393253bf516f2dc1cd9fd3c8904f68c48a6e5bbb57f'

# These generic parents have no TerrainSquibs in their base chain. Avoid all
# other parents, e.g. SpineCrawler2's separately named RippleStandard group.
# Also skip names found in other installed actor catalogs.
WATER = {
    ('CActorUnit', 'GenericUnitStandard'): ('TerrainSquibHarnessContinuous', 'WaterRippleMassive2'),
    ('CActorMissile', 'GenericAttackMissile'): ('YamatoTerrainSquibHarnessOneShot', 'WaterSplashMassive'),
}
AMBIGUOUS = {'Abomination', 'Battleship', 'Amon', 'WarpRagnaMissileAttackMissile'}


def check_terrain(archive):
    """Only strip water queries on the flat UlnarDirt map with an empty WATR."""
    if (archive.read_file(b't3Water') != b'WATRn' + bytes(27)
            or sha256(archive.read_file(b't3Terrain.xml')).hexdigest() != TERRAIN
            or b'water' in archive.read_file(b'Objects').lower()):
        raise ValueError('Terrain changed, recheck water before stripping ripple actors')


def _plan(raw):
    if sha256(raw).hexdigest() != SOURCE:
        raise ValueError('Expected the unmodified CN 1.2 ActorData.xml')
    root = ET.fromstring(raw)
    lights = {'Create ' + a.attrib['id'] for a in root.findall('CActorDoodad')
              if not a.get('parent') and a.find('Model') is not None
              and a.find('Model').get('value', '').startswith('LightOmni')
              and a.find('Host') is None and a.find('HostSiteOps') is None
              and all(e.get('Send', '').split(' ')[0] in ('SetScale', 'Destroy')
                      for e in a.findall('On'))}
    inherited = {a.get('parent') for a in root}
    groups = Counter()
    water = {}
    for actor in root:
        name = actor.get('id', '')
        if actor.tag == 'CActorUnit' and name.startswith('Detonation'):
            for event in actor.findall('On'):
                if (not len(event) and set(event.attrib) == {'Terms', 'Send'}
                        and event.get('Send') in lights):
                    groups[name, event.get('Terms'), event.get('Send')] += 1
        visual = WATER.get((actor.tag, actor.get('parent')))
        if not visual or name in inherited or name in AMBIGUOUS:
            continue
        blocks = actor.findall('TerrainSquibs')
        if len(blocks) != 1:
            continue
        block = blocks[0]
        visuals = block.findall('Visuals')
        if (len(visuals) == 1 and block.find('GroupName') is None
                and visuals[0].attrib == dict(TerrainPhysicsMaterial='Water',
                                               ActorModel=visual[0], ModelLink=visual[1])):
            water[name] = actor.tag
    if (Counter(n for n in groups.values() if n > 1) != {2: 6, 3: 23, 5: 3, 6: 3, 12: 2}
            or Counter(water.values()) != {'CActorUnit': 222, 'CActorMissile': 139}):
        raise ValueError('Unexpected light or water groups in actor catalog')
    return water, {key: n - 2 for key, n in groups.items() if n > 2}


_ACTOR = re.compile(rb'(?ms)^    <(CActorUnit|CActorMissile) id="([^"]+)"[^>\r\n]*(?<!/)>\r\n.*?^    </\1>\r\n')
_SQUIBS = re.compile(rb'(?ms)^        <TerrainSquibs\b[^>]*>\r\n.*?^        </TerrainSquibs>\r\n')
_CREATE = re.compile(rb'(?m)^        <On Terms="([^"]+)" Send="(Create [^"]+)"/>\r\n')


def apply(raw: bytes) -> bytes:
    """Keep the first two identical lights for each event. Do not reserialize XML."""
    water, extra = _plan(raw)
    counts = Counter()

    def patch(match):
        name = match[2].decode()
        block = match[0]
        if name in water:
            block = _SQUIBS.sub(b'', block)

        def cap(event):
            key = name, event[1].decode(), event[2].decode()
            counts[key] += 1
            return b'' if key in extra and counts[key] > 2 else event[0]

        return _CREATE.sub(cap, block) if name.startswith('Detonation') else block

    return _ACTOR.sub(patch, raw)


def verify(before: bytes, after: bytes) -> dict:
    """Prove byte-for-byte equivalence after restoring the permitted omissions.

    Walk the original lines independently of the substitution regexes. An
    omission must be a whole water-only block or a third-or-later light in
    the same actor with the same terms. Account for every input/output byte.
    """
    water, extra = _plan(before)
    ET.fromstring(after)
    pos = 0
    actor = None
    seen = Counter()
    removed = Counter()
    skipped = set()
    lines = iter(before.splitlines(keepends=True))
    for line in lines:
        if line.startswith((b'    <CActorUnit id="', b'    <CActorMissile id="')):
            actor = line.split(b'"')[1].decode()
        elif line.startswith(b'    </CActor'):
            actor = None
        if actor in water and line.startswith(b'        <TerrainSquibs'):
            skipped.add(actor)
            for end in lines:
                if end.strip() == b'</TerrainSquibs>':
                    break
            else:
                raise ValueError('Unterminated water element')
            continue
        if actor and actor.startswith('Detonation') and line.startswith(b'        <On '):
            event = ET.fromstring(line)
            key = actor, event.get('Terms'), event.get('Send')
            if key in extra and set(event.attrib) == {'Terms', 'Send'}:
                seen[key] += 1
                if seen[key] > 2:
                    removed[key] += 1
                    continue
        if not after.startswith(line, pos):
            raise ValueError(f'Unrelated actor change at byte {pos} in {actor}')
        pos += len(line)
    if pos != len(after) or removed != extra or skipped != water.keys():
        raise ValueError('Incomplete or additional changes to ActorData.xml')
    return dict(removed_light_creates=sum(removed.values()), affected_detonations=len(removed),
                removed_water_queries=dict(Counter(water.values())), sha256=sha256(after).hexdigest())
