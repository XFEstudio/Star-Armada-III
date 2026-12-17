"""Reward *display* only. No change to eligibility, payouts or bank writes."""
import re

_PREFIX = "Param/Value/"

# Reward labels cover kill, PvP assist, NPC assist and environmental assist.
_LABELS = {
    "7D8B46CD": "　·　", "B56D6E83": " 获得助攻",
    "A003CB7B": "号 ", "C59F546A": " 获得助攻",
    "95767A50": "号 ", "2984894E": " 获得助攻",
    "728E1479": "　伤害记录　", "0D44341B": "　伤害占比（%）　",
    "D047B6DA": "　·　", "E5486668": " 击杀赏金　矿物 +", "EED60825": "　伤害占比 ",
    "D28E5FD0": " 击杀了 ", "14A7B56A": "，获得赏金　矿物 +",
    "9FD89981": "　·　", "B838B93A": " 助攻赏金　矿物 +", "9CA98AE7": "　伤害占比 ",
    "E136E1EF": "% 伤害贡献　", "F8213985": "% 伤害贡献　",
    "9161A5CF": "助攻赏金", "008B2972": "助攻赏金",
    "2F425802": "　·　", "BF0BC2AF": " 阵亡", "3F592931": "（来源不明）",
    "1B52B349": "　·　", "81C9FAFC": "号 ", "ABA59041": " 阵亡，击杀者为 ",
    "75779331": " 被敌方部队击杀。", "18FC1FBC": " 阵亡，伤害来源不明。",
    "39BBABD2": " 的舰船自毁了。",
    "307863DA": " / ", "1CFDBBE2": " / ",
    "B7CCF2E3": "<n/>队伍 1 击杀进度", "9241442E": "<n/>队伍 2 击杀进度",
}
_PLAIN = ("E5486668", "B838B93A", "4FD459B6", "09582044", "1D8AA439",
          "3DF62CEE", "37294B4C", "D98EF399", "A51F56FF")
_RICH = (("14A7B56A","70583E29","6DDFDFD3"),
         ("B919D13A","E4FBB64E","B8D399B0"),
         ("116CDF30","EE82FA6F","FFD1217B"),
         ("2545D84A","75B273D7","78EAAD95"))
for _k in _PLAIN[2:] + tuple(row[0] for row in _RICH[1:]):
    _LABELS[_k] = " 助攻赏金　矿物 +"
for _, _k, _ in _RICH:
    _LABELS[_k] = "　瓦斯 +"
for _k in ("9BEF9E8F","32A6E02F","BAE174EF","D38E7D49",
           "A1E50760","04BE621D","6E562080","D7ED931F"):
    _LABELS[_k] = "号 "
for _k in ("E5648542","031DC9A0","9AD24AEE","65EA0565","7A27A999",
           "98BFFF5E","B4AD9B64","CB643690","EEB2971A","521B61EF"):
    _LABELS[_k] = "　·　"

def _ext(key):
    return 'l1ll11111("Param/Value/'+key+'")'

def _once(s,old,new):
    if s.count(old)!=1:
        raise ValueError('Expected one reward fragment: '+old[:92])
    return s.replace(old,new,1)

def _patch(body):
    # Exactly one fresh local for each callback. Remember the already rounded
    # mineral amount before the original temporary is reused for vespene.
    anchor='I11l1lll,unit IIlIl1lI){int'
    assert body.count(anchor)==3
    body=body.replace(anchor, 'I11l1lll,unit IIlIl1lI){int sa3RewardMinerals=0;int')
    body,count=re.subn(r'IlI11ll1=I1IIIl\([^;]+\.keyHandle[^;]*;',
                       lambda m:m[0]+'sa3RewardMinerals=IlI11ll1;',body)
    assert count==4
    old='DecryptWithStreamKey(IlI11ll1)'
    for label in _PLAIN:
        prefix=_ext(label)+'+'
        body=_once(body,prefix+old,prefix+'IntToText(sa3RewardMinerals)+'+_ext('70583E29')+'+'+old)
    for left,middle,end in _RICH:
        lo=body.index(_ext(left))+len(_ext(left))
        hi=body.index(_ext(end),lo)
        assert body[lo:hi].count(old)==2 and body[lo:hi].count(_ext(middle))==1
        body=body[:lo]+body[lo:hi].replace(old,'IntToText(sa3RewardMinerals)',1)+body[hi:]

    # Keep slot numbers separate from player names and percentages distinct
    # from absolute damage. Two legacy log rows omitted the last two slot IDs.
    for key,player in (('7D8B46CD','l1l1I1ll'),('D047B6DA','ll1llllll'),
                       ('9FD89981','l1l1I1ll'),('E136E1EF','l1l1I1ll'),('F8213985','l1l1I1ll')):
        prefix=_ext(key)+'+DecryptWithStreamKey('+player+')'
        body=_once(body,prefix,prefix+'+'+_ext('81C9FAFC'))
    for k,i in (('65EA0565',5),('7A27A999',6),('EEB2971A',5),('521B61EF',6)):
        tag=_ext(k)
        body=_once(body,tag,tag+'+IntToText(ll1Illl1l['+str(i)+'])+'+_ext('81C9FAFC'))
    for k in ('EED60825','9CA98AE7'):
        p=body.index(_ext(k))
        p=body.index('))));',p)+2
        body=body[:p]+'+StringToText("%")'+body[p:]
    return body

def apply(script: bytes, text: dict[str,str]) -> bytes:
    """Operate on the CN team's source in memory, before MPQ repacking."""
    s=script.decode('utf8')
    begin=s.index('IlllIll(int\nIlIl1I11,int\nI11l1lll,unit IIlIl1lI){int')
    end=s.index(';',s.index(_ext('78EAAD95'),begin))+1
    before=s[begin:end]
    after=_patch(before)
    # Verify all non-display statements, including every branch, ownership
    # check, cooldown and resource write, still match the same bytes.
    def nondisplay(q):
        q=q.replace('int sa3RewardMinerals=0;','').replace('sa3RewardMinerals=IlI11ll1;','')
        return re.sub(r'\b(?:lllll1lI|l11ll1llI|MmQuerySystemSize)\([^;]+;', '', q)
    assert nondisplay(before)==nondisplay(after)
    # The standard and unknown-source death records already carry slot IDs.
    # Insert a separator between each ID and name, as for the assist records.
    s=s[:begin]+after+s[end:]
    for key,person in [('2F425802','llI11lII'),('ABA59041','ll1llllll')]:
        tag=_ext(key)+'+DecryptWithStreamKey('+person+')'
        s=_once(s,tag,tag+'+'+_ext('81C9FAFC'))
    # Unoccupied slots can lose a startup unit. Suppress only their
    # nameless HUD notification. Leave the event, log and sound alone.
    at=s.index(_ext('18FC1FBC'))
    lo=s.rindex('l11ll1llI(',0,at)
    hi=s.index(';',at)+1
    assert _ext('00FFA3EA') in s[lo:hi] and s[lo:hi].count(';')==1
    s=s[:lo]+'if(llI11lII>=1&&llI11lII<=12&&PlayerType(llI11lII)==Il11I1ll[129]&&PlayerStatus(llI11lII)==Il11I1ll[77]){'+s[lo:hi]+'}'+s[hi:]
    assert all(_PREFIX+k in text for k in _LABELS)
    text.update({_PREFIX+k:v for k,v in _LABELS.items()})
    return s.encode('utf8')
