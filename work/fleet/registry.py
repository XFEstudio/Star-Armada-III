"""Add the voted training ability to the existing flagship creation handler.

apply() is a pure bytes transformation.  It never opens or repacks a map.
The caller defines SA3_TestFleetOn, SA3_TrialBase and SA3_TrialIcon earlier
in the script.  A caller using the selector earlier also supplies its prototype.
"""

from __future__ import annotations


# (unit ID, actual player race, public faction icon during the initial reveal delay)
# Presets with existing creation branches keep the race used by the branch.
# Some work-in-progress unit Race values do not exist in the map's RaceData.
FLEET = (
    ("SA3ReplicatorOverlord", "Zerg", "Zerg"),
    ("BlackOpSMinotaurBattlecruiser", "Bop", "Terran"),
    ("AdvancedScienceVessel", "Terr", "Terran"),
    ("AdvProspectorVessel", "Terr", "Terran"),
    ("ShadowMotherShips", "DPrt", "Protoss"),
    ("MayhemCarrier", "Zerg", "Zerg"),
    ("InfectionMimesis", "Zerg", "Zerg"),
    ("PrimalBroodlord", "PZrg", "Zerg"),
    ("EbonyTerror", "ZHyb", "Zerg"),
    ("Malignancy", "Terr", "Terran"),
    ("Phantasm", "ZHyb", "Protoss"),
    ("Battleship", "Terr", "Terran"),
    ("SPCHeavyBattlecruiser", "Terr", "Terran"),
    ("InfestedMobileShipyard", "Zerg", "Zerg"),
    ("CommandCarrier", "Puri", "Protoss"),
)

# All original CAbilTrain entries that can produce one of the 15 hulls.
# A trial pick never changes the original, non-trial players' tech tree.
LEGACY = (
    ("TrainQuantumGateSec", 3), ("TrainQuantumGateSec", 7),
    ("TrainQuantumGateSec", 11), ("TrainQuantumGateSec", 12),
    ("TrainQuantumGateProtossPurifier", 8),
    ("TrainFlagshipDockTerranBlackOps", 9), ("TrainHiveNestZergInfested", 3),
    ("TrainQuantumGate", 29), ("TrainHiveNest", 16), ("TrainHiveNest", 23),
    ("TrainFlagshipDock", 9), ("TrainFlagshipDock", 24),
)


