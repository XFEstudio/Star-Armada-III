"""Match the 19 opt-in ships' buttons, E menus and actor icons to their hulls."""
from copy import deepcopy
from xml.etree import ElementTree as ET

from fleet.cards import append, block, encode, get, gs, once, path
from fleet.registry import FLEET


FACES = {unit: f'SA3F{i:02d}' for i, (unit, _, _) in enumerate(FLEET, 1)}
FACES.update({
    'AdvancedAssimillatorDrone': 'BuildAdvancedAssimilatorDrone',
    'SpearOfAdun': 'BuildSpearOfAdun',
    'QueenArmada': 'BuildQueen',
    'PrototypeBattleship': 'BuildPrototypeBattleShip',
})
IMAGES = ('Icon', 'AlertIcon', 'TooltipImage')
ACTOR_IMAGES = ('UnitIcon', 'HeroIcon', 'GroupIcon/Image', 'Wireframe/Image')


def icons(ch, ar):
    """Return unit -> shipped icon, preserving SC2's catalog path notation."""
    btn = get(ch, ar, 'Button')
    return {unit: ET.fromstring(block(btn, 'CButton', face)).find('Icon').get('value')
            for unit, face in FACES.items()}


def _menu(ship):
    [button] = [b for b in ship.find('CardLayouts')
                if b.findtext('Type') is not None and b.find('Type').get('value') == 'Submenu']
    assert button.find('SubmenuCardId').get('value') == '0002'
    return button.find('Face')


def _assign(node, fields, icon):
    for field in fields:
        node.find(field).set('value', icon)


def _entry_menu(buttons, units, unit, icon, text):
    raw = block(units, 'CUnit', unit)
    menu = _menu(ET.fromstring(raw))
    old = menu.get('value')
    button = ET.fromstring(block(buttons, 'CButton', old))
    if all(button.find(k).get('value') == icon for k in IMAGES):
        return units, None
    # Several other hulls share this button. Change just this ship's reference,
    # keeping its grid position, submenu type, shortcut and custom key binding.
    new = 'SA3Menu' + FACES[unit]
    assert button.find('Hotkey').get('value') == 'E'
    assert button.find('Name') is None and button.find('Tooltip') is None
    button.set('id', new)
    _assign(button, IMAGES, icon)
    if button.find('HotkeyAlias') is None:
        ET.SubElement(button, 'HotkeyAlias', value=old)
    # PHBC's Chinese submenu title is missing. BC has the same generic title.
    name = 'Button/Name/' + ('TerranSubMenuBC' if old == 'TerranSubMenuPHBC' else old)
    tooltip = 'Button/Tooltip/' + old
    assert text[name] and text[tooltip]
    ET.SubElement(button, 'Name', value=name)
    ET.SubElement(button, 'Tooltip', value=tooltip)
    before = f'<Face value="{old}"'.encode()
    changed = once(raw, before, f'<Face value="{new}"'.encode())
    return once(units, raw, changed), encode(button)


def apply(ch, ar):
    actors = get(ch, ar, 'Actor')
    units = get(ch, ar, 'Unit')
    buttons = get(ch, ar, 'Button')
    strings = ch.get(gs.encode()) or ar.read_file(gs)
    text = dict(s.split('=', 1) for s in strings.decode('utf-8-sig').splitlines() if '=' in s)
    by_unit = {a.get('unitName', a.get('id')): a for a in ET.fromstring(actors)
               if a.tag == 'CActorUnit'}
    # The old training card substituted the uninfested Morros. Use the original
    # tentacled carrier's embedded art, including alerts and the hover preview.
    # Artemis also has a dedicated local Covert Ops wireframe and shield set.
    for unit in ('MayhemCarrier', 'BlackOpSMinotaurBattlecruiser'):
        icon = by_unit[unit].find('UnitIcon').get('value')
        assert ar.read_file(icon)[:4] == b'DDS '
        if unit == 'MayhemCarrier':
            assert icon.lower().endswith(r'\wireframe-terran-infestedmorros.dds')
        raw = block(buttons, 'CButton', FACES[unit])
        btn = ET.fromstring(raw)
        _assign(btn, IMAGES, icon)
        buttons = once(buttons, raw, encode(btn))
    ch[path('Button')] = buttons
    art = icons(ch, ar)
    additions = []
    for unit, icon in art.items():
        units, new = _entry_menu(buttons, units, unit, icon, text)
        if new is not None:
            additions.append(new)
        src = by_unit[unit]
        actor = deepcopy(src)
        _assign(actor, ACTOR_IMAGES, icon)
        # Keep wireframe and colored variants separate where both exist.
        if unit == 'InfectionMimesis':
            actor.find('Wireframe/Image').set('value', src.find('Wireframe/Image').get('value'))
        if unit == 'AdvProspectorVessel':
            gary = by_unit['MechMadScienceVessel']
            assert gary.find('Model').get('value') == actor.find('Model').get('value')
            _assign(actor, ('Wireframe/Image',), gary.find('Wireframe/Image').get('value'))
        if unit in ('AdvProspectorVessel', 'SPCHeavyBattlecruiser'):
            owner = 'MechMadScienceVessel' if unit == 'AdvProspectorVessel' else 'HeavyBattlecruiser'
            shields = by_unit[owner].findall('WireframeShield/Image')
            dest = actor.findall('WireframeShield/Image')
            assert len(dest) == len(shields) == 3
            for target, ref in zip(dest, shields):
                value = ref.get('value')
                assert ar.read_file(value)[:4] == b'DDS '
                target.set('value', value)
        if encode(src) != encode(actor):
            raw = block(actors, 'CActorUnit', src.get('id'))
            actor.tail = None
            actors = once(actors, raw, encode(actor))
    ch[path('Actor')] = actors
    ch[path('Unit')] = units
    ch[path('Button')] = append(buttons, additions)
    verify(ch, ar)
    return art


def verify(ch, ar):
    units = {u.get('id'): u for u in ET.fromstring(get(ch, ar, 'Unit'))}
    buttons = {b.get('id'): b for b in ET.fromstring(get(ch, ar, 'Button'))}
    actors = {a.get('unitName', a.get('id')): a for a in ET.fromstring(get(ch, ar, 'Actor'))
              if a.tag == 'CActorUnit'}
    art = icons(ch, ar)
    assert len(art) == len(set(art.values())) == 19
    for unit, image in art.items():
        face = _menu(units[unit]).get('value')
        assert buttons[face].find('Hotkey').get('value') == 'E'
        for b in (buttons[face], buttons[FACES[unit]]):
            assert all(b.find(k).get('value') == image for k in IMAGES)
        assert all(actors[unit].find(k).get('value') == image for k in ACTOR_IMAGES[:3])
    return art
