"""Restore the native trials on their own production and commander cards."""
from copy import deepcopy
import re
import xml.etree.ElementTree as ET

from fleet.cards import DOCKS, append, block, encode, get, gs, once, patch_table, path

# Retain the map's original train indices. The game uses them for duplicate
# picks, refunds, ship locks, commander status, and registration of the hull.
ROUTES = {
    'EP': ('BuildPrototypeBattleShip', 'TrainQuantumGateSec', 14, 'PrototypeBattleship'),
    'HSOA': ('BuildSpearOfAdun', 'TrainQuantumGateProtossKhalai', 7, 'SummonerHSOA'),
    'QN': ('BuildQueen', 'TrainHiveNestZergSwarm', 11, 'QueenArmada'),
}


def layout(dock):
    for key, (face, train, slot, _) in ROUTES.items():
        [(card, btn)] = [(c,b) for c in dock.findall('CardLayouts') for b in c
                         if b.get('Face') == face]
        page = '0016' if dock.get('id') == 'FlagshipDock' else '0015'
        assert card.get('CardId') == ('0007' if key == 'EP' else page)
        assert dock.find(f"AbilArray[@Link='{train}']") is not None
        assert btn.get('Type') == ('AbilCmd' if key == 'QN' else 'Passive')
        btn.set('Type', 'AbilCmd')
        btn.set('AbilCmd', f'{train},Train{slot}')


def requirements(ch, ar):
    rq = get(ch, ar, 'Requirement')
    rn = get(ch, ar, 'RequirementNode')
    nodes, rules = [], []

    def node(kind, name, *links):
        n = ET.Element('CRequirement'+kind, id=name)
        for link in links:
            ET.SubElement(n,'OperandArray',value=link)
        nodes.append(encode(n))
        return name

    def rule(name, show, use):
        n = ET.Element('CRequirement', id=name)
        ET.SubElement(n,'NodeArray',index='Show',Link=show)
        ET.SubElement(n,'NodeArray',index='Use',Link=use)
        rules.append(encode(n))

    def root(name):
        return ET.fromstring(block(rq, 'CRequirement', name)).find('NodeArray').get('Link')

    commander = root('FlagshipBuildLimitCommanderGradeShips')
    free = root('FlagshipBuildLimit')
    # Losing a summoner before deployment must not allow switching ships.
    selected = node('Or','SA3ClaimedHull','SA3HasFlagship','CountUpgradeLOCKFLAGSHIPHSOAQueuedOrBetter')
    rn = patch_table(rn,'CRequirementNot','SA3Unselected',
                     lambda n:n.find('OperandArray').set('value',selected))
    for k in ROUTES:
        own = 'CountUpgradeLOCKFLAGSHIP'+k+'QueuedOrBetter'
        assert f'id="{own}"'.encode() in rn
        # On a new pick, check the vote AND the shared flagship limit. Do not
        # use the sandbox override as evidence that the player owns this ship.
        initial = ['SA3Unselected', free]
        if k != 'EP':
            initial.append(commander)
        first = node('And', 'SA3Pick'+k, *initial)
        old = root('FLAGSHIPLOCK'+('PEP' if k == 'EP' else k))
        again = node('And','SA3Return'+k,own,old,free)
        visible = node('Or','SA3Candidate'+k,'SA3Unselected',own)
        show = node('And','SA3Show'+k,'SA3TrialEnabled',visible)
        can = node('Or','SA3Can'+k,first,again)
        ready = node('And','SA3Ready'+k,'SA3TrialEnabled',can)
        rule('SA3Select'+k,show,ready)
        # After another hull has won the selection lock, show only the
        # original owner's rebuild. Never let a sandbox flag pick a new hull.
        owner = node('And','SA3Own'+k,'SA3TrialEnabled',own)
        rebuild = node('And','SA3Rebuild'+k,owner,again)
        rule('SA3Only'+k,owner,rebuild)
    larva = node('And','SA3LarvaFirst','SA3TrialEnabled',root('FlagshipBuildLimitCommanderGradeShipsLarva'))
    rule('SA3LarvaVote',larva,larva)
    larva_back = node('And','SA3LarvaRebuild','SA3OwnQN',root('FLAGSHIPLOCKQNLarva'))
    rule('SA3LarvaOwner','SA3OwnQN',larva_back)
    ch[path('RequirementNode')] = append(rn,nodes)
    ch[path('Requirement')] = append(rq,rules)


