"""Validate the local tests and stage the map."""
from fleet.release import *
import zipfile,shutil
from ballot.validate import run as verify_game
from fleet.hulls import names,roles,tips
label="测试舰投票版"
release=Path(label)
out=folder/'build01'
items={
 'B06':'复仇的幻影护甲研究现同时增加 4 点护甲与 1 级等级标记。已用客户端读取实际增量。',
 'D09':'核查完成。已部署的巨炮平台能从 11/7 补到 12/8。旧召唤形态等没有对应机库及发射武器，保留原装备，不额外赋予战机。',
 'S003':'按现有数据校正 178 条简中说明，覆盖武器能耗、研究增量与动态引用。',
 'S017':'EMP 发射器已修正开关、能耗与状态提示。从基地建造并等待冷却后，敌方机械和机器人受到干扰，友军未误伤，关闭后正常消退。',
 'S006':'队友可接管掉线玩家的舰船和基地，共用其资源，研究及同型重建保留。普通舰在原基地重建，测试舰可输入 -rb 玩家编号。单人模拟接管通过，真人联机待复核。',
 'S008':'三族防御塔在最后有效敌对玩家伤害后 0.1 秒内意外死亡，若原本没有玩家击杀则补记击杀、个人赏金与连杀。已有玩家归属保持不变。'}
def bank(k):
 p=Path.home()/'Documents/StarCraft II/Banks'/('SA3Fleet'+k+'.SC2Bank')
 if not p.exists(): p=folder/k/p.name
 return {x.get('name'):int(x.find('Value').get('int')) for x in ET.parse(p).findall('.//Key') if x.find('Value').get('int') is not None}
def validate():
 info=json.loads((out/'verified.json').read_text('utf8'))
 assert info['sha256']==digest(out/dst) and info['demo']==digest(out/'fixtures/32zh'/dst)
 assert digest(parent)==info['base']==sha
 assert verify_game("main",1120,'fleet-ui-01-')['resources']==[1320,678]
 assert verify_game("32zh",5120,'fleet-ui-01-')['resources']==[999999,999999]
 cases=json.loads((folder/'Matrix1/roster.json').read_text("utf8"))
 assert len(cases)==15 and all(x['ok'] and x['id']==f'F{n:02d}' and x['unit']==registry.FLEET[n-1][0] and x['proof']['afterHP']-x['proof']['beforeHP']==x['expectedDelta'] and x['proof']['choice']==n for n,x in enumerate(cases,1))
 denied=bank('Denied')
 assert denied['unlock']==denied['choice']==0 and not denied.get('ordered') and denied['after']==5
 aura=bank('AuraA')
 assert (aura['shield'],aura['energy'],aura['spore'],aura['acid'],aura['pre']-aura['post'],aura['far'],aura['rebuilt'],aura['end'])==(30,12,60,90,300,0,1,3)
 for k in ['LeaveA','LeaveBC']:
  leave=bank(k)
  assert all(leave[t]==1 for t in ['controlled','spending','walletAvailable','secondDeparture','observerDenied','oneWay','enemyDenied','incomeOnce','researchLevelDelta','rebuilt','livesUsed','sameOwner','done'])
  assert leave['maxLifeDelta']==leave['rebuiltLifeDelta']==100
 tow=bank('TowerB')
 assert all(tow[k+'resolved']==1 and tow[k+'preserve']==2 for k in ['Recent','Direct','Beam','Void','Same'])
 assert all(tow[k+'resolved']==16 for k in ['Late','Other','Never'])
 assert tow['RecentoreDelta']==tow['RecentgasDelta']==3000 and tow['RecentcustomDelta']==1
 emp=bank('EmpLive')
 assert emp['on']==emp['builtOrder']==emp['moduleReady']==1 and emp['impM'] and emp['impR'] and not emp.get('forced')
 assert emp['after']==emp['off']==emp['impF']==emp['before']==0 and emp['energy']<emp['energy0']
 launch=bank('LaunchA')
 assert launch['enabled']==launch['attack']==1 and launch['stock']==launch['end']==18 and launch['hp']==0
 assert verify_game('LaunchA',1088,'fleet-')['last']==1088
 return info,cases
