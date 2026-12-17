"""Native equipment and same-research Unit effects for the seven trial hulls."""
import re
from xml.etree import ElementTree as ET

UNIT=br'Base.SC2Data\GameData\UnitData.xml'
ABIL=br'Base.SC2Data\GameData\AbilData.xml'
UPGRADE=br'Base.SC2Data\GameData\UpgradeData.xml'
DONORS={
    'SA3ReplicatorOverlord':'HiveCerebro',
    'MayhemCarrier':'MorrosHeavyCarrier',
    'InfectionMimesis':'Abomination',
    'PrimalBroodlord':'BroodlordArmada',
    'EbonyTerror':'WraithArmada',
    'Malignancy':'LiberatorAssault',
    'Phantasm':'EclipseCarrier',
}

def once(text,old,new):
    if not old or text.count(old)!=1:
        raise ValueError('Expected one match for '+old[:90])
    return text.replace(old,new,1)

def record(src,key,tag='CUnit'):
    m=re.search(r'<('+tag+r') id="'+re.escape(key)+r'"[^>]*>.*?</\1>',src,re.S)
    if not m:
        raise ValueError('Missing record '+key)
    return m[0]

def card(src,key=''):
    pattern='<CardLayouts'+(' CardId="'+key+'"' if key else '')+'>'
    return re.search(pattern+'.*?</CardLayouts>',src,re.S)[0]

def add_lines(src,kind,ids):
    last=list(re.finditer(r'^        <'+kind+r'\b[^\r\n]*?/>',src,re.M))[-1].end()
    assert all(f'<{kind} Link="{name}"' not in src for name in ids)
    return src[:last]+''.join(f'\r\n        <{kind} Link="{name}"/>' for name in ids)+src[last:]

def buttons(src,skills):
    found=re.findall(r'^            <LayoutButtons [^>\r\n]*?AbilCmd="([^,]+),[^>\r\n]+?/>',src,re.M)
    assert set(skills)<=set(found),set(skills)-set(found)
    return ''.join(line for line in src.splitlines(True) if any('AbilCmd="'+key+',' in line for key in skills))

def extend_card(src,new):
    return once(src,'        </CardLayouts>',new+'        </CardLayouts>')

def carrier(ship,donor):
    ship=add_lines(ship,'WeaponArray',['LaunchGriffinHACA','LaunchPlasmaCruiserHACB'])
    main=['FlagshipEngineeringMode','TacticalWarpDriveMassive','ParticleBeamCannon',
          'BuildParticleBeamCannonPlatform','BuildEliteShivaBomber','BuildFullScaleInvasionProtocol','RhinoArmorBlocksSlot5']
    # FighterAutoLaunchOn actually enables the disabled Griffin weapon.
    ship=add_lines(ship,'AbilArray',main[1:]+['WeaponSystemSwitchFighterLaunchAuto','TrainAmmoReloadHAC','RagnarokLaunchHAC'])
    ship=add_lines(ship,'BehaviorArray',['CruiserBaySystemBase'])
    first=card(ship)
    first_clean=re.sub(r'^            <LayoutButtons Row="0" Column="0"/>\r\n','',first,flags=re.M)
    # Match the HAC main card's hold and launcher slots. The explicit move
    # button stays available on page 0002 in addition to standard right-click.
    move=next(line for line in first.splitlines(True) if 'AbilCmd="move,Move"' in line)
    first_clean=once(first_clean,move,'')
    first_clean=once(first_clean,buttons(first_clean,['move']),buttons(card(donor),['move']))
    ship=once(ship,first,extend_card(first_clean,buttons(card(donor),main+['RagnarokLaunchHAC'])))
    sub=card(ship,'0002')
    src=card(donor,'0002')
    # Replace the disconnected TerranLove slot with the real paired launcher toggle.
    sub2=once(sub,buttons(sub,['TerranLove']),buttons(src,['WeaponSystemSwitchFighterLaunchAuto']))
    ammo=next(x for x in re.findall(r'            <LayoutButtons>\s*.*?</LayoutButtons>\r\n',src,re.S)
              if 'SubmenuCardId value="0009"' in x)
    # Retain the original conversion/drop prices, but separate the hotkeys
    # from those of ammunition management and customization.
    resources=buttons(sub2,['ResourceConverterGasMineral','ResourceConverterMineralGas','JettisonResourcesTerranSmall'])
    sub2=once(sub2,resources,'')
    entry=next(line for line in src.splitlines(True) if 'SubmenuCardId="0008"' in line)
    ship=once(ship,sub,extend_card(sub2,ammo+entry+once(move,'Column="0"','Column="4"')))
    res_card='<CardLayouts CardId="0008">'+'\r\n'+resources
    res_card+=next(line for line in src.splitlines(True) if 'Type="CancelSubmenu"' in line)+'        </CardLayouts>'
    # Keep the HAC research IDs and slots but correct three obsolete faces.
    ship=once(ship,card(ship,'0004'),card(donor,'0004'))
    src=card(donor,'0009')
    src=re.sub(r'^.*?AbilCmd="TrainAmmoReloadHAC,Train(?:29|30)".*?\r\n','',src,flags=re.M)
    return once(ship,card(ship,'0007'),card(ship,'0007')+'\r\n        '+res_card+'\r\n        '+src)

def mimesis(ship,donor):
    # This command card researches ZergALLAbilityInfestedWarpDrive, not the
    # normal Terran drive. Keep Mimesis's own nuclear core ability.
    ship=once(ship,'<AbilArray Link="WarpDriveTerranLarge"/>','<AbilArray Link="WarpDriveInfestedTerranLarge"/>')
    ship=add_lines(ship,'AbilArray',['TentacleGripABN','AfterBurner','InfestationMissile'])
    main=once(card(donor),'EjectNuclearCoreABN,Execute','EjectNuclearCore,Execute')
    ship=once(ship,card(ship),main)
    return once(ship,'Face="TerranWarpDriveActive"','Face="TerranInfestedWarpDriveActive"')

