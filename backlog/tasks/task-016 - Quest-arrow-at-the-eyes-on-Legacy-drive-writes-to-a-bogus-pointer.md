---
id: TASK-016
title: 'Quest arrow at the eyes on Legacy: drive writes to a bogus pointer'
status: To Do
assignee: []
created_date: '2026-12-14 15:59'
updated_date: '2026-12-14 17:17'
labels:
  - input
dependencies: []
ordinal: 17000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tester, 2026-12-14 Steam Legacy session (16:46-16:52): 'the quest compass arrow is floating in a weird position very close to and right in front of my eyes.'

Measured in that session's log:
- 'ARROW: driving pawn+0xAE4 -> 0x445101BF' -- the configured slot holds an ODD address; no UObject is odd, so on Legacy pawn+0xAE4 is NOT the arrow. This is the known Legacy pawn late-struct shift (WEP candidates +0x998->+0x99C, +0xE34->+0xE44 already proved it; +0xAE4 sits in the shifted region).
- DriveQuestArrow (CameraHook.cpp ~1907) validated only pointer-not-null and +0x1D8 writable -- so it wrote the camera-relative parking spot into 0x445101BF+0x1D8 EVERY FRAME. Memory corruption, plus the real arrow left undriven at the eye (the engine's own placement).
- GOG control: 'ARROW: driving pawn+0xAE4 -> 0x67722860' (aligned) and 'ARROWBASE: arrow+0x0AC -> the pawn' -- the GOG arrow self-identifies: a slot in its first 0x400 bytes points back at the pawn. On Legacy the same probe found NO back-reference, consistent with the wrong object.

Fix in two steps (same cycle as the TASK-012/015 diagnostic build):
1. FAIL-CLOSED guard in DriveQuestArrow: the arrow must be aligned and pawn-owned (the +0xAC signature) or the drive refuses and says so once per pawn. Stops the corruption on Legacy; on GOG the signature holds so nothing changes.
2. ARROWHUNT probe (read-only, once per pawn after a refusal): scan pawn+0x400..0x1000 for the arrow by the same signature -- aligned, pawn back-reference in the first 0x400, +0x1D8 within 250 cm of the camera; weapon and hands excluded. Logs candidates with their pawn offsets; arrowPtrOff is ini-configurable, so the likely fix afterwards is a one-line ini change.

Acceptance criteria:
- [ ] On Legacy the log shows the refusal + hunt candidates instead of a bogus drive, and no write to an odd address.
- [ ] On GOG the arrow still drives (regression check).
- [ ] Next cycle: set ArrowPtrOff from the hunt's winner, arrow parked properly in front of the player.
<!-- SECTION:DESCRIPTION:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
IMPLEMENTED 17:05, in the same deployed diagnostic build (16:59) as TASK-012 cycle 2 / TASK-015 cycle 1 (worktree off 7dd11ae, WIP Bink excluded). DriveQuestArrow now validates the configured slot's pointer ONCE per pointer value (1 s gate against flicker): must be 4-aligned and carry a pawn back-reference in its first 0x400 bytes (the +0x0AC signature ARROWBASE measured on GOG). On refusal: one log line 'ARROW: refusing pawn+0x...' and nothing is written. HuntQuestArrow then scans pawn+0x400..0x1000 once per pawn for the arrow by the same signature (aligned, pawn-owned, +0x1D8 within 250 cm of the camera, hands and gun pointers excluded) and logs every hit with its pawn offset. Read-only hunt; the drive stays refused until ArrowPtrOff is set from the winner, which is an ini-only change. On GOG the signature holds so the arrow keeps driving exactly as before. TESTER NOTE for this cycle: the arrow will still sit at the eyes -- the corruption is stopped, the placement fix lands next cycle once the hunt names the right slot.

COMBINED RUN VERDICT (18:03-18:10): the guard works as designed -- 'ARROW: refusing' logged every second (the 1 s revalidation gate), nothing written, no crash; the memory corruption is confirmed stopped. Two new facts:
1) pawn+0xAE4 on Legacy holds a VALUE THAT CHANGES EVERY SECOND (0x44A1CD7C -> 0x44A1EDF7 -> 0x44A20EAF -> ... increasing ~0x2000/s): it is a counter or ring-buffer cursor, not an object field at all. arrowPtrOff cannot work there.
2) ARROWHUNT found NO candidate in pawn+0x400..0x1000 -- consistent with the tester's new visual report: the arrow is TINY and ATTACHED TO THE ACTIVE HAND (weapon hand or plasmid hand, moves with it). On GOG it was found '22 cm above the gun', i.e. also hand-adjacent -- so on Legacy the arrow most likely hangs off the HANDS actor or the active holdable/ability object, not the pawn.
NEXT CYCLE: extend the hunt to the hands actor and the CurrentHoldable/CurrentAbility objects (fields 0x400..0x1000, back-reference to pawn OR hands, near camera, wider signature: allow backrefs anywhere in the first 0x800 bytes since the arrow object layout may itself be shifted). One diagnostic cycle should name the slot; the fix is then likely ini-only (ArrowPtrOff) or a small base-object change.
<!-- SECTION:NOTES:END -->
