"""Subset writer shared with the project's package_map/editor_pack format.
Preserve original MPQ file data, sector compression and checksums. No game cache needed.
"""
import bz2, hashlib, struct, zlib
import mpyq

def u(n):return struct.pack('<I',n & 0xffffffff)
blocksize=16384
def enc(a,buf,name):
 k=a._hash('('+name+' table)','TABLE')
 d=0xeeeeeeee
 out=bytearray()
 for (v,) in struct.iter_unpack('<I',buf):
  d=(d+a.encryption_table[0x400+(k&255)])&0xffffffff
  out+=u(v^(k+d))
  k=(((~k<<21)+0x11111111)|(k>>11))&0xffffffff
  d=(v+33*d+3)&0xffffffff
 return bytes(out)
def unpacked(block,length,flags):
 def decomp(t,n):
  if len(t)==n:return t
  if t[0]==2:return zlib.decompress(t[1:])
  if t[0]==16:return bz2.decompress(t[1:])
  raise ValueError((t[:8],len(t),n))
 if flags&0x01000000:return decomp(block,length)
 if length==0:return b''
 count=(length+blocksize-1)//blocksize
 off=struct.unpack_from('<%dI'%(count+1),block)
 out=bytearray()
 for i in range(count):
  t=decomp(block[off[i]:off[i+1]],min(length-len(out),blocksize))
  out+=t
 assert len(out)==length
 return bytes(out)
def packed(t):
 def sector(data):
  c=b'\x02'+zlib.compress(data,8)
  return c if len(c)<len(data) else data
 if len(t)<=blocksize:return sector(t),len(t),0x81000200
 pieces=[sector(t[k:k+blocksize]) for k in range(0,len(t),blocksize)]
 offsets=[4*(len(pieces)+1)]
 for b in pieces:offsets.append(offsets[-1]+len(b))
 return b''.join(map(u,offsets))+b''.join(pieces),len(t),0x80000200


def pack(path,outname,files,changes):
 ar=mpyq.MPQArchive(str(path))
 assert ar.header['sector_size_shift']==5
 assert set(files)<=set(ar.files) and not outname.exists()
 modified=dict(changes)
 fnames=sorted(files|set(modified),key=bytes.upper)
 modified[b'(listfile)']=b''.join(fn+b'\r\n' for fn in fnames)
 fnames.extend([b'(listfile)',b'(attributes)'])
 hsize=1
 while hsize<len(fnames)*2:hsize*=2
 hashes=[b'\xff'*16]*hsize;blocks=bytearray()
 crcs=[];mds=[]
 digestmap={}
 def index(ar):
  return {(h.hash_a,h.hash_b):h.block_table_index for h in ar.hash_table if h.block_table_index<0xfffffffe}
 ht=index(ar)
 def quick(arc,t,fn):
  b=arc.block_table[t[arc._hash(fn,'HASH_A'),arc._hash(fn,'HASH_B')]]
  assert b.flags in (0x81000200,0x80000200,0x84000200), (fn,b.flags)
  arc.file.seek(b.offset);return arc.file.read(b.archived_size),b.size,b.flags
 tmp=outname.with_name(outname.name+'.part')
 with tmp.open('xb') as out:
  out.write(b'\0'*32)
  for i,fn in enumerate(fnames):
   if fn==b'(attributes)':
    modified[fn]=u(100)+u(5)+b''.join(crcs)+b'\0'*4+b''.join(mds)+b'\0'*16
   if fn in modified:
    data=modified[fn];blob,length,flags=packed(data)
   else:
    blob,length,flags=quick(ar,ht,fn)
    data=unpacked(blob,length,flags)
   assert length==len(data)
   crcs.append(u(zlib.crc32(data)));mds.append(hashlib.md5(data).digest())
   digestmap[fn.decode()]=hashlib.sha256(data).hexdigest()
   blocks+=struct.pack('<4I',out.tell(),len(blob),length,flags)
   out.write(blob)
   ix=ar._hash(fn,'TABLE_OFFSET')%hsize
   while hashes[ix]!=b'\xff'*16:ix=(ix+1)%hsize
   hashes[ix]=struct.pack('<4I',ar._hash(fn,'HASH_A'),ar._hash(fn,'HASH_B'),0,i)
  hpos=out.tell();out.write(enc(ar,b''.join(hashes),'hash'))
  bpos=out.tell();out.write(enc(ar,blocks,'block'))
  end=out.tell();out.seek(0)
  out.write(struct.pack('<4sIIHHIIII',b'MPQ\x1a',32,end,0,5,hpos,bpos,hsize,len(fnames)))
 ar.file.close()
 test=mpyq.MPQArchive(str(tmp))
 assert set(test.files)==set(fnames[:-2])
 ht=index(test)
 for fn in fnames:
  assert hashlib.sha256(unpacked(*quick(test,ht,fn))).hexdigest()==digestmap[fn.decode()]
 test.file.close()
 tmp.rename(outname)
 return {n:v for n,v in digestmap.items() if not n.startswith("(")}
