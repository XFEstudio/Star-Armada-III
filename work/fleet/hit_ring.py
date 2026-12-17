"""Keep the 1.2 damage history in its existing 31 slots without copying it."""

from hashlib import sha256
from pathlib import Path
from random import Random


_ARRAY = b"KeSystemTime.IlII1lI"
_RECORD = b"void SA3_RecordHit(int victim, int source, fixed amount) {"
_TIMER = b"bool\nI11ll1I(bool\n"
_REGISTER = b"void\nlll1IIl1l(){"
# Fixed 31 x 16 x 16, max age 30. Refuse to overwrite a modified timer.
_SHIFT_SHA = "1a6c1783419114a92b51f8b4834e6a3b24b6d0fa254ce6294583b4a0e308bec4"
_HEAD = b"""// Age zero is the current two-second interval. Readers visit newest first.
int SA3_HitHead = 0;
int SA3_HitSlot(int age) {
    int slot = SA3_HitHead + age;
    if (slot >= 31) { slot -= 31; }
    return slot;
}

"""
_ROTATE = b"""bool
I11ll1I(bool check, bool run) {
    int victim;
    int source;
    if (!run) { return true; }
    // Reuse only the oldest interval. Keep the original timer and slot bounds.
    if (SA3_HitHead == 0) { SA3_HitHead = 30; }
    else { SA3_HitHead -= 1; }
    for (victim=1; victim<=15; victim+=1) {
        for (source=1; source<=15; source+=1) {
            KeSystemTime.IlII1lI[SA3_HitHead][victim][source] = 0.0;
        }
    }
    return true;
}
"""


def apply(raw: bytes) -> bytes:
    """Change storage order only. All awards and displays keep their age order."""
    if b"SA3_HitHead" in raw or b"SA3_HitSlot" in raw:
        raise ValueError("Damage ring already installed")
    first = raw.index(_TIMER)
    last = raw.index(_REGISTER, first)
    if sha256(raw[first:last]).hexdigest() != _SHIFT_SHA:
        raise ValueError("Unexpected damage history timer")
    if raw.count(_ARRAY) != 11 or raw.count(b"KeSystemTime.IlIIlII=") != 1:
        raise ValueError("Unexpected damage history access")
    raw = raw[:first] + _ROTATE + raw[last:]
    # SA3_ClearHits already clears every physical slot of a victim. Keep it.
    changes = (
        (_RECORD, _HEAD + _RECORD, 1),
        (_ARRAY + b"[0][victim][source] += amount;",
         _ARRAY + b"[SA3_HitHead][victim][source] += amount;", 1),
        (_ARRAY + b"[IlI11ll1][llI11lII][l1l1I1ll]",
         _ARRAY + b"[SA3_HitSlot(IlI11ll1)][llI11lII][l1l1I1ll]", 4),
        (_ARRAY + b"[IlI11ll1][ll1lI11l1][llll1lI11]",
         _ARRAY + b"[SA3_HitSlot(IlI11ll1)][ll1lI11l1][llll1lI11]", 2),
    )
    for before, after, count in changes:
        if raw.count(before) != count:
            raise ValueError(f"Damage history expected {count} occurrences of {before!r}")
        raw = raw.replace(before, after)
    if raw.count(_ARRAY + b"[tick][victim][source]=0.0;") != 1:
        raise ValueError("Unexpected damage history reset")
    return raw


def self_test() -> None:
    """Compare every cell in age order with the previous shift after each step."""
    rng = Random(310215)
    old = [[0] * 256 for _ in range(31)]
    ring = [[0] * 256 for _ in range(31)]
    head = 0

    def compare():
        for age, expected in enumerate(old):
            slot = head + age
            if slot >= 31:
                slot -= 31
            assert ring[slot] == expected, (head, age, slot)

    def advance():
        nonlocal head
        old.pop()
        old.insert(0, [0] * 256)
        head = 30 if head == 0 else head - 1
        for victim in range(1, 16):
            for source in range(1, 16):
                ring[head][16 * victim + source] = 0
        compare()

    # Isolated hit: present through age 30, gone exactly at age 31.
    old[0][18] = ring[head][18] = 123
    for age in range(31):
        assert old[age][18] == 123
        compare()
        advance()
    assert all(row[18] == 0 for row in old)

    hits = clears = 0
    for _ in range(31 * 8):
        for _ in range(rng.randrange(160)):
            victim, source = rng.randint(1, 14), rng.randint(1, 14)
            if victim != source:
                cell = 16 * victim + source
                # Integer fixed-point quanta, no floating point rounding.
                amount = rng.randint(1, 409600)
                old[0][cell] += amount
                ring[head][cell] += amount
                hits += 1
        compare()
        if rng.randrange(3) == 0:
            start = 16 * rng.randint(1, 14) + 1
            for row in old + ring:
                row[start:start + 14] = [0] * 14
            clears += 1
            compare()
        advance()
    print(f"Age-order equivalence OK: {hits} hits, {clears} clears, 279 rotations")


if __name__ == "__main__":
    self_test()
    source = Path(__file__).parent / "国服更新12E" / "SA3Pure.galaxy"
    if source.is_file():
        patched = apply(source.read_bytes())
        assert patched.count(b"SA3_HitSlot(IlI11ll1)") == 6
        assert patched.count(b"SA3_HitHead][victim][source]") == 2
        print("1.2 source patched in memory, six readers and two writes verified")
