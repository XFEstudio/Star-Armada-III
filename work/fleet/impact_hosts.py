"""Use the game's minimal visual host only for high-frequency invisible impact units.

The gameplay unit, creation effect, kill forwarding, sight, and timed life are
intact. Retain UnitBirth, _Unit, _Selectable, and every explicit child actor.
"""
import xml.etree.ElementTree as ET

HOSTS=(
    "DetonationANYPROJECTILETEMPDummySpecial",
    "DetonationAntiMatterMissileDummy",
    "DetonationLancerMissileDummy",
    "DetonationSyrexMissileDummy",
    "DetonationGattlingShellDummy",
    "DetonationGattlingShellDummySpecial",
    "DetonationFlakShellDummy",
    "DetonationRagnarokMissileDummy",
)

def apply(raw,units):
    ids={x.get('id'):x for x in ET.fromstring(units).findall('CUnit')}
    actors={x.get('id'):x for x in ET.fromstring(raw).findall('CActorUnit')}
    before=raw
    for k in HOSTS:
        u=ids[k]
        a=actors[k]
        assert a.get('unitName')==k and a.get('parent')=='GenericUnitStandard'
        assert a.find('Model').get('value')=='Invisible'
        assert {'Uncommandable','Unselectable','Untargetable','NoScore','Invulnerable'} <= {
            x.get('index') for x in u.findall('FlagArray') if x.get('value')=='1'}
        assert {'TimedLifeDetonationYamatoDummy','0UNIVERSALACTORTERMINATOR'} <= {
            x.get('Link') for x in u.findall('BehaviorArray')}
        assert all((x.get('Terms') in ('ActorOrphan','UnitDeath') and x.get('Send')=='Destroy')
                   or (x.get('Terms')=='ActorCreation' and x.get('Send').startswith('Create '))
                   for x in a.findall('On'))
        prefix=f'<CActorUnit id="{k}" parent="GenericUnit'.encode()
        assert raw.count(prefix)==1
        raw=raw.replace(prefix+b'Standard"',prefix+b'Minimal"')
    restored=raw
    for k in HOSTS:
        key=f'<CActorUnit id="{k}" parent="GenericUnit'.encode()
        assert raw.count(key+b'Minimal"')==1
        restored=restored.replace(key+b'Minimal"',key+b'Standard"')
    assert restored==before
    ET.fromstring(raw)
    return raw
