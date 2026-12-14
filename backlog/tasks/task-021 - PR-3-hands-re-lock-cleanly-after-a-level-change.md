---
id: TASK-021
title: 'PR 3: hands re-lock cleanly after a level change'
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
  - 8b42a8d
priority: medium
ordinal: 22000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Upstream PR from commit 8b42a8d on branch fix/hands-probe-level-reset. State from the previous level dropped the fresh lock, causing about 7 s of frozen stock arms after every load. File: Hands/HandsProbe.cpp. Shared PR steps live in the milestone description. (Was c369c58 before the dev rebase.)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Fresh branch off upstream main (54061e9) with only the cherry-picked commit
- [x] #2 Commit message reworded in upstream style, Co-Authored-By Claude
- [x] #3 Applies cleanly, builds with tools/build-linux.sh, diff touches only Hands/HandsProbe.cpp
- [ ] #4 PR text reviewed by tester; pushed and opened only after their yes
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
PR text draft in backlog doc-001 (guides). NOT approved by tester; do not push/open until their yes.
<!-- SECTION:NOTES:END -->