def stage():
 info,cases=validate()
 assert not release.exists() and not release.with_suffix('.zip').exists()
 table='\n'.join('| '+x['id']+' | '+name+' | '+role+' | +'+str(x['expectedDelta'])+' | '+tip+' |' for x,name,role,tip in zip(cases,names,roles,tips))
 notes='\n'.join('- **'+k+'**　'+v for k,v in items.items())
 doc=f"""# 星系舰队III纯净版 · 测试舰投票版

大厅更新请选本目录的「星系舰队III纯净版.SC2Map」。本次只在本地生成，没有上传。单人沙盒副本单独存放，压缩包不含该副本。

## 本局试舰

开局投票持续约 19 秒，参与游戏的在线真人全部表态可提前结束。启用票须超过在场真人一半，平票、无人投票或未过半均使用常规舰池。观战者、电脑及已经离开的玩家不计入人数。聊天指令为 -tf yes 和 -tf no。只有本局开启时，未选舰玩家可以点右上的「测试舰库」，或输入 -tf 查看。

选舰后先阅读功能说明，再按「建造」。消耗 1 命，耗时 10 秒。建成后锁定原舰型，阵亡后仍可在命数和基地队列允许时重建。启用同队禁重时遵守队内限制。普通舰、随机分队、自由车队、五种模式和战绩存档沿用之前版本。

15 艘测试舰均不自动进入默认池。只有维护者明确同意后，才会在后续版本将指定舰船纳入默认舰池。

## 本轮处理

{notes}

S006 的共享使用原船主同一个账户。离线原船主后续实际收到的收入和当前余额均可由队友支用，不复制资源。若 2 号玩家离线，其队友可发 -rb 2 重建原有测试舰。正常舰从原船主的基地重建。

## 试舰一览

每艘都在独立本地对局走过开票、造舰、登记和生命研究，且已拦截重复及换舰。生命栏是单次研究实测增加值。部分原始设计缺失，补入的试验数值和装备仍需多人平衡测试。

| 编号 | 舰名 | 定位 | 生命 | 说明 |
|---|---|---|---:|---|
{table}

## 验证范围

- 正式成品在本地普通模式运行至第 1120 帧，单人沙盒副本运行至第 5120 帧。分队模拟覆盖 24,832 项及 24 项回退，战绩检查覆盖 12 个查看者和 12 个玩家。
- 独立离线测试副本用脚本构造场景并读取引擎结果。F01 友军恢复为 30 护盾和 12 能量，F07 近距感染造成 60 点伤害，F10 酸蚀为 90、阵亡爆炸为 300。F10 重建再扣 1 命。混乱航母实测发射狮鹫战机，目标被击毁后机库恢复至 18 架。
- 普通战列巡洋舰与测试舰混乱航母的掉线接管模拟均保留研究增加的 100 点生命。防御塔在同帧及 0.0625 秒补判，0.125 秒不补判。测试用真实伤害及后续强制死亡构造来源丢失。
- 原 EMP 也能对有效目标产生干扰。修正关闭按钮、状态显示、错误的单次冲击波描述和能耗。实测由原造舰基地建造，等待 180 秒后启用。24 次采样中机械及机器人各 16 次有干扰，友军为零，关闭后消退。命中概率仍按原设定，采样次数不等于触发次数。
- 专项测试脚本不在成品内。尚未验证多人真人断线、核弹实战、全部技能组合、长期平衡和国服发布。游戏内按钮已检查画面，测试通过聊天与脚本进入相同处理函数。
- 地图含 {info['entries']} 个归档条目，简体中文表 {info['chinese']:,} 字节。正式地图 SHA-256 为 {info['sha256']}。
"""
 release.mkdir()
 demo=release/'仅供离线试玩'
 demo.mkdir()
 shutil.copyfile(out/dst,release/dst)
 trial=demo/'星系舰队III纯净版（单人沙盒试玩）.SC2Map'
 shutil.copyfile(out/'fixtures/32zh'/dst,trial)
 assert digest(release/dst)==info['sha256'] and digest(trial)==info['demo']
 (release/'更新说明.md').write_text(doc,'utf8')
 with zipfile.ZipFile(release.with_suffix('.zip'),'x',compression=zipfile.ZIP_STORED)as z:
  for x in [release/dst,release/'更新说明.md']:z.write(x,x.name)
 with zipfile.ZipFile(release.with_suffix('.zip'))as z:
  assert z.testzip() is None and hashlib.sha256(z.read(dst.name)).hexdigest()==info['sha256']
 print('verified',release,info['sha256'])
if __name__=='__main__':
 {'check':validate,'stage':stage}[sys.argv[1]]()
