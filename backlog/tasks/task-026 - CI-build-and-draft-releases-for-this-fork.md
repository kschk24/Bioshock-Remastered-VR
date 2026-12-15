---
id: TASK-026
title: CI build and draft releases for this fork
status: In Progress
assignee:
  - '@kschi'
created_date: '2026-12-15 20:21'
labels:
  - ci
  - release
dependencies: []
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
- [ ] #3 Packaging fails on a version mismatch, missing xr exports, bad dxgi.dll dependencies or LF batch files
- [ ] #4 AGENTS.md states that no release ships without a headset test, and the cut-release skill holds the procedure
<!-- AC:END -->
