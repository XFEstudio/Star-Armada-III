from fleet.base import *
from fleet import bugs,textfix,hulls,registry
def lookup(name,values):
 s='string SA3_'+name+'(int i){\n'
 for n,v in enumerate(values,1):s+='    if(i==%d){return %s;}\n'%(n,json.dumps(v,ensure_ascii=False))
 return s+'    return "";\n}\n'
def build(ar):
 ch={**bugs.apply(ar),**textfix.apply(ar)}
 icons=hulls.apply(ch,ar)
 from fleet import tower,leaver,emp,descriptions
 descriptions.apply(ch,ar)
 emp.apply(ch,ar)
 sc=leaver.apply(tower.apply(registry.apply(ar.read_file(code))))
 head='''
bool SA3_TestFleetOn=false;
unit SA3_TrialBase(int p){
    unit u;
    unitfilter f=UnitFilter(0,0,0,0);
    u=UnitGroupUnit(UnitGroup("FlagshipDock",p,RegionEntireMap(),f,1),1);
    if(u==null){u=UnitGroupUnit(UnitGroup("HiveNest",p,RegionEntireMap(),f,1),1);}
    if(u==null){u=UnitGroupUnit(UnitGroup("QuantumGate",p,RegionEntireMap(),f,1),1);}
    return u;
}
'''+lookup('TrialIcon',icons)
 sc=once(sc,b'trigger sa3SandboxJoin;',b'trigger sa3SandboxJoin;\n'+head.encode())
 ui=lookup('Number',['F%02d'%i for i in range(1,16)])+lookup('Name',hulls.names)+lookup('Role',hulls.roles)+lookup('Tip',hulls.tips)
 ui+='string SA3_Label(int i){return SA3_Number(i)+" "+SA3_Name(i);}\n'
 ui+=(folder/'ui.galaxy').read_text('utf8')+'\n'
 ui+=(folder/'extras.galaxy').read_text('utf8')+'\n'
 marker=b'void SA3_Initialize(){'
 sc=once(sc,marker,ui.encode()+marker)
 hook=b'll11l1III(); IllIlll1();'
 sc=once(sc,hook,hook+b' TriggerAddEventTimeElapsed(TriggerCreate("SA3_TrialPoll"),1.0,c_timeGame);')
 ch[code]=sc
 return ch
if __name__=='__main__':
 ar=src();ch=build(ar);print('text',len(ch[gs.encode()]))
 check(folder/'test-source',ch[code])
