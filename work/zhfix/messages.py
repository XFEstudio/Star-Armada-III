def apply_script(sc):
    # The original dialog title sits behind the opaque full-panel artwork.
    # Add the heading above that artwork, outside all three clickable regions.
    old=b'RtlSplay(DefaultCameraSpeed.IlI1III1,l1ll11111("Param/Value/608B16CA"));l111I1l1(I1l1IIlI(),IoSetCompletionRoutine(),true);'
    new=b'''l111I1l1(I1l1IIlI(),IoSetCompletionRoutine(),true);
libNtve_gf_CreateDialogItemLabel(DefaultCameraSpeed.IlI1III1,530,42,c_anchorTop,0,29,StringExternal("Param/Value/608B16CA"),Color(100,100,100),false,2);
libNtve_gf_SetDialogItemStyle(DialogControlLastCreated(),"HighScoreHeading",PlayerGroupAll());
'''
    assert sc.count(old)==1 and sc.count(b'"SubtitlePanel"')==4
    return sc.replace(old,new).replace(b'"SubtitlePanel"',b'"HighScoreLine"')

def apply(t):
    p='Param/Value/'
    items={
      '608B16CA':'为本队的基地种族投票',
      '93B987E6':'<s val="Small">允许重复</s>',
      '4645990C':'<s val="Small">禁止重复</s>',
      '6761A39D':'欢迎来到星系舰队III纯净版！按 <c val="80FFFF">F12</c> 查看教程。<n/>点击种族图标投票。上方按钮决定是否允许重复选择同一种舰船。<n/>单人沙盒中，发送 <c val="80FFFF">sandbox</c>，等待约 5 秒，看到提示后再建造指挥模块。',
      '3676FEA6':'<n/>队伍 1 当前积分 / 获胜目标',
      '2D397341':'<n/>队伍 2 当前积分 / 获胜目标',
      '820700DF':'<n/>队伍 1 击杀进度',
      'B1A30534':'<n/>队伍 2 击杀进度',
      '1D5811DB':' / ','4E6625B1':' / ','AF216138':' / ','C29BC4F6':' / ',
      '6E6028D8':'队伍 ','B703812F':'队伍 ',
      'CE543F97':' 获胜！<n/>率先完成击杀目标。',
      '6DAF3776':' 获胜！<n/>统治模式积分结算。',
      '3843A091':'防守方已失去所有据点。<n/><c val="57E800">进攻方获胜！</c>',
      'B37EA18A':'防守方守住了主基地。<n/><c val="57E800">防守方获胜！</c>',
      '9F11B36C':'防守方的主基地已被摧毁。<n/><c val="57E800">进攻方获胜！</c>',
      '7D76092E':'两队人数不均，请返回大厅重新分队。',
      '8DF1BBC8':'两队人数不均，请返回大厅重新分队。',
      '7CA40774':'实际对战时间　',
      '3D30128E':'30 秒内平均伤害　',
      'A525B3A3':'伤害来源玩家　','FCCC0C18':'　所属玩家　',
      '1FA988A4':'计分','5D3E02BD':'日志','1E40A8FA':'排行','E092F169':'界面',
      'B3F1F510':'显示或隐藏计分板','3A25D1BB':'查看战斗日志',
      '29E81FD6':'显示或隐藏排行榜','8F10F64A':'显示或隐藏游戏界面',
      'A24E8BFB':'已移交基地控制权　','F76735D7':'正在移交基地控制权。',
      '59C8E099':'阵亡单位　','91AF720C':'击杀单位　','8CB0A1DC':'击杀玩家　','40088CE5':'阵亡单位所属玩家　',
    }
    for winner,ids in [(1,'2848C00F 6C0EC3E1 A950EF09 AF71A17F'),(2,'5CE33E9A 78E37987 979A6445 9A501916')]:
        for key in ids.split():
            items[key]=f'队伍 {3-winner} 已失守。<n/><c val="57E800">队伍 {winner} 获胜！</c>'
    for k,v in items.items():t[p+k]=v
    t[p+'86AD4091']=t[p+'86AD4091'].replace('GLOBAL TIME SLOW DETECTED','全局时间减速已生效')
    t[p+'54C45C1C']=t[p+'54C45C1C'].replace('GLOBAL TIME SLOW ENDED','全局时间减速已结束')
    t.update({
      'DOCSTR_InitializingCP':'<c val="80FFFF">沙盒已就绪</c><n/>请建造指挥模块。发送 coolup 关闭冷却加速，发送 cool 重新开启。',
      'DOCSTR_Timewarpcodeenable':'已开启技能冷却加速。',
      'DOCSTR_deacttimewarp':'已关闭技能冷却加速。',
      'DOCSTR_Initializing':'正在初始化地图（25 秒）',
      'DOCSTR_build1sec':'<c val="FFFF00">测试设置已生效<n/>建造时间为 1 秒，舰船锁定已关闭，技能冷却已加速。</c>',
      'DOCSTR_RandomUnitCreation':'选船时间已到，已随机分配舰船。',
      'DOCSTR_RandomUnitCreationWarning':'到 3 分 30 秒时，尚未选船或已取消建造的玩家将随机获得舰船。',
      'Debug_BountyFail':'未找到匹配的悬赏。','Debug_BountyHeavy':'重型单位悬赏','Debug_BountyArtillery':'炮击单位悬赏',
      'Debug_BountyBomber':'轰炸单位悬赏','Debug_BountyBomberZ':'异虫轰炸单位悬赏','Debug_BountyBaseTower':'基地防御塔悬赏',
    })
