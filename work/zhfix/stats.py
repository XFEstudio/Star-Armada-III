"""Use the signed local stats bank only. No account IDs or profile-driven gameplay."""
from pathlib import Path
import re

DECLS = '''
bool sa3StatsLoaded = false;
bool sa3StatsMatch = false;
bool sa3StatsDone = false;
bool[16] sa3StatsValid;
int[16] sa3Rating;
int[16][16] sa3ResultLabel;
int[16][16] sa3RatingLabel;
bool[16][16] sa3RowReady;

int SA3_ReadCounter(bank b, string key) {
    int value;
    if (!BankValueIsType(b, "Player", key, c_bankTypeInt)) { return 0; }
    value = BankValueGetAsInt(b, "Player", key);
    if (value < 0 || value > 100000000) { return 0; }
    return value;
}

void '''
def once(s,old,new):
    assert s.count(old)==1,(old[:74],s.count(old))
    return s.replace(old,new,1)

def apply(raw,t):
    s=raw.decode('utf8')
    a=s.index('void\nll11lI1(){int')
    b=s.index('bool sa3SoloStart=false;',a)
    assert s[a:b].count('SA3FairLocal')==1
    s=s[:a]+DECLS+Path(__file__).with_suffix('.galaxy').read_text('utf8')+'\n'+s[b:]
    s=once(s,'lI1IIl1();ExTryToAcquireFastMutex();','lI1IIl1();ll11lI1();ExTryToAcquireFastMutex();')
    # This old increment had no bank and could execute after creation of the panel.
    s,n=re.subn(r'for\(buildingID=[^;]+;buildingID<=[^;]+;buildingID\+=[^;{}]+\)\{KiFastCallEntry\[buildingID\]\+=[^;]+;\}PaddingMode=true;', 'PaddingMode=true;',s)
    assert n==1
    # All winner paths already call this single guarded routine. Do not let
    # the old per-mode bookkeeping re-credit a second, sometimes late, event.
    pattern=(r'InputManager\[(\w+)\]\.l11III1-=[^;]+;\s*III1l1l1\(InputManager\[\1\]\.l1lIlIlI,"Player","Lost",InputManager\[\1\]\.l11III1\);'
             r'InputManager\[\1\]\.powerIrp\+=[^;]+;III1l1l1\(InputManager\[\1\]\.l1lIlIlI,"Player","Won",InputManager\[\1\]\.powerIrp\);\s*IoCompleteRequest\(InputManager\[\1\]\.l1lIlIlI\);')
    s,n=re.subn(pattern,'',s)
    assert n==9,n
    anchor='MmLowCommitThreshold.Il11llIl=true;DataIntegrityKey=true;'
    s=once(s,anchor,anchor+'SA3_FinishStats(ll1l1111I,PaddingMode);')
    # Leave all existing K/D, assist and time arithmetic intact. Guard the
    # write adapters for unverified banks, observers, CPUs and trial matches.
    def guarded(m):
        p=m[2]
        return 'if(sa3StatsMatch&&sa3StatsValid['+p+']){'+m[0]+'}'
    pattern=r'((?:I1lll1l1|III1l1l1)\(InputManager\[(\w+)\]\.l1lIlIlI,"Player","(?:Assists|Kills|Deaths|GameTimeSpent)",[^;]+;IoCompleteRequest\(InputManager\[\2\].l1lIlIlI\);)'
    s,n=re.subn(pattern,guarded,s)
    assert n==6 and s.count('IoCompleteRequest(InputManager[')==n,n
    s=once(s,'lIIll111("PlayerHandle")','StringExternal("Param/Value/SA3WinLoss")')
    s=once(s,'if(ParticleManager[buildingID]!=""){IIIlII=IIIlII+lIIll111("(")+lIIll111(ParticleManager[buildingID])+lIIll111(")");}','')
    s=once(s,'PsOpenProcess(l1llIlI1(buildingID,false))','Color(92,96,100)')
    s=once(s,'200,50,Il11I1ll[140],150,(50*IllIIIlI+50),lIIll111(l1IlI111l(buildingID)),l11IIlIII(100,100,100),false,2);',
           '145,50,Il11I1ll[140],150,(50*IllIIIlI+50),SA3_WinLoss(buildingID),Color(75,93,100),false,2);sa3ResultLabel[I1IIIIl][buildingID]=DialogControlLastCreated();')
    start=s.index('ll1IIlIl("Param/Expression/lib_Auto_39C62E80","A"')
    end=s.index('\n',s.index('MmTotalCommittedPages[buildingID]',start))
    s=s[:start]+'''
l1(I1lIll(),74,50,Il11I1ll[140],350+l1II1I1II,(50*IllIIIlI+50),SA3_StatText(buildingID,false),Color(100,100,100),false,2);
l1(I1lIll(),84,50,Il11I1ll[140],425+l1II1I1II,(50*IllIIIlI+50),SA3_StatText(buildingID,true),Color(100,92,64),false,2);
sa3RatingLabel[I1IIIIl][buildingID]=DialogControlLastCreated();
sa3RowReady[I1IIIIl][buildingID]=true;'''+s[end:]
    assert 'PlayerHandle' not in s and 'MmTotalCommittedPages[buildingID]' not in s
    t['Param/Value/SA3WinLoss']='胜 / 负'
    t['Param/Value/6CF939A2']='战绩存档未能读取或校验失败。本局不覆盖旧记录，玩家列表以“--”标记。'
    t['Param/Value/lib_Auto_B6E1A7F7']='点击查看玩家战绩。输入 <c val="00FF00">-info</c> 可显示或隐藏此按钮。<n/>多人对战开局计入场数，胜负在结算后更新。单人和沙盒不计入。<n/>初始评分 2500，仅正常模式双方人数相同且每队至少 2 人时结算。'
    return s.encode('utf8')
