from pathlib import Path
import os,mpyq,re,hashlib
cache=Path(os.environ['ProgramData']+'/Blizzard Entertainment/Battle.net/Cache')
def find(h,ext='s2ma'):return cache/h[:2]/h[2:4]/(h+'.'+ext)
keys=["","","","","","","","","","421a0302f241f77f782a44579996d22c4446b8fd51d4e8b634c2a4470aee6960","a091001b2585b1463e196b3cb787e3d43d003a897ce6ec295f46adc348086069","24d36b0555d327a0c4622b36d216f2ab8189d999f7062d9fa8c79d1e8709210b","600126662bd1ff3407a4de7d2b568247551719113d9a1fe46cc37094ccd14867","c3e6e7cb5200895f7cbce46731b40926bf04a4b4222025be2ea07afa5f986ebf","66c8e54f00a6455272ca4d256540477bdcc1e945aeea75f744b7a66df232cb13","8aa8e1d9cbcd0591e155de78160d8d2f4aa6b54800d559042eab472edd980f77"]
def archive(i):return mpyq.MPQArchive(str(find(keys[i])),listfile=False)
a=archive(15)
v=archive(14)
def read(fn,ar=a):return (ar.read_file(fn) or b'').decode('utf-8-sig','replace').replace('\r','')
ud=r'Base.SC2Data\GameData\UserData.xml'
gs=r'zhCN.SC2Data\LocalizedData\GameStrings.txt'

import ast,operator,functools
s=read('MapScript.galaxy')
L=['']+s.splitlines()
ops={ast.BitXor:operator.xor,ast.LShift:operator.lshift,ast.RShift:operator.rshift,ast.Invert:operator.invert,ast.USub:operator.neg,ast.Add:operator.add,ast.Sub:operator.sub,ast.BitAnd:operator.and_,ast.BitOr:operator.or_}
def walk(node):
 if isinstance(node,ast.Name):return constants[node.id]
 if isinstance(node,ast.Constant) and isinstance(node.value,int):return node.value
 if isinstance(node,ast.UnaryOp):return ops[type(node.op)](walk(node.operand))
 if isinstance(node,ast.BinOp):
  l,r=walk(node.left),walk(node.right)
  if isinstance(node.op,(ast.LShift,ast.RShift)):assert 0<=r<32
  return ops[type(node.op)](l,r)
 raise ValueError(node)
@functools.lru_cache(maxsize=300000)
def calc(x):return (walk(ast.parse(x,mode="eval").body)+2**31)%2**32-2**31
constants={}
for l in L[15:65]:
 n,z=l.split(';')[0].split('=')
 constants[n]=calc(z)
valid=re.compile(r'(?<![a-zA-Z_0-9])\((?=[\d(~-]|lll)(?:[0-9a-fA-FxX~+^()<>\-]|lll[1Il]{6}){12,}\)')
def fold(m):
 x=m[0];d=0
 for i,c in enumerate(x):
  if c=='(':d+=1
  if c==')':d-=1
  if not d:
   try: return str(calc(x[:i+1]))+valid.sub(fold,x[i+1:])
   except (SyntaxError,KeyError,ValueError,AssertionError):break
 return '('+valid.sub(fold,x[1:])
def simplify(x):return valid.sub(fold,x)
if __name__=='__main__':
 print(constants)
 print(simplify(' '.join(L[67:103])))
 print(simplify(L[747]))
 print(simplify(L[3776]))
 print(simplify(L[714][-240:]))
