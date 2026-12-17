import ctypes as c,ctypes.wintypes as w,sys,uuid,subprocess
from pathlib import Path
if len(sys.argv)<2:
 for env in ('separate','normal'):
  subprocess.run([sys.executable,__file__,env],check=True)
 sys.exit()
u=c.WinDLL('user32',use_last_error=True)
p=c.c_void_p;i=c.c_uint
if sys.argv[1]=='separate':
 u.CreateDesktopW.restype=p
 desk=u.CreateDesktopW('D3Dtest'+uuid.uuid4().hex,None,None,0,0x1ff,None)
 assert desk and u.SetThreadDesktop(p(desk)), c.get_last_error()
u.CreateWindowExW.restype=p
hw=u.CreateWindowExW(0x08000080,'STATIC','SC2 local DX test',0x80000000,0,0,800,600,None,None,None,None)
assert hw,c.get_last_error()
class Pres(c.Structure):
 _fields_=[(n,i) for n in ['width','height','fmt','count','msa','msq','swap']]+[('win',p)]+[(n,i) for n in ['windowed','depth','format','flag','hz','interval']]
d=c.WinDLL('d3d9')
d.Direct3DCreate9.restype=p
api=d.Direct3DCreate9(32)
def vfunc(obj,idx,*args):
 addr=c.cast(obj,c.POINTER(c.POINTER(p))).contents[idx]
 return c.WINFUNCTYPE(i,p,*args)(addr)
print('context',sys.argv[1], 'adapter count',vfunc(api,4)(api))
for adapter in range(vfunc(api,4)(api)):
 for flags in (0x40,0x20):
  pp=Pres(800,600,21,1,0,0,1,hw,1,0,0,0,0,0x80000000)
  device=p()
  hr=vfunc(api,16,i,i,p,i,p,p)(api,adapter,1,hw,flags,c.byref(pp),c.byref(device))
  print('adapter',adapter,'mode',flags,'result',hex(hr),bool(device))
  if device:vfunc(device,2)(device)
vfunc(api,2)(api)
u.DestroyWindow(p(hw))
