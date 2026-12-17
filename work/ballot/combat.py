from ballot.base import *
import re
def apply(raw):
 s=raw.decode('utf8')
 lines=['']+s.split('\n')
 assert 'sa3RewardMinerals' in lines[17340] and 'KeSystemTime.gameMode' in lines[20334]
 helper=(folder/'combat.galaxy').read_text('utf8')
 # All three paths retain their own original bounty factors, enemy filters,
 # visuals, and bank guards. Move the assist record under the payout predicate.
 for lo,hi in [(17359,17363),(17382,17384),(17403,17405)]:
  q=simplify('\n'.join(lines[lo:hi+1]))
  original=q
  old='inputMousePosition[l1l1I1ll]=((KeSystemTime.IlII1lI[IlI11ll1][llI11lII][l1l1I1ll]+inputMousePosition[l1l1I1ll])/IntToFixed(2));'
  q=once(q,old,'inputMousePosition[l1l1I1ll]+=KeSystemTime.IlII1lI[IlI11ll1][llI11lII][l1l1I1ll];')
  # Remove the pre-normalization 1-point rule. An assist requires a share >5%.
  hit=re.search(r'if\(\(ll1llllll!=l1l1I1ll\)&&\(inputMousePosition\[l1l1I1ll\]>=1\)\)\{(DefaultParticleGravity\[l1l1I1ll\].ll1l1llIl\+=1;lllll1lI\([^;]+;)\}',q)
  assert hit,(lo,q[:100])
  log=hit[1].replace('l1llIlI1(llI11lII,false)','l1llIlI1(l1l1I1ll,false)')
  q=once(q,hit[0],'')
  q=once(q,'(inputMousePosition[l1l1I1ll]>5)){','(inputMousePosition[l1l1I1ll]>5)){'+log)
  q=once(q,'((inputMousePosition[l1l1I1ll]*IntToFixed(100))/inputMousePosition[0])','SA3_Percent(inputMousePosition[l1l1I1ll],inputMousePosition[0])')
  q=q.replace('inputMousePosition[l1l1I1ll]>0.8','inputMousePosition[l1l1I1ll]>0.0')
  if lo==17359:
   q=once(q,'if((inputMousePosition[l1l1I1ll]>1))','if((inputMousePosition[l1l1I1ll]>0.0))')
   q=once(q,'unitHealth=1;l1l1I1ll=1;', 'for(unitHealth=1;unitHealth<=12;unitHealth+=1){cameraDirection[unitHealth]=0.0;ll1Illl1l[unitHealth]=0;}unitHealth=1;l1l1I1ll=1;')
  assert q.count('DefaultParticleGravity[l1l1I1ll].ll1l1llIl+=1')==1
  assert q.count('SA3_Percent(')==1 and '/inputMousePosition[0]' not in q
  assert q.count('>5)){DefaultParticleGravity')==1
  assert q.count('PlayerModifyPropertyInt(')==original.count('PlayerModifyPropertyInt(')
  assert q.count('l11IllII(')==original.count('l11IllII(')
  assert q.count('sa3StatsMatch&&sa3StatsValid')==1
  lines[lo:hi+1]=q.split('\n')
  assert len(lines)==len(s.split('\n'))+1
 # Place declarations at a function boundary, with no dependency on the old wrappers.
 assert lines[17338].startswith('IlllIll(int') and lines[17337].endswith('void')
 lines[17337]=lines[17337][:-4]+'\n'+helper+'\nvoid'
 lines[20331]=once(simplify(lines[20331]),'if((lII11II1(KeSystemTime.gameMode[ll1llllll])>0))','if(SA3_ContinueStreak(ll1llllll))')
 lines[20334]=once(simplify(lines[20334]),'KeSystemTime.lIlIll11[ll1llllll]=1;l1IIlII(1,Il11I1ll[152]);','KeSystemTime.lIlIll11[ll1llllll]=1;')
 lines[20334]=once(lines[20334],'lII11llI(KeSystemTime.gameMode[ll1llllll],300,false,Il11I1ll[152]);','')
 lines[20335]=once(lines[20335],'}}return','}}SA3_ClearHits(llI11lII);return')
 assert 'EventUnitDamageAbsorbed()' in human(lines[20355]) and lines[20355].endswith('}return')
 lines[20355]='true;}SA3_RecordHit(UnitGetOwner(EventUnit()),EventUnitDamageSourcePlayer(),EventUnitDamageAbsorbed());return'
 assert s.count('IIl1lIIl(III1Ill1,false);')==2
 lines[20357]=once(lines[20357],'IIl1lIIl(III1Ill1,false);','TriggerEnable(III1Ill1,true);')
 lines[20377]=once(lines[20377],'IIl1lIIl(III1Ill1,false);','')
 result='\n'.join(lines[1:])
 assert result.count('III1Ill1,false')==0 and result.count('III1Ill1,true')==1
 assert result.count('DefaultResourceRegeneration.lII1l1lI[')==s.count('DefaultResourceRegeneration.lII1l1lI[')
 assert result.count('SA3_Percent(')==4
 return result.encode('utf8')
if __name__=='__main__':
 a=src();sc=apply(a.read_file(code));check(folder/'scratch',sc)
