---
id: TASK-023
title: 'PR 5, stacked on PR 4: Steam Legacy engine-Exec offsets'
status: To Do
assignee: []
created_date: '2026-12-14 19:07'
updated_date: '2026-12-14 19:49'
labels:
  - upstream
milestone: m-1
dependencies:
  - TASK-022
references:
  - 5ab2fc9
priority: medium
ordinal: 24000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Upstream PR from commit 5ab2fc9 on branch docs/legacy-engine-exec-offsets, cut from PR 4's branch (TASK-022), not from main; base the PR on PR 4's branch until PR 4 merges, then rebase onto main. Legacy moved the engine-Exec function, so DisableReticle and HideArmSleeves fail with 'fault resolving UGameEngine' (issue #8's log); pasting these four values restores them. Mention issue #8 in the PR text as related, not as fixed (its black screen is a separate problem). Files: docs/ENGINE-MAP.md (Legacy column and chain section), tools/legacy_scan.py, tools/legacy_execthis.py, dist/BioshockVR.ini (four Legacy lines as commented lines beside the GOG ones). Verified: headset on Steam Legacy, 'set ShockPlayer bReticleDisabled True' returned HANDLED; scan script reproduces the documented GOG values first. Shared PR steps live in the milestone description. (Was e4b7389 before the dev rebase.)
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Branch cut from PR 4's branch, not from main, with only the cherry-picked commit
- [ ] #2 Commit message reworded in upstream style, Co-Authored-By Mistral Vibe
- [ ] #3 Applies cleanly, builds with tools/build-linux.sh, diff touches only the intended files
- [ ] #4 PR based on PR 4's branch until PR 4 merges, then rebased onto main
- [ ] #5 Issue #8 mentioned as related, not fixed; no backlog or task references left in the docs diff
- [ ] #6 PR text reviewed by tester; pushed and opened only after their yes
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
git show --stat 5ab2fc9: commit touches only docs/ENGINE-MAP.md, tools/legacy_execthis.py, tools/legacy_scan.py. The four commented Legacy lines for dist/BioshockVR.ini were missing from that commit, so they were added on dev as 7c1e946 (beside the GOG block, default-off). PR 5 branch prep is now mechanical: cherry-pick 5ab2fc9 + cherry-pick 7c1e946, both reworded for upstream. (Pre-rebase ids: e4b7389.)
<!-- SECTION:NOTES:END -->
