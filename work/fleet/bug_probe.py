"""Isolated B06 / D09 test. Never ship either inject() or fixture().

Collect loops 560,640,720,800,864,960,1120,1584,1664 (optionally 2112).
Trial A uses inject alone. Trial B ALSO includes fixture(ar) for the test
copy only. It exposes page 0002 directly and simulates one lost fighter per
magazine with manual rebuild enabled in place of the default auto-rebuild.
"""
import re
from xml.etree import ElementTree as ET

_BODY=br'''
unit SA3_BugSpawn(string key,fixed x,fixed y){
    return UnitGroupUnit(UnitCreate(1,key,c_unitCreateIgnorePlacement | c_unitCreateIgnoreBirth,1,Point(x,y),0.0),1);
}
void SA3_BugShow(unit who,int x,int y,int statMarker){
    UnitClearSelection(1);
    UnitSelect(who,1,true);
    PlayerModifyPropertyInt(1,c_playerPropMinerals,c_playerPropOperSetTo,1000*(100+x));
    PlayerModifyPropertyInt(1,c_playerPropVespene,c_playerPropOperSetTo,1000*(100+y));
    PlayerModifyPropertyInt(1,c_playerPropSuppliesMade,c_playerPropOperSetTo,statMarker);
}
int SA3_BugCatalog(string field){
    return FixedToInt(StringToFixed(CatalogFieldValueGet(c_gameCatalogUnit,"NemesisPhantom",field,1)));
}
int SA3_BugCount(string key){
    return UnitCount(key,1,RegionEntireMap(),UnitFilter(0,0,0,0),0);
}
bool SA3_BugProbe(bool tc,bool ra){
    string hangarA="ForgeCannonPlatformHangarA";
    string hangarB="ForgeCannonPlatformHangarB";
    string carrier="EclipseCarrierHangarA";
    string drone="WarpnetworkplatfformHangar";
    unit sm;
    unit sw;
    unit sf;
    unit wp;
    unit fp;
    unit ec;
    int base;
    int level;
    int stale=0;
    int active=0;
    int orders=0;
    if(!ra){return true;}
    if(GameIsOnline() || !sa3SoloStart){return false;}
    base=SA3_BugCatalog("LifeArmor");
    level=SA3_BugCatalog("LifeArmorLevel");
    TechTreeUpgradeAddLevel(1,"HybridALLLinearUpgrade6",1);
    sm=SA3_BugSpawn("ShadowMirage",48.0,212.0);
    sw=SA3_BugSpawn("SummonerWNP",78.0,178.0);
    sf=SA3_BugSpawn("SummonerLFCP",90.0,190.0);
    wp=SA3_BugSpawn("WarpNetworkPlatform",60.0,210.0);
    fp=SA3_BugSpawn("LhassirForgeCannonPlatform",76.0,212.0);
    ec=SA3_BugSpawn("SlaynsExecutor",44.0,198.0);
    Wait(1.0,c_timeGame);
    SA3_BugShow(sm,SA3_BugCatalog("LifeArmor")-base,SA3_BugCatalog("LifeArmorLevel")-level,11);
    Wait(5.0,c_timeGame);
    if(UnitAbilityExists(sm,carrier)){stale+=1;}
    if(UnitAbilityExists(sw,carrier)){stale+=2;}
    if(UnitAbilityExists(sf,hangarA)){stale+=4;}
    if(UnitAbilityExists(sf,hangarB)){stale+=8;}
    if(UnitAbilityExists(wp,carrier)){stale+=16;}
    if(UnitAbilityExists(wp,drone)){active+=1;}
    if(UnitAbilityExists(fp,hangarA)){active+=2;}
    if(UnitAbilityExists(fp,hangarB)){active+=4;}
    if(UnitAbilityExists(ec,carrier)){active+=8;}
    if(UnitIsAlive(sm)&&UnitIsAlive(sw)&&UnitIsAlive(sf)&&UnitIsAlive(wp)&&UnitIsAlive(fp)&&UnitIsAlive(ec)){active+=16;}
    SA3_BugShow(sw,stale,active,12);
    Wait(5.0,c_timeGame);
    SA3_BugShow(sf,UnitMagazineCount(fp,hangarA),UnitMagazineCount(fp,hangarB),13);
    Wait(5.0,c_timeGame);
    SA3_BugShow(wp,UnitMagazineCount(ec,carrier),UnitMagazineCount(wp,drone),14);
    Wait(5.0,c_timeGame);
    if(UnitIssueOrder(fp,Order(AbilityCommand(hangarA,0)),c_orderQueueReplace)){orders+=1;}
    if(UnitIssueOrder(ec,Order(AbilityCommand(carrier,0)),c_orderQueueReplace)){orders+=2;}
    SA3_BugShow(fp,UnitMagazineCount(fp,hangarA),orders,15);
    Wait(5.0,c_timeGame);
    if(UnitIssueOrder(fp,Order(AbilityCommand(hangarB,0)),c_orderQueueReplace)){orders+=4;}
    SA3_BugShow(ec,UnitMagazineCount(fp,hangarA),UnitMagazineCount(ec,carrier),16);
    Wait(10.0,c_timeGame);
    SA3_BugShow(fp,UnitMagazineCount(fp,hangarA),UnitMagazineCount(fp,hangarB),17);
    Wait(30.0,c_timeGame);
    PlayerModifyPropertyInt(1,c_playerPropCustom,c_playerPropOperSetTo,10);
    if(UnitIssueOrder(sw,Order(AbilityCommand("CallinWarpNetworkPlatform",0)),c_orderQueueReplace)){orders+=8;}
    if(UnitIssueOrder(sf,Order(AbilityCommand("BuildLhassirForgeCannonPlatformCommander",0)),c_orderQueueReplace)){orders+=16;}
    SA3_BugShow(wp,UnitMagazineCount(wp,drone),orders,18);
    Wait(4.0,c_timeGame);
    SA3_BugShow(fp,SA3_BugCount("WarpNetworkPlatform"),SA3_BugCount("LhassirForgeCannonPlatform"),19);
    return true;
}
'''

