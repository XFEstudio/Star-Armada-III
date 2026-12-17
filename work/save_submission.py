"""Record only this publish job's file sizes and public document metadata, no account data."""
from pathlib import Path
import os,hashlib,json,time
import published_header as h
from probe import cache
source=Path('国服发布源文件')
work=next((Path(os.environ['TEMP'])/'StarCraftIITemp'/'Publish').glob('*/__gamestrings_temp__')).parent
locked=json.loads((source/'锁定包校验.json').read_text('utf8'))
raw=bytes.fromhex(locked['locked_sha256'])
for f in (cache/'TMP').glob('9568A323BD*'):
 if not f.is_file() or f.stat().st_size>300000:continue
 h.x=f.read_bytes()
 if raw not in h.x:continue
 h.i=0
 doc=h.parse()[0]
 if doc[2][8:]!=raw:continue
 assert doc[1].decode()==h.target+'.SC2Map'
 records={}
 for idx,q in enumerate([work/'Strings_zhCN.xml',work/'__gamestrings_temp__'/'GameStrings.txt']):
  resource=doc[4][8][idx]
  assert resource[0]==[b'zhCN',b'\0\0\0*'][idx]
  sha=hashlib.sha256(q.read_bytes()).digest()
  assert resource[1]==[b's2ml\0\0CN'+sha]
  records[q.name]=dict(bytes=q.stat().st_size,sha256=sha.hex())
 assert len(doc[4][8])==2
 report=dict(staging_only=True,region='CN',requested_name=h.target,version='1.0',provisional_id=doc[0][0],
    linked_map=raw.hex(),dependencies=doc[14],localization=records)
 print(report)
 (source/'提交清单核对.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
 break
else:raise RuntimeError('No live upload record')
