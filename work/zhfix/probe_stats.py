"""Local SC2 API-only integration tests, isolated BankList and test name."""
def inject(changes,ar,tag):
    local=('LocalZhTest'+tag).encode()
    fn=b'SA3Pure.galaxy'
    bname=b'BankList.xml'
    changes[bname]=ar.read_file(bname).replace(b'SA3FairLocal',local)
    data=changes[fn].replace(b'SA3FairLocal',local)
    # Model a rated match for this slot single-handedly without opening a public lobby.
    data=data.replace(b'humans >= 2 &&',b'humans >= 1 &&')
    probe=b'''
bool SA3_StatsTest(bool tc, bool ra) {
    int team = l1I1I1lI1(1);
    int games = InputManager[1].II11I11l;
    int points = sa3Rating[1];
    text result;
    if (!ra) { return true; }
    ll11lI1();
    DialogSetVisible(MmTotalSystemPtePages[1],PlayerGroupSingle(1),true);
    if (!sa3StatsValid[1]) {
        UIDisplayMessage(PlayerGroupAll(),c_messageAreaSubtitle,StringToText("BANK UNAVAILABLE"));
        return false;
    }
    result=StringToText("Read ") + IntToText(games) + StringToText(" / ") + IntToText(points) + StringToText("  team ") + IntToText(team);
    UIDisplayMessage(PlayerGroupAll(),c_messageAreaSubtitle,result);
    PlayerModifyPropertyInt(1,c_playerPropSuppliesMade,c_playerPropOperSetTo,10+games);
    Wait(10.0,c_timeGame);
    DefaultParticleGravity[1].musicLoop=3;
    DefaultParticleGravity[1].powerState=1;
    if (games == 1) { SA3_FinishStats(team,true); }
    else { SA3_FinishStats(3-team,true); }
    SA3_FinishStats(team,true);
    UIDisplayMessage(PlayerGroupAll(),c_messageAreaSubtitle,StringToText("Updated ") + SA3_WinLoss(1) + StringToText("   score ") + SA3_StatText(1,true));
    if (games == InputManager[1].II11I11l && sa3StatsDone && sa3Rating[1] == BankValueGetAsInt(InputManager[1].l1lIlIlI,"Player","Rating")) {
        if (games==1 && points==2500 && sa3Rating[1]==2508 && InputManager[1].powerIrp==1) { PlayerModifyPropertyInt(1,c_playerPropSuppliesMade,c_playerPropOperSetTo,81); }
        if (games==2 && points==2508 && sa3Rating[1]==2507 && InputManager[1].powerIrp==1 && InputManager[1].l11III1==1) { PlayerModifyPropertyInt(1,c_playerPropSuppliesMade,c_playerPropOperSetTo,82); }
    }
    return true;
}
'''
    a=data.index(b'void SA3_Initialize(){')
    changes[fn]=data[:a]+probe+data[a:].replace(b'll11l1III(); IllIlll1();',b'll11l1III(); IllIlll1(); TriggerAddEventTimeElapsed(TriggerCreate("SA3_StatsTest"),33.0,c_timeGame);')
