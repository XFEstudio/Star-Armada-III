"""Offline only. Exercise each accessible stock refill with one missing batch."""
from xml.etree import ElementTree as ET
from fleet import hulls
from fleet.commons import _field

def probe(ch):
    def data(k):return {n.get('id'):n for n in ET.fromstring(ch[hulls.path(k)])}
    u,a,r,n=map(data,('Unit','Abil','Requirement','RequirementNode'))
    def gates(key):
        found=set()
        todo=[b.get("Link") for b in r[key].findall('NodeArray')]
        while todo:
            ref=todo.pop()
            if ref.isdigit():continue
            item=n[ref]
            if item.tag=='CRequirementCountUpgrade':
                found.add(item.find("Count").get('Link'))
            todo.extend(x.get("value") for x in item.findall("OperandArray"))
        return sorted(found)
    calls=[]
    report={}
    for i,kind in enumerate(hulls.keys,1):
        rows=[]
        for b in u[kind].iter('LayoutButtons'):
            cmd=_field(b,'AbilCmd')
            if not cmd.startswith(('TrainAmmoReload','SA3Ammo')):continue
            link,index=cmd.split(',')
            info=a[link].find(f'InfoArray[@index="{index}"]')
            def cost(name):
                v=info.find(f'Resource[@index="{name}"]')
                return 0 if v is None else int(v.get('value'))
            charge=info.find('Charge/Link').get('value')
            batch=-int(info.find('Charge/CountUse').get('value'))
            reqs=gates(info.find('Button').get('Requirements'))
            rows.append(dict(id=cmd,charge=charge,amount=batch,ore=cost('Minerals'),gas=cost('Vespene'),reqs=reqs))
            if len(rows)==1:calls.append(f'if(i=={i})'+'{')
            for upgrade in reqs:
                calls.append(f'SA3_TrialGrant(1,"{upgrade}");')
            calls.append(f'SA3_RefillTest(ship,"a{len(rows)}","{link}",{int(index[5:])-1},"{charge}",{batch});')
        if rows:calls.append('}')
        report[i]=rows
    return report,br'''
void SA3_RefillTest(unit ship,string key,string link,int slot,string stock,int batch){
    int ore;
    int gas;
    int used;
    abilcmd c=AbilityCommand(link,slot);
    Wait(5.5,c_timeGame);
    if(UnitCheckAbilCmdState(ship,c,c_cmdStateIsAutoCast)){
        UnitIssueOrder(ship,OrderSetAutoCast(c,false),c_orderQueueReplace);
        Wait(0.375,c_timeGame);
    }
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,80000);
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,80000);
    UnitSetPropertyFixed(ship,c_unitPropEnergyMax,9000.0);
    UnitSetPropertyFixed(ship,c_unitPropEnergy,9000.0);
    Wait(0.125,c_timeGame);
    UnitAddChargeUsed(ship,stock,IntToFixed(batch)-UnitGetChargeUsed(ship,stock));
    Wait(0.125,c_timeGame);
    used=FixedToInt(UnitGetChargeUsed(ship,stock));
    SA3_MatrixInt(key+"used",used);
    SA3_MatrixFlag(key+"visible",!UnitCheckAbilCmdState(ship,c,c_cmdStateHidden));
    SA3_MatrixFlag(key+"ready",UnitOrderIsValid(ship,Order(c)));
    ore=PlayerGetPropertyInt(1,c_playerPropMinerals);
    gas=PlayerGetPropertyInt(1,c_playerPropVespene);
    UnitIssueOrder(ship,Order(c),c_orderQueueAddToEnd);
    Wait(0.375,c_timeGame);
    SA3_MatrixInt(key+"ore",ore-PlayerGetPropertyInt(1,c_playerPropMinerals));
    SA3_MatrixInt(key+"gas",gas-PlayerGetPropertyInt(1,c_playerPropVespene));
    SA3_MatrixInt(key+"got",used-FixedToInt(UnitGetChargeUsed(ship,stock)));
}
void SA3_CheckStores(unit ship,int i){
    if(GameIsOnline() || !sa3SoloStart){return;}
    @CALLS@
}
'''.replace(b'@CALLS@','\n'.join(calls).encode())

def errors(rows,proof):
    for i,row in enumerate(rows,1):
        for field,target in [('ready',1),('visible',1),('got',row['amount']),('ore',row['ore']),('gas',row['gas'])]:
            actual=proof.get(f'a{i}'+field)
            # Income continues while the test ship is in the base area.
            if actual!=target and not (field in ('ore','gas') and actual is not None and 0<=target-actual<=(5 if field=='ore' else 2)):
                yield f"{row['id']} {field}={actual}, expected {target}"
