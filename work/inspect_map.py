from probe import *
import json,struct
def unpack(t):
 for l in t:
  st=''.join(re.findall(r'lllIlI11l\[0\]\+?="([^"]*)"',simplify(l)))
  buf=bytes((int(c[1:],16) if c[0]=='x' else int(c,8))>>1 for c in st.split('\\')[1:])
  assert len(buf)==1280,len(buf)
  for i in range(0,len(buf),5):
   u,b,c,d,e=buf[i:i+5]
   yield (u+(b<<7)+(c<<14)+(d<<21)+((e&7)<<28))*(-1 if e&8 else 1)
def strings():
 buf=b''.join(struct.pack('<i',n) for n in unpack(L[103:715]))
 buf=bytes(x^112 for x in buf)
 a=0
 for n in list(unpack(L[718:747]))[:7182]:
  b=n^3186981
  assert a<=b<=len(buf)
  yield buf[a:b].decode('utf8','replace')
  a=b
if __name__=='__main__':
 words=list(strings())
 print(len(words),words[:10],words[-12:])
 for i,j in enumerate(words):
  if re.search(r'BAN_|MUTE_|Kick|DPA|DPAT|PMS|admin|sealed|禁言|封禁|SA3Imperial|40940323|3C9763C2|silence|管理员|黑名单',j,re.I):print(i,j[:70])
 def sym(m):
  i=int(m[4]) if m[4] else (int(m[1])<<16)+(int(m[2])<<8)+int(m[3])
  return json.dumps(words[i],ensure_ascii=False) if len(words[i])<160 else '"<str%d>"'%i
 x=simplify('\n'.join(['']*750+L[750:]))
 x=re.sub(r'lllIIl1lI\[(\d+)\]\[(\d+)\]\[(\d+)\]|lllIII11I\((\d+)\)',sym,x)
 Path('work/folded.txt').write_text(x,encoding='utf8')
 print('done')
