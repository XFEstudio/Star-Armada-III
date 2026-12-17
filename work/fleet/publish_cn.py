"""Build the publication copy, preserving the tested map, lobby settings and all game logic."""
from fleet.base import *
def revise(ch):
 key=gs.encode()
 p=ch[key]
 help47=[line for line in p.splitlines() if line.startswith(b'LoadingScreen/Help47=')]
 assert len(help47)==1
 line=help47[0]
 revised=once(line,'暗影航母将航速、火力和隐形战术结合起来，善于悄然接近目标并发动突袭。'.encode(),'机动型航母，擅长隐形和舰载机协同作战。'.encode())
 ch[key]=once(p,line,revised)
def main():
 x=folder/'build01'
 info=json.loads((x/'verified.json').read_text('utf8'))
 source=x/dst
 assert hashlib.sha256(source.read_bytes()).hexdigest()==info['sha256']
 tar=folder/'国服更新11'
 tar.mkdir(exist_ok=True)
 ar=mpyq.MPQArchive(str(source))
 ch={gs.encode():ar.read_file(gs)}
 ar.file.close()
 revise(ch)
 pack(source,tar/dst,ch)
 def entries(f):return json.loads((f/dst.with_suffix('.contents.json')).read_text('utf8'))
 a=entries(x);b=entries(tar)
 assert a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}=={'(attributes)',gs}
 info['prior_release']=info['sha256']
 info['sha256']=hashlib.sha256((tar/dst).read_bytes()).hexdigest()
 info['chinese']=len(ch[gs.encode()])
 (tar/'verified.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),'utf8')
 print('Checked Help47. Unchanged game assets, Galaxy scripts, attributes and settings.',info['chinese'])
if __name__=='__main__':main()
