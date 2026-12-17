"""Read-only comparison of an XML data patch and the SC2 API diagnostic saves."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import mpyq
from s2clientprotocol import sc2api_pb2 as sc

import datafix

BASE = Path("文字与战绩修复版/星系舰队III纯净版.SC2Map")


def static(ar):
    initial = ar.read_file(datafix.PATH)
    patch = datafix.apply(ar)
    assert list(patch) == [datafix.PATH]
    updated = patch[datafix.PATH]
    catalog = lambda b: {e.get("id"): e for e in ET.fromstring(b)}
    base = catalog(initial)
    after = catalog(updated)
    assert set(base)==set(after)
    get = lambda name:catalog(ar.read_file('Base.SC2Data\\GameData\\'+name+'Data.xml'))
    unit, weapon, ability = (get(n) for n in ['Unit','Weapon','Abil'])
    changes=[]
    for name in base:
        a,b = base[name],after[name]
        if name=='TerranBOPAbilityCloakSystemOptimisation':
            effects=[e for e in a if e.get("Reference","").startswith("Unit,BlackOpsRaven,")]
            assert len(effects)==6 and [x.attrib for x in effects[:3]]==[x.attrib for x in effects[3:]]
            for e in effects[3:]:
                changes.append(dict(id='D05', upgrade=name, removed=e.attrib))
                a.remove(e)
        assert a.attrib==b.attrib and len(a)==len(b)
        for old,new in zip(a,b):
            if old.attrib==new.attrib:continue
            assert old.tag==new.tag=='EffectArray'
            assert old.get('Value')==new.get('Value') and old.get('Operation')==new.get('Operation')==None
            kind,key,prop = new.get('Reference').split(',')
            issue = {'InfestedMobileShipyard':'B01','ServitorSpawn':'B02','PurifierSupportDrone':'B03',
                     'LaunchPriateWraithHC1A':'B04','DummCollapseTYP':'B07','AntiMaterMissilesReaper':'B08'}[key]
            nodes = {'Unit':unit,'Weapon':weapon}[kind]
            assert old.get('Reference').split(',')[1] not in nodes
            assert key in nodes and (nodes[key].find(prop) is not None or prop=='LifeArmorLevel')
            assert sum(x.get('Reference')==new.get("Reference") for x in b)==1
            changes.append(dict(id=issue, upgrade=name, original=old.attrib, updated=new.attrib))
            old.set('Reference',new.get('Reference'))
        assert ET.tostring(a)==ET.tostring(b)
    assert Counter(x["id"] for x in changes)==dict(B01=1,B02=1,B03=6,B04=2,B07=2,B08=2,D05=3)
    assert weapon['DummCollapseTYP'].find('Range').get('value')==ability['CollapseTYP'].find('Range').get('value')=='45'
    for k in ('ProtossTERangeUpgrade','ProtossALLExponetionalUpgrade3'):
        eff={e.get('Reference'):e.get('Value') for e in after[k]}
        assert eff['Abil,CollapseTYP,Range[0]']==eff['Weapon,DummCollapseTYP,Range']=='5'
    assert all(any(x.get("Link")==key for x in unit[name].findall('WeaponArray'))
               for name,key in [('Confederacy1','LaunchPriateWraithHC1A'),('Typoon','DummCollapseTYP'),('OmenFighter','AntiMaterMissilesReaper')])
    return dict(xml_sha256=hashlib.sha256(updated).hexdigest(), changes=changes)


def observed(label):
    folder=Path('work/api')/('ballot-'+label)
    data=sc.ResponseData.FromString((folder/'data.pb').read_bytes())
    types={x.unit_id:x.name for x in data.units}
    up={x.upgrade_id:x.name for x in data.upgrades}
    result={}
    for f in sorted(folder.glob('loop*.pb')):
        msg=sc.Response.FromString(f.read_bytes())
        assert not msg.error and not msg.observation.action_errors and msg.status==sc.in_game
        o=msg.observation.observation
        if o.game_loop<560: continue
        player=o.player_common
        slots={}
        for u in o.raw_data.units:
            name=types[u.unit_type]
            if u.owner==1 and name in ['BlackOpsRaven','ServitorSpawn','InfestedMobileShipyard','InfestedLiberator']:
                slots.setdefault(name,[]).append([u.shield_max,[(order.ability_id,round(order.progress,3)) for order in u.orders]])
            if not label.startswith('DTrial') and u.owner==1 and name in [
                    'Servitor','LhassirForgeCannonPlatform','CorruptorMecha','BroodlordMech',
                    'MechBroodling','ResourceContainerProtoss']:
                slots.setdefault(name,[]).append(dict(x=round(u.pos.x,1),y=round(u.pos.y,1),
                    energy=round(u.energy,1), maximum=u.energy_max))
        result[o.game_loop]=dict(values=[player.minerals,player.vespene,player.food_cap],
            slots=slots,upgrades=[up[idx] for idx in o.raw_data.player.upgrade_ids if up[idx] in
                ['ZergALLLinearUpgrade9','ProtossALLLinearUpgrade8','ProtossALLLinearUpgrade6','TerranALLExponentialUpgrade3',
                 'ProtossALLExponetionalUpgrade3','TerranBOPAbilityCloakSystemOptimisation','LOCKFLAGSHIPBOB','ANTICHEESEBASE','FlagshipSelected',
                 'AbilityBuyBroodlings','AbilityBuyMakeMechScrap','ZergALLExponetionalUpgrade2','ProtossALLLinearUpgrade10']])
    if label=='DropA':
        for frame,number in [(2176,0),(2208,1),(2304,2),(2400,6),(2496,10),(2592,10)]:
            assert len(result[frame]['slots'].get('ResourceContainerProtoss',[]))==number
            assert result[frame]['values'][1]//1000==100+number
    if label=='MechA':
        for frame,a,b,stock in [(624,0,0,10),(672,10,10,10),(736,8,10,15),(816,8,8,16),(928,8,8,16)]:
            mineral,gas,cap=result[frame]['values']
            assert (mineral//1000-100,gas//1000-100,cap)==(a,b,stock)
        assert result[736]['slots']['CorruptorMecha'][0]['energy']<result[672]['slots']['CorruptorMecha'][0]['energy']
        assert result[816]['slots']['BroodlordMech'][0]['energy']<result[736]['slots']['BroodlordMech'][0]['energy']
    return result


if __name__=='__main__':
    ar=mpyq.MPQArchive(str(BASE))
    result=static(ar)
    ar.file.close()
    result['runs']={label:observed(label) for label in sys.argv[1:]}
    print(json.dumps(result,ensure_ascii=False,indent=2))
