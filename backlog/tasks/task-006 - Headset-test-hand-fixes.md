---
id: TASK-006
title: Headset test hand fixes
status: Done
assignee: []
created_date: '2026-12-14 09:28'
updated_date: '2026-12-14 09:29'
labels:
  - hand-bugs
dependencies: []
ordinal: 6000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tester switches weapons and plasmids often, and goes through at least one level change and one save load.

Item context (Hand bugs): two hand defects fixed in code - the right hand vanishing after a weapon switch (settle timer underflow) and static sleeves for seconds after every level change or save load (stale camera reference and never-reset first try in the hand probe). Evidence lines: 'pose settled after 4294967295 ms' (should never appear again), 'RE-LOCK (camera jump' right after a level change (should never appear), time from 'pawn changed' to 'ARMHIDE: skeleton locked' (was 3.7 to 4.7 s on later loads, 0.17 s on the first).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 No invisible right hand after switches
- [ ] #2 No 'settled after 4294967295' in log
- [ ] #3 pawn changed to skeleton locked under 0.5 s on every load
<!-- AC:END -->

## Comments

<!-- COMMENTS:BEGIN -->
created: 2026-12-14 09:29
---
## 2026-12-14

Log 02:01 (21:35 build): 0x "settled after 4294967295", 0x RE-LOCK, save load locked hands 0.45 s after pawn change (was 3.7 to 4.7 s). Awaiting tester verdict on visible hand/sleeves.
---
<!-- COMMENTS:END -->
