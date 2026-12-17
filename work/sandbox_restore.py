"""Restore the four solo sandbox commands in the cleaned Galaxy source.

restore() accepts work/local.galaxy bytes, before or after the editor entry
point rename. It returns bytes only. Running this module checks the patch in
memory and never opens an editor, launches a client, or writes a file.
"""
from pathlib import Path


_DECLARATION = b"bool sa3SoloStart=false;"
_CENSUS = b"sa3SoloStart=(PlayerGroupCount(AsymmetricKeyAlgorithm.lllI1ll)==1);"
_REGISTER = b"SA3_RegisterSoloSandbox();"
_GALAXY = br'''
// SA3 solo sandbox. Original map lines 20131-20135. No debug dispatcher.
int sa3SandboxPilot = 0;
int sa3SandboxStage = 0;
bool sa3SandboxChecked = false;
bool[7] sa3SandboxPrevious;
trigger sa3SandboxCommands;
trigger sa3SandboxJoin;

bool SA3_SandboxTarget(int slot) {
    // The original test rig uses NPC 14 and the normally empty slot 7.
    if (slot != 7 && slot != 14) { return false; }
    if (PlayerType(slot) == c_playerTypeUser) { return false; }
    return PlayerType(slot) == c_playerTypeComputer || PlayerStatus(slot) == c_playerStatusUnused;
}

bool SA3_SandboxAllowed(int p) {
    int i;
    if (!sa3SoloStart || MmLowCommitThreshold.l11ll1l != l11II11I1) { return false; }
    if (p < 1 || p > 12 || p != sa3SandboxPilot) { return false; }
    if (PlayerType(p) != c_playerTypeUser || PlayerStatus(p) != c_playerStatusActive) { return false; }
    for (i = 1; i < c_maxPlayers; i += 1) {
        if (i != p && PlayerType(i) == c_playerTypeUser && PlayerStatus(i) != c_playerStatusUnused) {
            return false;
        }
    }
    return SA3_SandboxTarget(14) && (p == 7 || SA3_SandboxTarget(7));
}

void SA3_SandboxGrant(int index, int source, int kind, int target, bool enable) {
    if (enable) {
        sa3SandboxPrevious[index] = PlayerGetAlliance(source, kind, target);
        PlayerSetAlliance(source, kind, target, true);
    } else {
        PlayerSetAlliance(source, kind, target, sa3SandboxPrevious[index]);
    }
}

void SA3_SandboxControl(int p, bool enable) {
    SA3_SandboxGrant(0, 14, c_allianceIdControl, p, enable);
    SA3_SandboxGrant(1, 14, c_allianceIdSpend, p, enable);
    SA3_SandboxGrant(2, p, c_allianceIdSpend, 14, enable);
    SA3_SandboxGrant(3, 14, c_allianceIdVision, p, enable);
    if (p != 7) {
        SA3_SandboxGrant(4, 7, c_allianceIdControl, p, enable);
        SA3_SandboxGrant(5, 7, c_allianceIdSpend, p, enable);
        SA3_SandboxGrant(6, 7, c_allianceIdVision, p, enable);
    }
}

bool SA3_SandboxJoined(bool testConds, bool runActions) {
    int entrant = EventPlayer();
    if (!runActions) { return true; }
    if (entrant == sa3SandboxPilot || PlayerType(entrant) != c_playerTypeUser) { return false; }
    // Another human joining permanently closes this session, even if they leave.
    if (sa3SandboxStage == 2) { SA3_SandboxControl(sa3SandboxPilot, false); }
    sa3SandboxPilot = 0;
    TriggerEnable(sa3SandboxCommands, false);
    TriggerEnable(sa3SandboxJoin, false);
    return true;
}

void SA3_SandboxWarp(int p, bool on) {
    int level = TechTreeUpgradeCount(p, "TestCodeEnableTimeWarp", c_techCountCompleteOnly);
    if (on && level == 0) { l111llIll(p, "TestCodeEnableTimeWarp", 1); }
    if (!on && level > 0) { l111llIll(p, "TestCodeEnableTimeWarp", -1); }
}

bool SA3_SandboxCommand(bool testConds, bool runActions) {
    int p = EventPlayer();
    string command = EventChatMessage(false);
    unit selected;
    int owner;
    if (!SA3_SandboxAllowed(p)) { return false; }
    if (!runActions) { return true; }
    if (command == "sandbox") {
        if (sa3SandboxStage != 0) { return false; }
        sa3SandboxStage = 1;
        if (p != 7) { l111llIll(7, "ACTIVEPLAYER", 1); }
        SA3_SandboxWarp(p, true);
        Wait(5.0, c_timeGame);
        if (!SA3_SandboxAllowed(p)) { return false; }
        SA3_SandboxWarp(14, true);
        SA3_SandboxControl(p, true);
        l111llIll(14, "ACTIVEPLAYER", 1);
        l111llIll(14, "TEAMCOMMANDER", 1);
        l111llIll(14, "LockDisableTestCodeEnable", 1);
        l111llIll(p, "LockDisableTestCodeEnable", 1);
        sa3SandboxStage = 2;
        UIDisplayMessage(PlayerGroupSingle(p), c_messageAreaSubtitle, StringExternal("DOCSTR_InitializingCP"));
        return true;
    }
    if (sa3SandboxStage != 2) { return false; }
    if (command == "cd") {
        UnitGroupLoopBegin(UnitGroupSelected(p));
        for (; !UnitGroupLoopDone(); UnitGroupLoopStep()) {
            selected = UnitGroupLoopCurrent();
            if (selected != null) {
                owner = UnitGetOwner(selected);
                if (owner == p || (SA3_SandboxTarget(owner) && PlayerGetAlliance(owner, c_allianceIdControl, p))) {
                    UnitClearCooldowns(selected, false);
                }
            }
        }
        UnitGroupLoopEnd();
        return true;
    }
    if (command == "cool" || command == "coolup") {
        SA3_SandboxWarp(p, command == "cool");
        SA3_SandboxWarp(14, command == "cool");
        if (command == "cool") {
            UIDisplayMessage(PlayerGroupSingle(p), c_messageAreaSubtitle, StringExternal("DOCSTR_Timewarpcodeenable"));
        } else {
            UIDisplayMessage(PlayerGroupSingle(p), c_messageAreaSubtitle, StringExternal("DOCSTR_deacttimewarp"));
        }
        return true;
    }
    return false;
}

void SA3_RegisterSoloSandbox() {
    int p;
    if (sa3SandboxChecked) { return; }
    sa3SandboxChecked = true;
    if (!sa3SoloStart || MmLowCommitThreshold.l11ll1l != l11II11I1) { return; }
    for (p = 1; p <= 12; p += 1) {
        if (PlayerGroupHasPlayer(AsymmetricKeyAlgorithm.lllI1ll, p)) {
            sa3SandboxPilot = p;
            if (!SA3_SandboxAllowed(p)) { sa3SandboxPilot = 0; return; }
            sa3SandboxCommands = TriggerCreate("SA3_SandboxCommand");
            TriggerAddEventChatMessage(sa3SandboxCommands, p, "sandbox", true);
            TriggerAddEventChatMessage(sa3SandboxCommands, p, "cd", true);
            TriggerAddEventChatMessage(sa3SandboxCommands, p, "cool", true);
            TriggerAddEventChatMessage(sa3SandboxCommands, p, "coolup", true);
            sa3SandboxJoin = TriggerCreate("SA3_SandboxJoined");
            TriggerAddEventPlayerJoin(sa3SandboxJoin, c_playerAny);
            return;
        }
    }
}
'''


