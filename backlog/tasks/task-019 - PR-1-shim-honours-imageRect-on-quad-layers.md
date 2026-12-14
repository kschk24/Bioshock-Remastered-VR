---
id: TASK-019
title: 'PR 1: shim honours imageRect on quad layers'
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
  - 77ee3b9
priority: medium
ordinal: 20000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Upstream PR from commit 77ee3b9 on branch fix/shim-quad-imagerect. The OpenXR spec says a quad layer shows only its subImage.imageRect; the shim always drew the whole swapchain. Dormant upstream, real for any cropped quad. Files: OpenXRShim/src/shim.h, shim_main.cpp, shim_render.cpp. Shared PR steps live in the milestone description. (Was aa3a12e before the dev rebase.)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Fresh branch off upstream main (54061e9) with only the cherry-picked commit
- [x] #2 Commit message reworded in upstream style, Co-Authored-By Mistral Vibe
- [x] #3 Applies cleanly, builds with tools/build-linux.sh, diff touches only shim.h, shim_main.cpp, shim_render.cpp
- [ ] #4 PR text reviewed by tester; pushed and opened only after their yes
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
PR text draft in backlog doc-001 (guides). NOT approved by tester; do not push/open until their yes.
<!-- SECTION:NOTES:END -->
