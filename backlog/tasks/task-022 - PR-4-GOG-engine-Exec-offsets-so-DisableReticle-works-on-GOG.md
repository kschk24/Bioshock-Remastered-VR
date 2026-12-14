---
id: TASK-022
title: 'PR 4: GOG engine-Exec offsets, so DisableReticle works on GOG'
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
  - 1beb86e
priority: medium
ordinal: 23000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Upstream PR from commit 1beb86e on branch docs/gog-engine-exec-offsets. Upstream's own docs say the engine-Exec reticle disable fails on GOG; these are the GOG values with how they were derived. Files: docs/ENGINE-MAP.md, dist/BioshockVR.ini (commented lines only). Shared PR steps live in the milestone description. (Was 43ce3de before the dev rebase.)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Fresh branch off upstream main (54061e9) with only the cherry-picked commit
- [x] #2 Commit message reworded in upstream style, Co-Authored-By Mistral Vibe
- [x] #3 Applies cleanly, builds with tools/build-linux.sh, diff touches only docs/ENGINE-MAP.md and dist/BioshockVR.ini
- [ ] #4 PR text reviewed by tester; pushed and opened only after their yes
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
PR text draft in backlog doc-001 (guides). NOT approved by tester; do not push/open until their yes.
<!-- SECTION:NOTES:END -->
