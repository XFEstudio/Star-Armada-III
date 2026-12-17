"""Select an explicitly authorized radio option on the editor's native Publish dialog.
No cursor, key input, window focus, confirmation or network operation."""
from pathlib import Path
import sys,ctypes as c,time,json,hashlib
from ctypes import wintypes as w
u=c.WinDLL('user32',use_last_error=True)
cap=Path('work/visual')/sys.argv[1]
snap=json.loads((cap/'capture.json').read_text(encoding='utf8'))
win=snap['source']['target']
h=int(win['hwnd'],0)
pid=w.DWORD();u.GetWindowThreadProcessId(h,c.byref(pid))
assert pid.value==win['pid'] and Path(win['executable']).name.lower() in ('sc2editor.exe','sc2editor_x64.exe')
assert time.time()-(cap/'capture.png').stat().st_mtime<120 and snap['status']=='captured' and snap['client_only']
assert hashlib.sha256((cap/'capture.png').read_bytes()).hexdigest()==snap['image']['sha256']
def text(handle):
 s=c.create_unicode_buffer(128)
 u.SendMessageW(handle,13,128,s)
 return s.value
def button(i):
 x=u.GetDlgItem(h,i);s=c.create_unicode_buffer(128)
 u.GetClassNameW(x,s,128)
 assert s.value.lower()=='button' and u.GetParent(x)==h
 return x
def state(i):return u.SendMessageW(button(i),0xf0,0,0)
assert text(h)==win['title']=='发布文档' and u.IsWindowVisible(h) and u.IsWindowEnabled(h) and not u.IsIconic(h)
assert text(button(27))=='显示真实名称' and state(27)==0
ix=int(sys.argv[2]);assert ix in (26,28)
start,end=(25,26) if ix==26 else (28,29)
labels={25:'私人',26:'公开',28:'已锁定',29:'未锁定'}
for i in (start,end):
 btn=button(i)
 assert text(btn)==labels[i] and u.GetWindowLongW(btn,-16)&15==9
 assert u.IsWindowVisible(btn) and u.IsWindowEnabled(btn)
btn=button(ix)
assert not state(ix)
before=u.GetForegroundWindow()
with (cap/'select.json').open('x',encoding='utf8') as f:
 json.dump(dict(handle=btn,choice=labels[ix],prior=[state(i) for i in (25,26,27,28,29)]),f,ensure_ascii=False)
assert u.CheckRadioButton(h,start,end,ix)
assert state(ix)==1 and state((end+start)-ix)==0
assert u.PostMessageW(h,0x111,ix,btn)
time.sleep(0.45)
print('selection',labels[ix],[(labels[i],state(i))for i in labels], 'real name',state(27),'foreground unchanged',before==u.GetForegroundWindow())
