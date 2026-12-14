---
id: TASK-020
title: 'PR 2: right hand no longer vanishes after a weapon switch'
status: In Progress
assignee:
  - '@kschi'
created_date: '2026-12-14 19:03'
updated_date: '2026-12-14 21:05'
labels:
  - upstream
milestone: m-1
dependencies: []
references:
  - c316aaa
priority: medium
ordinal: 21000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Upstream PR from commit c316aaa on branch fix/hands-settle-timer. Unsigned wrap made the settle timeout fire on the switch frame; elapsed time now clamps at zero. File: Hands/ArmHide.cpp. Shared PR steps live in the milestone description. (Was 5452aa9 before the dev rebase.)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Fresh branch off upstream main (54061e9) with only the cherry-picked commit
- [x] #2 Commit message reworded in upstream style, Co-Authored-By Claude
- [x] #3 Applies cleanly, builds with tools/build-linux.sh, diff touches only Hands/ArmHide.cpp
- [ ] #4 PR text reviewed by tester; pushed and opened only after their yes
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
PR text draft in backlog doc-001 (guides). NOT approved by tester; do not push/open until their yes.
<!-- SECTION:NOTES:END -->
