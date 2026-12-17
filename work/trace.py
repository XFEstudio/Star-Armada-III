from probe import *
x=Path('work/folded.txt').read_text('utf8');F=x.split('\n')

tab=dict(re.findall(r'l1I111Ill\[(\d+)\]=(\w+);',x))
natives={}
for m in re.finditer(r'\b(\w+)\(\)\{([^{}]+)\}', '\n'.join(F[750:3734])):
 calls=[v for v in re.findall(r'\b(\w+)\(',m[2]) if not v.startswith('DataTable') and v not in ('l1lIllI11','Ill1l1')]
 if calls:natives[m[1]]=calls[0]
aliases={}
for m in re.finditer(r'(\w+)\([^;{]*\)\{if\(ll1I1lI==2\)\{ll1I1lI\+=1;\}[^{}]*?l1I111Ill\[(\d+)\]\(\);',x):
 if tab[m[2]] in natives: aliases[m[1]]=natives[tab[m[2]]]
def human(t):
 t=re.sub(r'\b\w+(?=\()',lambda m:aliases.get(m[0],m[0]),t)
 t=re.sub(r'\d-S2-\d-\d+','[ID]',t)
 return t
H=['']*13000+human('\n'.join(F[13000:])).split('\n')
def pr(*a,limit=1400):
 for i in a:print(i,H[i][:limit])
def show(pat,start=13000,end=26300,width=200):
 for i,l in enumerate(H[start:end],start):
  m=re.search(pat,l)
  if m: print(i,l[max(0,m.start()-width//3):m.start()+width*2//3])
if __name__=='__main__':
 print(len(tab),len(natives),len(aliases))
 print([(k,v) for k,v in aliases.items() if re.search('^GameOver|KickFromGame|PlayerSetState|PlayerHandle|PlayerName$|UISetFrameVisible|UserDataGetString|PlayerSetAlliance|ChatMessage|^BankSave|^BankRemove$',v)])
 show(r'GameOver\(|KickFromGame|PlayerSetState\(|UISetFrameVisible\(|UserDataGetString\(|BankRemove\(|BankSave\(',width=150)
 print('missing',[n for n in tab.values() if n not in natives][:12])
