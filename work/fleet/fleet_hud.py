"""Keep the original scoreboard tick, dropping only redundant control writes.

For the 1.2 script the two bars and the visibility bits have a single writer.
Their last *requested* values are safe to compare in simulation. No local UI
state, frame timing or viewer-specific values feed back into Galaxy. Images,
player status, text and the bounty accounting fields are refreshed every tick.
"""
from hashlib import sha256


_BEGIN = b'void\nlII11I1I(){'
_END = b'void\nl1I1l11Il(){'
_EXPECTED = '0ab6db1da9eba5b4ffd9a19d78f29dea7abd0902f5f620299fc3da32824f5cd5'

_HUD = br'''
struct SA3_HudSlot {
    int[2] bar;
    bool[2] ready;
    fixed[2] maximum;
    fixed[2] value;
    bool layersReady;
    int tag;
    int[4] image;
    bool[4] shown;
};
SA3_HudSlot[3][7] sa3Hud;

void SA3_HudBar(int t,int s,int k,int control,fixed cap,fixed val,playergroup viewers){
    bool replaced=!sa3Hud[t][s].ready[k] || sa3Hud[t][s].bar[k]!=control;
    bool resized=replaced || sa3Hud[t][s].maximum[k]!=cap;
    if(resized){
        libNtve_gf_SetDialogItemMaximumValue(control,cap,viewers);
        sa3Hud[t][s].bar[k]=control;
        sa3Hud[t][s].maximum[k]=cap;
        sa3Hud[t][s].ready[k]=true;
    }
    // A new maximum may clamp/reset the previous fill.
    if(resized || sa3Hud[t][s].value[k]!=val){
        libNtve_gf_SetDialogItemCurrentValue(control,val,viewers);
        sa3Hud[t][s].value[k]=val;
    }
}

void lII11I1I(){
    int t;
    int s;
    int p;
    unit ship;
    playergroup viewers=PlayerGroupAll();
    for(t=1;t<=2;t+=1){
        for(s=1;s<=6;s+=1){
            ship=DefaultResourceRegeneration.lII1l1lI[t][s];
            if(ship!=null && UnitIsAlive(ship)){
                p=UnitGetOwner(ship);
                DefaultParticleGravity[p].keyHandle=UnitGetPropertyFixed(ship,c_unitPropBountyMinerals,c_unitPropCurrent);
                DefaultParticleGravity[p].ll1I111=UnitGetPropertyFixed(ship,c_unitPropBountyVespene,c_unitPropCurrent);
                SA3_HudBar(t,s,0,DefaultResourceRegeneration.llIllI[t][s],
                    UnitGetPropertyFixed(ship,c_unitPropShieldsMax,c_unitPropCurrent),
                    UnitGetPropertyFixed(ship,c_unitPropShields,c_unitPropCurrent),viewers);
                SA3_HudBar(t,s,1,DefaultResourceRegeneration.frameRate[t][s],
                    UnitGetPropertyFixed(ship,c_unitPropLifeMax,c_unitPropCurrent),
                    UnitGetPropertyFixed(ship,c_unitPropLife,c_unitPropCurrent),viewers);
            }else{
                SA3_HudBar(t,s,0,DefaultResourceRegeneration.llIllI[t][s],1.0,0.0,viewers);
                SA3_HudBar(t,s,1,DefaultResourceRegeneration.frameRate[t][s],1.0,0.0,viewers);
            }
        }
    }
}

void I11ll11l(){
    int t;
    int s;
    int k;
    int tag;
    int image;
    unit ship;
    fixed percent;
    bool shown;
    bool refresh;
    playergroup viewers=PlayerGroupAll();
    for(t=1;t<=2;t+=1){
        for(s=1;s<=6;s+=1){
            ship=DefaultResourceRegeneration.lII1l1lI[t][s];
            if(ship==null || !UnitIsAlive(ship)){
                sa3Hud[t][s].layersReady=false;
                continue;
            }
            tag=UnitGetTag(ship);
            refresh=!sa3Hud[t][s].layersReady || tag!=sa3Hud[t][s].tag;
            percent=UnitGetPropertyFixed(ship,c_unitPropShieldsPercent,c_unitPropCurrent);
            for(k=1;k<=3;k+=1){
                shown=percent>25*k;
                image=DefaultResourceRegeneration.l1I1l1l1l[t][s][k];
                if(refresh || sa3Hud[t][s].image[k]!=image || sa3Hud[t][s].shown[k]!=shown){
                    DialogControlSetVisible(image,viewers,shown);
                    sa3Hud[t][s].image[k]=image;
                    sa3Hud[t][s].shown[k]=shown;
                }
            }
            sa3Hud[t][s].tag=tag;
            sa3Hud[t][s].layersReady=true;
        }
    }
}

void SA3_HudEmblem(int t,int s,string path,playergroup viewers){
    int k;
    libNtve_gf_SetDialogItemImage(DefaultResourceRegeneration.resourceRate[t][s],path,viewers);
    for(k=1;k<=3;k+=1){
        libNtve_gf_SetDialogItemImage(DefaultResourceRegeneration.l1I1l1l1l[t][s][k],"TransperentImage.dds",viewers);
    }
}

void l11Ill1II(){
    int t;
    int s;
    int p;
    unit ship;
    text tip;
    playergroup viewers=PlayerGroupAll();
    for(t=1;t<=2;t+=1){
        for(s=1;s<=6;s+=1){
            p=AsymmetricKeyAlgorithm.Il1l111I[t][s];
            ship=DefaultResourceRegeneration.lII1l1lI[t][s];
            tip=(TextWithColor(PlayerName(p),libNtve_gf_ConvertPlayerColorToColor(PlayerGetColorIndex(p,true)))+
                (StringExternal("Param/Value/17AA6C2D")+(StringExternal("Param/Value/911891B3")+
                (IntToText(DefaultParticleGravity[p].musicLoop)+(StringExternal("Param/Value/544B5E78")+
                (IntToText(DefaultParticleGravity[p].powerState)+(StringExternal("Param/Value/BC8A7DFB")+
                (IntToText(DefaultParticleGravity[p].ll1l1llIl)+StringToText("")))))))))+
                StringExternal("Param/Value/531DC51F")+
                TextWithColor(FixedToText(UnitGetPropertyFixed(ship,c_unitPropBountyMinerals,c_unitPropCurrent),c_fixedPrecisionAny),Color(0,50.20,100))+
                StringExternal("Param/Value/14E4F3EC")+
                TextWithColor(FixedToText(UnitGetPropertyFixed(ship,c_unitPropBountyVespene,c_unitPropCurrent),c_fixedPrecisionAny),Color(0,50.20,0));
            libNtve_gf_SetDialogItemTooltip(DefaultResourceRegeneration.IIl1IIII[t][s],tip,viewers);
            if(PlayerStatus(p)==c_playerStatusActive){
                if(ship==null || !UnitIsAlive(ship)){
                    if(KeMinimumIncrement[t]){SA3_HudEmblem(t,s,"Assets/Textures/decal_terran_0002_01.dds",viewers);}
                    if(MmZeroPageThreadActive[t]){SA3_HudEmblem(t,s,"Assets\\Textures\\decal_protoss_0013_01.dds",viewers);}
                    if(DefaultUIElementSize[t]){SA3_HudEmblem(t,s,"Assets\\Textures\\decal_zerg_0027_01.dds",viewers);}
                }
            }else{
                libNtve_gf_SetDialogItemImage(DefaultResourceRegeneration.resourceRate[t][s],"Assets\\Textures\\btn-command-stop.dds",viewers);
                DialogControlFadeTransparency(DefaultResourceRegeneration.resourceRate[t][s],viewers,0,50);
            }
        }
    }
    libNtve_gf_SetDialogItemText(DefaultPathfindingWeight.bytesRead,
        TextTimeFormat(StringToText("<hour2/>:<min2/>:<sec2/>"),FixedToInt(TimerGetElapsed(BlockSize.llllIl1II))),viewers);
    libNtve_gf_SetDialogItemTooltip(DefaultPathfindingWeight.bytesRead,
        StringExternal("Param/Value/7CA40774")+TextTimeFormat(StringToText("<hour2/>:<min2/>:<sec2/>"),FixedToInt(TimerGetElapsed(BlockSize.lI11lll))),viewers);
}
'''


