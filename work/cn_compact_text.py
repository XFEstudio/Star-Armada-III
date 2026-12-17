from editor_pack import *
import reduce_locale as r
src_cn=r.SOURCE
assert hashlib.sha256(src_cn.read_bytes()).hexdigest()=='53e800a24b3ff6c52a7c7e5aa10752c1df109394c59b93f54319e5869d629fe2'
ar=mpyq.MPQArchive(str(src_cn))
mod,stats=r._proposal(ar)
ar.file.close()
print(stats)
out=base/'cntext02'
out.mkdir(exist_ok=True)
(out/'text-diff.json').write_text(json.dumps(stats,indent=2),'utf8')
pack(src_cn,out/dst.name,mod)
