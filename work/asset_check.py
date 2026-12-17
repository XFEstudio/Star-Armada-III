from editor_pack import *
import os
srcf=base/'2386-editable.mpq.bak'
ar=mpyq.MPQArchive(str(srcf))
files=set(ar.files)
lockpath=next((Path(os.environ["TEMP"])/'StarCraftIITemp'/'Publish').glob('*/*.SC2Map'))
lock=mpyq.MPQArchive(str(lockpath),listfile=False)
def size(f):
 h=lock.get_hash_table_entry(f)
 return lock.block_table[h.block_table_index].archived_size if h else 0
def decode(f):
 return unpacked(*getblock(ar,f)).lower().replace(b'/',b'\\')
assets={f for f in files if f.lower().endswith((b'.dds',b'.m3',b'.tga',b'.ogg',b'.mp3',b'.wav',b'.png',b'.fxa'))}
models={f for f in assets if f.lower().endswith(b'.m3')}
basefiles=files-assets
def refs(d):
 return set(re.findall(rb'[^\\\x00\x01-\x1f\t\r\n"<>|=:\[\]]{1,140}\.(?:m3|dds|ogg|wav|mp3|fxa|tga|png)',d))
def short(f):return f.rsplit(b'\\',1)[-1].lower()
metad=b'\0'.join(decode(f) for f in basefiles)
mdl={f:decode(f) for f in models}
allmodels=b'\0'.join(mdl.values())
def orphan(d):
 return {f for f in assets if short(f) not in d}
if __name__=='__main__':
 noxml=orphan(metad)
 nolink={f for f in noxml if short(f) not in allmodels}
 usedmdl=b'\0'.join(mdl[f] for f in models-noxml)
 nolink2={f for f in noxml if short(f) not in usedmdl}
 for z in (noxml,nolink,nolink2):
  print(len(z),sum(map(size,z)),len(z&models))
 print('NO REFERENCES')
 for f in sorted(nolink,key=size,reverse=True)[:42]:print(round(size(f)/1e6,3),f.decode())
 print('ONLY UNUSED MODELS')
 for f in sorted(nolink2-nolink,key=size,reverse=True)[:28]:print(round(size(f)/1e6,3),f.decode())