def restore(script: bytes) -> bytes:
    """Insert the isolated sandbox handler once, preserving all other bytes."""
    if not isinstance(script, bytes):
        raise TypeError("restore expects a byte string")
    if script.count(_DECLARATION) != 1 or script.count(_CENSUS) != 1:
        raise ValueError("Expected the cleaned map's single opening player census")
    if script.index(_DECLARATION) >= script.index(_CENSUS):
        raise ValueError("Unexpected opening code order")
    if _DECLARATION + _GALAXY in script and _CENSUS + _REGISTER in script:
        return script
    if any(marker in script for marker in (b"SA3_Sandbox", b"sa3Sandbox", _REGISTER,
                                          b'"sandbox"', b'"ll1I11lIl"', b'"II11llI"')):
        raise ValueError("Existing sandbox or debug handler requires review")
    output = script.replace(_DECLARATION, _DECLARATION + _GALAXY, 1)
    return output.replace(_CENSUS, _CENSUS + _REGISTER, 1)


if __name__ == "__main__":
    source = Path(__file__).with_name("local.galaxy").read_bytes()
    result = restore(source)
    assert restore(result) == result
    assert result.replace(_GALAXY, b"", 1).replace(_CENSUS + _REGISTER, _CENSUS, 1) == source
    assert _GALAXY.count(b"TriggerAddEventChatMessage(") == 4
    assert _GALAXY.count(b"TriggerCreate(") == 2
    print("Solo sandbox patch verified in memory.", len(result) - len(source), "additional bytes")