def _original_range(raw):
    a = raw.index(_BEGIN)
    b = raw.index(_END, a)
    if sha256(raw[a:b]).hexdigest() != _EXPECTED:
        raise ValueError("Unexpected scoreboard source, check for conflicting edits")
    return a, b


def apply(raw: bytes) -> bytes:
    """Replace only the three periodic scoreboard functions from CN 1.2."""
    a, b = _original_range(raw)
    return raw[:a] + _HUD + raw[b:]


def instrument(raw: bytes) -> bytes:
    """Optional offline-only counters. Works on the original or optimized map."""
    if b'SA3_HudTicks' in raw:
        raise ValueError("HUD counters already present")
    if _HUD in raw:
        a = raw.index(_HUD)
        b = a + len(_HUD)
        tick = b'for(t=1;t<=2;t+=1)'
        calls = (b'libNtve_gf_SetDialogItemMaximumValue(', b'libNtve_gf_SetDialogItemCurrentValue(', b'DialogControlSetVisible(')
        expected = (1, 1, 1)
    else:
        a, b = _original_range(raw)
        tick = b'lI1II11l='
        calls = (b'II11ll1I(', b'RtlDeleteElementGenericTableAvl(', b'l1IIIIllI(')
        expected = (4, 4, 6)
    body = raw[a:b]
    if tick not in body or tuple(body.count(call) for call in calls) != expected:
        raise ValueError("HUD counter sites changed")
    body = body.replace(tick, b'SA3_HudTicks+=1;' + tick, 1)
    names = (b'SA3_HudMaxWrites', b'SA3_HudValueWrites', b'SA3_HudLayerWrites')
    for name, call in zip(names, calls):
        body = body.replace(call, name + b'+=1;' + call)
    counters = b'\n'.join(b'int ' + name + b'=0;' for name in (b'SA3_HudTicks', *names))
    return raw[:a] + b'\n' + counters + b'\n' + body + raw[b:]