def train_cards(ch, ar):
    buf = get(ch, ar, 'Abil')
    template = ET.fromstring(block(buf,'CAbilTrain','TrainHiveNestZergMoebius'))
    proto = template.find("InfoArray[@index='Train2']")
    for k, (face, ability, number, unit) in ROUTES.items():
        def modify(n):
            it = n.find(f"InfoArray[@index='Train{number}']")
            assert it.find('Unit').get('value') == unit
            assert it.find('Button').get('DefaultButtonFace') == face
            if k == 'EP':
                # Keep the original 50 s and custom life cost; the preview
                # lacked the normal cross-ship cooldown and life display.
                assert it.find("Resource[@index='Custom']").get('value') == '1'
                for i, tag in enumerate(['Display','Charge','Cooldown'], 1):
                    assert it.find(tag) is None
                    it.insert(i, deepcopy(proto.find(tag)))
            it.find('Button').set('Requirements','SA3Select'+k)
        buf = patch_table(buf,'CAbilTrain',ability,modify)
    # The older, unbound versions have no proper cooldown or respawn locks.
    # Make them unavailable even when invoked directly, never duplicate them.
    for ability, number, key in [('TrainHiveNest',20,'QN'),('TrainQuantumGate',16,'HSOA')]:
        def obsolete(n):
            it = n.find(f"InfoArray[@index='Train{number}']")
            assert it.find('Unit').get('value') == ROUTES[key][-1]
            it.find('Button').set('Requirements','COMMINGSOON')
        buf = patch_table(buf,'CAbilTrain',ability,obsolete)
    def larva(n):
        it = n.find("InfoArray[@index='Train20']")
        assert it.find('Unit').get('value')=='QueenArmada'
        it.find('Button').set('Requirements','SA3LarvaVote')
    buf = patch_table(buf,'CAbilTrain','TrainLarva',larva)
    buf = patch_table(buf,'CAbilEffectInstant','BuildQueenCommander',
                      lambda n:n.find('CmdButtonArray').set('Requirements','SA3SelectQN'))
    ch[path('Abil')] = buf


def locks(ch,ar):
    up = get(ch,ar,'Upgrade')
    for k, (_, ability, number, _) in ROUTES.items():
        ref = f'Abil,{ability},InfoArray[Train{number}].Button.Requirements'
        def replace(before,after,count):
            old = f'Reference="{ref}" Value="{before}"'.encode()
            new = f'Reference="{ref}" Value="{after}"'.encode()
            assert up.count(old)==count,(k,before,up.count(old))
            return up.replace(old,new)
        if k=='EP':
            up = replace('FLAGSHIPLOCKPEP','SA3OnlyEP',1)
            up = replace('FlagshipBuildLimit','SA3SelectEP',1)
            # This choice already has its own registration and duplicate
            # handlers, but its old lock omitted the rebuild command.
            def addlock(n):
                ET.SubElement(n,'EffectArray', Operation='Set', Reference=ref,Value='SA3OnlyEP')
            up = patch_table(up,'CUpgrade','LOCKFLAGSHIPEP',addlock)
            def inactive(n):
                ET.SubElement(n,'EffectArray', Operation='Set', Reference=ref,Value='COMMINGSOON')
            up = patch_table(up,'CUpgrade','LOCKINACTIVEPLAYER',inactive)
        else:
            up = replace('FLAGSHIPLOCK'+k,'SA3Only'+k,96)
    old = b'Reference="Abil,TrainLarva,InfoArray[Train20].Button.Requirements" Value="FLAGSHIPLOCKQNLarva"'
    assert up.count(old)==96
    ch[path('Upgrade')] = up.replace(old,old.replace(b'FLAGSHIPLOCKQNLarva',b'SA3LarvaOwner'))


def commander_roll(ch,ar):
    # Each of the two dormant cards was also present in the random pool.
    # Re-roll those slots over the remaining five, so no roll can be empty.
    effect = get(ch,ar,'Effect')
    name = 'RANDOMCOMMANDERSPAWNPersistent'
    normal = ET.fromstring(block(effect,'CEffectCreatePersistent',name))
    reroll = deepcopy(normal)
    reroll.set('id','SA3StandardCommander')
    options = normal.findall('PeriodicEffectArray')
    assert len(options)==7
    def voted(n):
        for idx in (3,4):
            entry = options[idx]
            assert entry.get('value') in ('SpawnPlayerHSOA','SpawnPlayerQN')
            ET.SubElement(n,'EffectArray',Operation='Set',
                          Reference=f'Effect,{name},PeriodicEffectArray[{idx}]',
                          Value=entry.get('value'))
            entry.set('value','SA3StandardCommander')
    ch[path('Upgrade')] = patch_table(get(ch,ar,'Upgrade'),'CUpgrade','SA3TrialAccess',voted)
    for idx in (4,3):
        reroll.remove(reroll.findall('PeriodicEffectArray')[idx])
    effect=once(effect,block(effect,'CEffectCreatePersistent',name),encode(normal))
    ch[path('Effect')]=append(effect,[encode(reroll)])