def _functions() -> bytes:
    """Generate bounded lookups without another map-init trigger."""
    unit_ids = []
    by_name = []
    races = []
    icons = []
    for n, (kind, race, icon) in enumerate(FLEET, 1):
        unit_ids.append(f'if(index=={n}){{return "{kind}";}}')
        by_name.append(f'if(kind=="{kind}"){{return {n};}}')
        races.append(f'if(index=={n}){{return "{race}";}}')
        icons.append(f'if(index=={n}){{return "Assets/Textures/btn-{icon}-Faction.dds";}}')
    block_slots = [
        f'TechTreeAbilityAllow(p,AbilityCommand("{name}",{slot - 1}),false);'
        for name, slot in LEGACY
    ]

    # Only a successfully completed ship claims a permanent choice. During
    # training the engine's actual queues enforce the reservation. Cancelled
    # or failed orders therefore never need to roll back a synthetic lock.
    body = r'''
int[16] SA3_TrialChoice;
unit[16] SA3_TrialHull;
string SA3_TrialType(int index){
    @TYPE@
    return "";
}
int SA3_TrialIndex(string kind){
    @INDEX@
    return 0;
}
string SA3_TrialRace(int index){
    @RACE@
    return "";
}
string SA3_TrialFaction(int index){
    @ICON@
    return "";
}
bool SA3_TrialAllowed(int p){
    if(!SA3_TestFleetOn || p<1 || p>12){return false;}
    return TechTreeUpgradeCount(p,"SA3TrialAccess",c_techCountCompleteOnly)>0;
}
bool SA3_TrialTaken(int p,int index){
    int team;
    int i;
    int other;
    string kind;
    if(!GameEventList){return false;}
    if(PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.I11111ll[1],p)){team=1;}
    else if(PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.I11111ll[2],p)){team=2;}
    else{return false;}
    kind=SA3_TrialType(index);
    for(i=1;i<=6;i+=1){
        other=AsymmetricKeyAlgorithm.Il1l111I[team][i];
        if(other<1 || other>12 || other==p){continue;}
        if(SA3_TrialChoice[other]==index){return true;}
        if(TechTreeUnitCount(other,kind,c_techCountQueuedOrBetter)>0){return true;}
    }
    return false;
}
bool SA3_TrialCanSelect(int p,int index){
    unit dock;
    if(!SA3_TrialAllowed(p) || index<1 || index>15){return false;}
    if(SA3_TrialChoice[p]!=0){
        if(SA3_TrialChoice[p]!=index){return false;}
        if(SA3_TrialHull[p]!=null && UnitIsAlive(SA3_TrialHull[p])){return false;}
        if(index==9 && TechTreeUnitCount(p,"VoidRiftTransitHWRH",c_techCountQueuedOrBetter)>0){return false;}
    }
    else{
        if(HashIterationCount[p]!="" || TechTreeUpgradeCount(p,"FlagshipSelected",c_techCountQueuedOrBetter)>0){return false;}
        if(SA3_TrialTaken(p,index)){return false;}
    }
    dock=SA3_TrialBase(p);
    if(dock==null || !UnitIsAlive(dock) || UnitGetOwner(dock)!=p){return false;}
    if(UnitQueueItemGet(dock,1,1)!=""){return false;}
    if(TechTreeUnitCount(p,SA3_TrialType(index),c_techCountQueuedOrBetter)>0){return false;}
    return TechTreeAbilityIsAllowed(p,AbilityCommand("SA3TestYard",index-1));
}
void SA3_TrialGrant(int p,string upgradeId){
    if(TechTreeUpgradeCount(p,upgradeId,c_techCountCompleteOnly)==0){
        l111llIll(p,upgradeId,1);
    }
}
void SA3_TrialCommit(int p,int index){
    int n;
    SA3_TrialChoice[p]=index;
    SA3_TrialGrant(p,"PLAYERAFK180SPAWNERSpecial");
    PlayerSetRace(p,SA3_TrialRace(index));
    SA3_TrialGrant(p,"LOCKFLAGSHIPSA3Trial");
    SA3_TrialGrant(p,"ANTICHEESEBASE");
    if(index==2){
        SA3_TrialGrant(p,"TerranALLAbilityBioSteel");
        SA3_TrialGrant(p,"TerranALLAbilityShieldGenerator");
    }
    if(index==5){SA3_TrialGrant(p,"ProtossSTHCAbilityCloakModule");}
    if(index==9){SA3_TrialGrant(p,"SA3EbonyRift");}
    SA3_TrialGrant(p,"FlagshipSelected");
    for(n=1;n<=15;n+=1){
        if(n!=index){TechTreeAbilityAllow(p,AbilityCommand("SA3TestYard",n-1),false);}
    }
    @LEGACY@
}
bool SA3_RegisterTrial(unit ship,int team,int slot){
    int p;
    int index;
    int n;
    p=UnitGetOwner(ship);
    if(EventUnitCreatedAbil()!="SA3TestYard"){
        if(p<1 || p>12 || SA3_TrialChoice[p]!=9 || UnitGetType(ship)!="EbonyTerror"){return false;}
    }
    index=SA3_TrialIndex(UnitGetType(ship));
    if(!SA3_TrialAllowed(p) || index==0){UnitRemove(ship);return true;}
    if(SA3_TrialChoice[p]==0){
        if(HashIterationCount[p]!="" || TechTreeUpgradeCount(p,"FlagshipSelected",c_techCountQueuedOrBetter)>0){
            UnitRemove(ship);return true;
        }
        SA3_TrialCommit(p,index);
    }
    else if(SA3_TrialChoice[p]!=index || (SA3_TrialHull[p]!=null && UnitIsAlive(SA3_TrialHull[p]))){
        UnitRemove(ship);return true;
    }
    SA3_TrialHull[p]=ship;
    DefaultResourceRegeneration.lII1l1lI[team][slot]=ship;
    Wait(0.1,c_timeGame);
    if(DefaultResourceRegeneration.lII1l1lI[team][slot]!=ship || !UnitIsAlive(ship)){return true;}
    for(n=1;n<=3;n+=1){
        libNtve_gf_SetDialogItemImage(DefaultResourceRegeneration.l1I1l1l1l[team][slot][n],"TransperentImage.dds",PlayerGroupAll());
    }
    libNtve_gf_SetDialogItemImage(DefaultResourceRegeneration.resourceRate[team][slot],SA3_TrialFaction(index),PlayerGroupAll());
    Wait(150.0,c_timeGame);
    if(DefaultResourceRegeneration.lII1l1lI[team][slot]!=ship || !UnitIsAlive(ship)){return true;}
    libNtve_gf_SetDialogItemImage(DefaultResourceRegeneration.resourceRate[team][slot],SA3_TrialIcon(index),PlayerGroupAll());
    return true;
}
'''
    for tag, content in (("TYPE", unit_ids), ("INDEX", by_name), ("RACE", races),
                         ("ICON", icons), ("LEGACY", block_slots)):
        body = body.replace('@' + tag + '@', ''.join(content))
    if '@' in body:
        raise ValueError("Unexpanded registration template")
    # Keep all existing source line numbers, including combat and score logic.
    return ' '.join(s.strip() for s in body.splitlines() if s.strip()).encode('ascii')


def apply(raw: bytes) -> bytes:
    """Patch only the verified creation branch in the voting-fixes baseline."""
    lines = raw.split(b'\n')
    if len(lines) < 19834 or b'SA3_RegisterTrial(' in raw:
        raise ValueError("Unexpected input or duplicate trial registration")
    if not (lines[19652-1].endswith(b'}bool') and lines[19653-1]==b'l1I1IIlll(bool'
            and b'"l1I1IIlll"' in lines[19834-1]):
        raise ValueError("Original flagship handler boundary not found")
    # The control group, selection, flash and camera commands must still run.
    # Hook inside the original player/slot match just before its first type case.
    hook = b'if((IlI1IlII(l11l1I1())=="AsteroidSmallType1")){'
    line = lines[19746-1]
    if (line.count(hook)!=1 or b'AsymmetricKeyAlgorithm.Il1l111I[lI1II11l][IlI11ll1]' not in line
            or b'Illl11Il(' not in line.split(hook)[0]):
        raise ValueError("Player/slot match or camera anchor changed")
    definitions = _functions()
    dispatch = b'if(SA3_RegisterTrial(EventUnitCreatedUnit(),lI1II11l,IlI11ll1)){return true;}'
    lines[19652-1] = lines[19652-1][:-4] + definitions + b'bool'
    lines[19746-1] = line.replace(hook,dispatch+hook,1)
    return b'\n'.join(lines)
