"""B06. Keep all unrelated bytes (including new ship additions) unchanged."""
from xml.etree import ElementTree as ET
import mpyq

FIXED = ['B06']
UPGRADES = br'Base.SC2Data\GameData\UpgradeData.xml'
UNITS = br'Base.SC2Data\GameData\UnitData.xml'
RESEARCH = 'HybridALLLinearUpgrade6'

def apply(ar:mpyq.MPQArchive) -> dict[bytes,bytes]:
    units = ET.fromstring(ar.read_file(UNITS))
    if units.find('CUnit[@id="NemesisPhantom"]') is None or units.find('CUnit[@id="NemesisPhantome"]') is not None:
        raise ValueError('Unexpected unit names in B06 source')
    data = ar.read_file(UPGRADES)
    old = b'<EffectArray Reference="Unit,NemesisPhantome,LifeArmorLevel" Value="1"/>'
    new = old.replace(b'NemesisPhantome,',b'NemesisPhantom,')

    def check(raw, target):
        focus = ET.fromstring(raw).find('CUpgrade[@id="'+RESEARCH+'"]')
        if focus is None:
            raise ValueError('Missing '+RESEARCH)
        armor = [(x.get('Reference'), x.get('Value'), x.get('Operation')) for x in focus.findall('EffectArray')
                 if x.get('Reference','').startswith(('Unit,NemesisPhantom,LifeArmor','Unit,NemesisPhantome,LifeArmor'))]
        if armor != [('Unit,NemesisPhantom,LifeArmor','4',None), (target,'1',None)]:
            raise ValueError('Unexpected phantom upgrade in '+RESEARCH)

    if data.count(old)!=1 or new in data:
        raise ValueError('Unexpected B06 source')
    check(data,'Unit,NemesisPhantome,LifeArmorLevel')
    updated = data.replace(old,new,1)
    check(updated,'Unit,NemesisPhantom,LifeArmorLevel')
    return {UPGRADES:updated}