def outfit(ch, ar):
    def update_ship(u):
        cards={c.get('CardId','0001'):c for c in u.findall('CardLayouts')}
        ship=u.get('id')
        menu=cards['0002']
        back,duplicate=menu.findall("*[@Type='CancelSubmenu']")
        assert back.attrib==duplicate.attrib
        menu.remove(duplicate)
        if ship in ('QueenArmada','SpearOfAdun'):
            assert not cards['0008'].findall("*[@Type='CancelSubmenu']")
            cards['0008'].append(duplicate)
        else:
            menu.find("*[@Face='NeutralSubMenuResourceManagement']").set('SubmenuCardId','0008')
            cards['0001'].find("*[@AbilCmd='CallinSpearofAdun,Execute']").set('Face','SA3DeployAdun')
        decal=cards['0005'].find("*[@Face='Decal12']")
        assert decal.get('AbilCmd')=='DecalUpgrades,Research11'
        decal.set('AbilCmd','DecalUpgrades,Research12')
        if ship=='SpearOfAdun':
            menu.find("*[@Face='BuildPsiBoltDroneAbility']").set('Face','SA3AdunDrone')
        for c in cards.values():
            for b in c.findall("*[@Type='Submenu']"):
                assert b.get('SubmenuCardId') in cards

    units=ch[path('Unit')]
    for ship in ['SummonerHSOA','SpearOfAdun','QueenArmada']:
        units=patch_table(units,'CUnit',ship,update_ship)
    ch[path('Unit')]=units
    buttons=get(ch,ar,'Button')
    for face,key in [('BuildNullSpaceBeamPlatformAbility','J'),('ProtossNullSpaceBeamPlatform','Y')]:
        buttons=patch_table(buttons,'CButton',face,lambda n:n.find('Hotkey').set('value',key))
    for original,name,key in [('BuildSpearOfAdun','SA3DeployAdun','H'),
                              ('BuildPsiBoltDroneAbility','SA3AdunDrone','J')]:
        b=ET.fromstring(block(buttons,'CButton',original))
        b.set('id',name)
        b.find('Hotkey').set('value',key)
        if original=='BuildPsiBoltDroneAbility':
            for tag in ['Name','Tooltip']:
                if b.find(tag) is None:
                    ET.SubElement(b,tag,value='Button/'+tag+'/'+original)
        buttons=append(buttons,[encode(b)])
    ch[path('Button')]=buttons
    def deployment(n):
        n.find('ProducedUnitArray').set('value','SpearOfAdun')
        n.find('CmdButtonArray').set('DefaultButtonFace','SA3DeployAdun')
    ch[path('Abil')]=patch_table(ch[path('Abil')],'CAbilEffectInstant','CallinSpearofAdun',deployment)


def team_events(sc):
    # The two dispatchers already handle EP (slot 13), but their
    # subscriptions only listened for a different ship (slot 6).
    for trigger in [b'lI1IllII',b'l1I1l1Il1']:
        start=b'l1ll11lll('+trigger+b',null,lIlIlIIl("TrainQuantumGateSec",'
        [line]=re.findall(re.escape(start)+br'[^;]+;',sc)
        phase=line.index(b',Il11I1ll[')
        sc=once(sc,line,line+start+b'13)'+line[phase:])
    return sc


def apply(ch,ar):
    requirements(ch,ar)
    train_cards(ch,ar)
    locks(ch,ar)
    commander_roll(ch,ar)
    units=get(ch,ar,'Unit')
    for dock in DOCKS:
        units=patch_table(units,'CUnit',dock,layout)
    ch[path('Unit')]=units
    outfit(ch,ar)
    code=b'SA3Pure.galaxy'
    ch[code]=team_events(ch.get(code,ar.read_file(code)))
    text = ch.get(gs.encode(), ar.read_file(gs))
    for face,_,_,_ in ROUTES.values():
        key = f'Button/Name/{face}='
        text=once(text,(key+'建造').encode(),(key+'测试舰 · ').encode())
    for face,extra in [
        ('BuildSpearOfAdun','指挥官专用。训练召唤者后，驶出基地和指挥模块范围，待冷却结束按 H 部署。部署消耗 1 点命数。'),
        ('QN','指挥官专用。需建造指挥模块。'),
    ]:
        prefix=f'Button/Tooltip/{face}='
        text=once(text,prefix.encode(),(prefix+extra+'<n/><n/>').encode())
    text=text.rstrip(b'\r\n')+('\r\nButton/Name/SA3DeployAdun=部署亚顿之矛\r\n'
        'Button/Tooltip/SA3DeployAdun=离开基地和指挥模块的作用范围，待冷却结束后在当前位置部署亚顿之矛。部署会消耗召唤者和 1 点命数。\r\n').encode()
    ch[gs.encode()]=text
    for key,data in ch.items():
        if key.endswith(b'Data.xml'):
            ET.fromstring(data)
