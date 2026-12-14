---
id: TASK-009
title: 'Try -nointro, fall back to renaming the video'
status: To Do
assignee: []
created_date: '2026-12-14 09:29'
labels:
  - skip-intro
dependencies: []
ordinal: 9000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tester adds -nointro in Lutris and reports. If the intro still plays, rename the video with their approval.

Item context: skip the 2K logo video at launch. Unconfirmed for Remastered. Fallback: rename ContentBaked/pc/BinkMovies/2KG_logo_720P.bik to .bik.off (reversible). Risk: missing video might give a black screen.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Intro skipped at launch
- [ ] #2 Game still reaches the main menu
<!-- AC:END -->