def broodlord(ship,donor):
    # All four actions already exist on this unit. Drop pods have a research
    # slot but no corresponding command or ability on the unfinished hull.
    skills=['Scourge','AcidBugBombCocoon','DormantScourgeEggs','BuildBroodlord']
    if 'AbilityBuyUpgradesBL,Research11"' in ship:
        ship=add_lines(ship,'AbilArray',['DropPodsBL'])
        ship=once(ship,'Face="ZergAcidPulseActive"','Face="ZergDropPodsActiveBL"')
        skills.append('DropPodsBL')
    # The duplicate A/B entries overlaid the technology and skills links.
    # The two actual hangar buttons remain in column 2.
    for key in ('BroodlordHangarA','BroodlordHangarB'):
        rows=buttons(card(ship,'0002'),[key]).splitlines(True)
        if len(rows)!=2 or 'Column="0"' not in rows[0] or 'Column="2"' not in rows[1]:
            raise ValueError('Unexpected hangar layout: '+key)
        ship=once(ship,rows[0],'')
    return once(ship,card(ship),extend_card(card(ship),buttons(card(donor),skills)))

def upgrades(src,units,abilities):
    # Restrict the copy to exact research buttons, including special upgrades
    # such as Cruiser Bay Systems. No legacy, ability, effect or weapon edits.
    selected={}
    for target,donor in DONORS.items():
        unit=units[target]
        mounted={n.get('Link') for n in unit.findall('AbilArray')}
        commands={n.get('AbilCmd') for n in unit.iter('LayoutButtons')}
        research={item.get('Upgrade') for a in mounted if a in abilities
                  for item in abilities[a].findall('InfoArray') if item.get('Upgrade')
                  and a+','+item.get('index','') in commands}
        if len(research)<5:
            raise ValueError('No valid research card for '+target)
        for r in research:
            selected.setdefault(r,{})[donor]=target
    count=dict.fromkeys(DONORS,0)
    def amend(m):
        original=m[0]
        donors=selected.get(m[1],{})
        if not donors:
            return original
        added=[]
        for line in original.splitlines(True):
            match=re.search(r'<EffectArray [^>]*?Reference="Unit,([^,]+),([^"]+)"',line)
            if not match or match[1] not in donors:continue
            target=donors[match[1]]
            replacement=line.replace('Unit,'+match[1]+',','Unit,'+target+',',1)
            if target=='MayhemCarrier' and 'Operation="Set"' in line:
                # Morros starts with a placeholder one-point shield. Copying
                # Set here would reduce Mayhem's 16000 shield / 20 armor to
                # 1500 / 2 and double its native 5-second repair delay.
                if match[2]=='LifeRegenDelay':continue
                if match[2] not in {'LifeRegenRate','ShieldRegenRate','ShieldsMax','ShieldArmor'}:
                    raise ValueError('Unexpected Morros override '+match[2])
                replacement=once(replacement,'Operation="Set" ','')
            field='Reference="Unit,'+target+','+match[2]+'"'
            if field in original or any(field in prev for prev in added):
                raise ValueError('Duplicate '+m[1]+' '+field)
            added.append(replacement)
            count[target]+=1
        if not added:return original
        end=original.rfind('    </CUpgrade>')
        if end<0:raise ValueError(m[1])
        return original[:end]+''.join(added)+original[end:]
    updated=re.sub(r'<CUpgrade id="([^"]+)"[^>]*(?<!/)>.*?</CUpgrade>',amend,src,flags=re.S)
    if min(count.values())<12:raise ValueError(count)
    return updated

def apply(changes:dict[bytes,bytes],ar)->None:
    def read(key):return (changes.get(key) or ar.read_file(key)).decode('utf8')
    unit,abil,upgrade=map(read,(UNIT,ABIL,UPGRADE))
    for name,fn in [('MayhemCarrier',carrier),('InfectionMimesis',mimesis),('PrimalBroodlord',broodlord)]:
        before=record(unit,name)
        after=fn(before,record(unit,DONORS[name]))
        mounted={x.get('Link') for x in ET.fromstring(after).findall('AbilArray')}
        missing={x.get('AbilCmd').split(',')[0] for x in ET.fromstring(after).iter('LayoutButtons') if x.get('AbilCmd')}-mounted
        if missing:raise ValueError((name,missing))
        unit=once(unit,before,after)
    for name,race in [('EbonyTerror','HybR'),('Phantasm','HybP')]:
        before=record(unit,name)
        unit=once(unit,before,once(before,f'<Race value="{race}"/>','<Race value="ZHyb"/>'))
    # The MAY salvo is private to this hull. Bind it to the actual Research15
    # on the HAC card without changing the ABN or normal Terran weapon.
    old=record(abil,'InfestedRagnarokSalvoMAY','CAbilEffectTarget')
    if unit.count('<AbilArray Link="InfestedRagnarokSalvoMAY"/>')!=1:raise ValueError('Shared MAY salvo')
    abil=once(abil,old,once(old,'Requirements="UseActiveAbilityInfestedRagnarokMissiles"','Requirements="UseActiveAbilityRagnarokMissiles"'))
    catalog=lambda src:{x.get('id'):x for x in ET.fromstring(src)if x.get('id')}
    upgrade=upgrades(upgrade,catalog(unit),catalog(abil))
    ET.fromstring(upgrade)
    changes.update({UNIT:unit.encode('utf8'),ABIL:abil.encode('utf8'),UPGRADE:upgrade.encode('utf8')})
