"""Read-only LC4 timing evidence for the original CN archive and pure 1.2.

Run from the repository root. Check fixed offsets in the LC4 map-init block
only. No Galaxy execution, online access, files written, or code export.
"""
from hashlib import sha256
from pathlib import Path
import json
import re
import struct
import sys


def _timing_block():
    from inspect_map import L, find, keys, unpack

    if sha256(find(keys[15]).read_bytes()).hexdigest() != '8aa8e1d9cbcd0591e155de78160d8d2f4aa6b54800d559042eab472edd980f77':
        raise ValueError('Unexpected original CN map')
    # 21502 points to the one LC4 entry at 28124. The final 29 chunks
    # (21063-64) contain the tail of the previous block and this entry.
    ends = [0] + [n ^ 3186981 for n in unpack(L[718:733])]
    start = ends[3514] + 5 * (28124 - 28096)
    stop = ends[3543]
    assert stop - start == 1825 * 5
    chunks = bytearray()
    for line in range(start // 1024, (stop + 1023) // 1024):
        part = list(unpack([L[103 + line]]))
        chunks.extend(struct.pack('<256i', *part))
    octets = bytes((x ^ 112) >> 1 for x in chunks[start % 1024:start % 1024 + stop - start])
    values = []
    for i in range(1825):
        n = sum(x << (7 * j) for j, x in enumerate(octets[i * 5:i * 5 + 5]))
        n ^= 1435674046 ^ ((28124 + i) * 121168437)
        values.append((n + 2**31) % 2**32 - 2**31)
    assert sha256(struct.pack('<1825i', *values)).hexdigest() == 'e8539a05dc2ad764e05554198737cecfdb8a6a6c534b594db169fa56c25f489e'
    return values


def _loop(v, pos, default_at, condition):
    """Check selected expressions only, all positions relative to the loop."""
    def check(offset, *expected):
        assert v[pos + offset:pos + offset + len(expected)] == list(expected), (pos, offset)

    # Write the reference to the second edit box only once, then read
    # LC4ClockOverride and wait before each player scan, including the first.
    check(-14, 108,151,153,3,98,108,116,158,955,34,158,295,158,1021)
    check(4, 65,1,153,3,99,158,472,121,0,9)
    check(14, 39,0,9,65)
    check(19, 53,1,pos+30,39,0,9,65)
    check(40, 153,1,12,108,23,158,196)
    check(47, 39,0,13,65)
    check(52, 4,121,0,13,39,0,13,39,0,12)
    check(63, 121,0,14)
    check(98, 158,868,158,594,158,625)
    check(107, 158,141,158,614,108,185,74)
    check(118, 108,116,108,100,158,141,158,444)
    # delay = sequence - min(edit box sample, text-change event sample).
    check(154, 39,0,2,158,141,158,681,158,639,121,0,2,108,214,39,0,2,71,121,0,9)
    # Protection enabled, threshold comparison and player group membership.
    check(195, 108,148,1,pos+207,39,0,9,108,204)
    check(211, 108,206,158,141,158,552)
    check(224, 39,0,9,108,80,53)
    check(424, 39,0,7,3,1,pos+434,158,178,38,pos+436,158,413)
    # A single conditional write of the new serial. Whether the engine
    # delivers an event is a separate question, not measured here.
    check(436, 108,214,65)
    check(440, 4,72,214,39,0,14,1,pos+463,108,116,108,214,158,955,158,295,158,1021)
    check(460, 121,0,13,38,pos)
    cmp = {53: '>=', 77: '<=', 140: '<'}
    return {
        'condition': condition,
        'interval_default': v[default_at + 1],
        'override': f'{v[pos+18]} <= override {cmp[v[pos+27]]} {v[pos+26]}',
        'counter_delta': v[pos+51], 'write_if_counter': cmp[v[pos+62]] + ' interval',
        'counter_reset_after_write': v[pos+459], 'serial_delta': v[pos+439],
        'protect_if_delay': cmp[v[pos+204]] + ' threshold',
        'pause_flag_before_players': v[pos+82], 'pause_flag_on_protection': v[pos+322],
    }


def evidence():
    v = _timing_block()
    assert v[:10] == [65,23,68,158,816,65,8388608,19,1,611]
    assert v[611:621] == [65,20,68,158,816,65,1048576,19,1,1222]
    pure = Path('work/fleet/国服更新12E/SA3Pure.galaxy').read_text(encoding='utf8')
    assert 'LC4' not in pure
    for name in ('l1IIll1I', 'ExReleaseFastMutex', 'l1l1llllI', 'IoSetCompletionRoutineEx'):
        assert not re.search(r'\b' + name + r'\(', pure)
    return {
        'static_only': True,
        'source_lines': [20843, 20849, 20850, 20852, 20858, 20876, 21032, 21037, 21502, 26270],
        'first_and_repeated_wait_game_seconds': 0.0625,
        'scans_active_humans_after_each_wait': True,
        'pure_1_2_lc4_removed': True,
        'actual_branch_and_event_rate': 'not measured',
        'branches': [_loop(v, 140, 10, 'Pow2I(23)==8388608'),
                     _loop(v, 751, 621, 'else if Pow2I(20)==1048576'),
                     _loop(v, 1352, 1222, 'else')],
    }


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    sys.path[:0] = ['work', '.deps']
    print(json.dumps(evidence(), ensure_ascii=False, indent=2))
