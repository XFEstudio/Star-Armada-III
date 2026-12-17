"""Query native editor menu items or invoke one exact, enabled command on a confirmed editor window."""
import ctypes as c,ctypes.wintypes as w,sys,json,os,re,time,hashlib
from pathlib import Path
u=c.WinDLL('user32',use_last_error=True)
k=c.WinDLL('kernel32',use_last_error=True)
hwnd=int(sys.argv[1],0)
p=c.c_void_p
u.GetMenu.argtypes=[p];u.GetMenu.restype=p
u.GetSubMenu.argtypes=[p,c.c_int];u.GetSubMenu.restype=p
u.GetMenuItemCount.argtypes=[p];u.GetMenuStringW.argtypes=[p,w.UINT,w.LPWSTR,c.c_int,w.UINT]
u.GetMenuState.argtypes=[p,w.UINT,w.UINT];u.GetMenuItemID.argtypes=[p,c.c_int]
u.GetWindowThreadProcessId.argtypes=[p,c.POINTER(w.DWORD)]
pid=w.DWORD();u.GetWindowThreadProcessId(hwnd,c.byref(pid))
k.OpenProcess.restype=p;k.CloseHandle.argtypes=[p]
ph=k.OpenProcess(4096,0,pid)
n=w.DWORD(4096);sz=c.create_unicode_buffer(n.value)
assert ph and k.QueryFullProcessImageNameW(p(ph),0,sz,c.byref(n))
k.CloseHandle(ph)
assert Path(sz.value).name.lower() in ('sc2editor.exe','sc2editor_x64.exe')
def items(h,level=0,root=''):
 for i in range(u.GetMenuItemCount(h)):
  s=c.create_unicode_buffer(1024)
  u.GetMenuStringW(h,i,s,1024,1024)
  v=s.value
  if not v:continue
  sub=u.GetSubMenu(h,i)
  state=u.GetMenuState(h,i,1024)
  itemid=u.GetMenuItemID(h,i)
  yield root+v,itemid,state&3
  if sub:yield from items(sub,level+1,root+v+'/')
menu=u.GetMenu(hwnd)
assert menu,'No native menu'
found=list(items(menu))
if len(sys.argv)<=3:
 for name,id_,disabled in found:
  if (len(sys.argv)==2 and '/' not in name) or (len(sys.argv)==3 and re.search(sys.argv[2],name,re.I)):
   print(id_,disabled,repr(name))
else:
 assert sys.argv[2]=='invoke'
 cmd=int(sys.argv[3]);label=sys.argv[4]
 hits=[s for s,i,f in found if i==cmd and label in s and not f]
 assert len(hits)==1,hits
 cap=Path('work/visual')/sys.argv[5]
 r=json.loads((cap/'capture.json').read_text(encoding='utf-8-sig'))
 target=r['source']['target']
 assert r['status']=='captured' and int(target['hwnd'],0)==hwnd and target['pid']==pid.value
 assert time.time()-(cap/'capture.png').stat().st_mtime<120
 assert r['image']['sha256']==hashlib.sha256((cap/'capture.png').read_bytes()).hexdigest()
 assert u.IsWindowVisible(hwnd) and not u.IsIconic(hwnd) and u.IsWindowEnabled(hwnd)
 assert 0<cmd<65536
 record=cap/'menu-command.json'
 with record.open('x',encoding='utf8') as f:
  json.dump(dict(pid=pid.value,hwnd=hwnd,label=hits[0],command=cmd),f,ensure_ascii=False)
 assert u.PostMessageW(p(hwnd),0x111,cmd,0)
 print('Sent one native menu command:',hits)