def inject(sc:bytes)->bytes:
    hook=b'void SA3_Initialize(){'
    start=b'IllIlll1();'
    if sc.count(hook)!=1 or sc.count(start)!=1 or b'SA3_BugProbe' in sc:
        raise ValueError('Unexpected test hook')
    i=sc.index(hook)
    return sc[:i]+_BODY+sc[i:].replace(start,start+b' TriggerAddEventTimeElapsed(TriggerCreate("SA3_BugProbe"),32.0,c_timeGame);',1)

def fixture(ar):
    data=br'Base.SC2Data\GameData'
    unit=data+br'\UnitData.xml'
    abil=data+br'\AbilData.xml'
    u=ar.read_file(unit)
    a=ar.read_file(abil)
    for key in (b'ShadowMirage',b'SummonerWNP',b'SummonerLFCP',b'WarpNetworkPlatform',b'LhassirForgeCannonPlatform',b'SlaynsExecutor'):
        before=re.search(b'<CUnit id="'+key+b'"[^>]*>.*?</CUnit>',u,re.S)[0]
        page=re.search(br'<CardLayouts CardId="0002">(.*?)</CardLayouts>',before,re.S)[1]
        after=re.sub(br'<CardLayouts>.*?</CardLayouts>',lambda _: b'<CardLayouts>'+page+b'</CardLayouts>',before,count=1,flags=re.S)
        assert before!=after and u.count(before)==1
        u=u.replace(before,after,1)
    for key,n in [(b'ForgeCannonPlatformHangarA',12),(b'ForgeCannonPlatformHangarB',8),(b'EclipseCarrierHangarA',8)]:
        before=re.search(b'<CAbilArmMagazine id="'+key+b'"[^>]*>.*?</CAbilArmMagazine>',a,re.S)[0]
        after=before.replace(b'CountStart="%d"'%n,b'CountStart="%d"'%(n-1),1)
        assert before!=after and after.count(b'index="AutoBuildOn" value="1"')==1
        after=after.replace(b'index="AutoBuildOn" value="1"',b'index="AutoBuildOn" value="0"')
        a=a.replace(before,after,1)
    ET.fromstring(u)
    ET.fromstring(a)
    return {unit:u,abil:a}
