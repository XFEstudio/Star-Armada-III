"""Verify the independent compact source, resolved asset list, and engine replay."""
import sync_editor as ed
from pathlib import Path
import json
trim=json.loads(ed.load(ed.EDITOR/'publication-trim.json'))
cn=ed.ROOT/'国服发布源文件'
full=ed.MAP
assert ed.sha(full)==trim['original_sha256']
ed.MAP=cn/full.name
digest=ed.sha(ed.MAP)
assert digest=='eeb12a2da2e2a76743b3b321cb8aa7bf192f38b27319a62b1c47d4199a1087ad'
src=json.loads(ed.load(ed.RECORD))
ver=ed.verify_map(json.loads(ed.load(ed.EDITOR/'pre-editor-checks.json')),digest,locales=('zhCN',))
before=src['entry_sha256']
after=ver['entry_sha256']
duplicate={k for k in before if k.startswith('enUS.SC2Data')}
assert len(duplicate)==2 and all(before[f]==before['zhCN'+f[4:]] for f in duplicate)
assert before.keys()-after.keys()==set(trim['removed'])|duplicate
assert not after.keys()-before.keys()
upg=r'Base.SC2Data\GameData\UpgradeData.xml'
changed=set(k for k in after if after[k]!=before[k])
import reduce_locale as labels
assert changed=={'(listfile)','(attributes)','DocumentHeader','DocumentInfo','ComponentList.SC2Components',upg,labels.BUTTON.decode(),labels.GS.decode()}
import mpyq,re
a=mpyq.MPQArchive(str(full))
b=mpyq.MPQArchive(str(ed.MAP))
old=mpyq.MPQArchive(str(labels.SOURCE))
fields,counts=labels._proposal(old)
assert all(b.read_file(name)==data for name,data in fields.items())
old.file.close()
orig=a.read_file(upg)
updated,n=re.subn(br'(?m)^[ \t]*<ScoreResult value="BuildOrder"\s*/>\r?\n',b'',orig)
assert n==1006 and updated==b.read_file(upg)
assert b'PatchNote' not in b.read_file('DocumentInfo')
a.file.close()
b.file.close()
assert ver['dependency_names']==src['dependency_names']
test=ed.verify_run('cn-compact-text',ver['sha256'])
results=dict(verified_source=ver,gameplay_test=test,asset_trim_before_localization=trim,localization=dict(
 locale='zhCN',label_check=counts,duplicates_removed=sorted(duplicate),changed=sorted(changed),removed_build_order_flags=n,
 effects=updated.count(b'<EffectArray'),score_amounts=updated.count(b'<ScoreAmount')))
(cn/'校验记录.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n','utf8')
print(len(after),ver['bytes'],ver['sha256'],len(trim['removed']),test['tests'][0]['frames'][1120])
