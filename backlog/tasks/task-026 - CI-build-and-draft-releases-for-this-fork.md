---
id: TASK-026
title: CI build and draft releases for this fork
status: In Progress
assignee:
  - '@kschi'
created_date: '2026-12-15 20:21'
updated_date: '2026-12-15 21:04'
labels:
  - ci
  - release
dependencies: []
references:
  - 'https://github.com/kschk24/Bioshock-Remastered-VR/pull/1'
ordinal: 27000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Releases were assembled by hand upstream, which shipped wrong files. CI builds and checks every push to dev and every PR; a v*-fork.* tag also creates a draft release. Publishing stays manual and requires a headset test of the exact zip.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Push to dev and PRs into dev build all three DLLs and attach a checked zip
- [ ] #2 A v*-fork.* tag creates a draft release with the zip, never a published one
- [x] #3 Packaging fails on a version mismatch, missing xr exports, bad dxgi.dll dependencies or LF batch files
- [x] #4 AGENTS.md states that no release ships without a headset test, and the cut-release skill holds the procedure
- [ ] #5 After the first fork release, README.md no longer says there is no download yet
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
PR run 49639527790 green, artifact holds the expected 11 files. AC 1 open until a push to dev ran, AC 2 until the first fork tag.

Reviewed skill and rule: CLAUDE.md now imports AGENTS.md, tag uses the PR merge commit, zip hash is rechecked before publishing, shipped ini gets its own launch.
<!-- SECTION:NOTES:END -->
