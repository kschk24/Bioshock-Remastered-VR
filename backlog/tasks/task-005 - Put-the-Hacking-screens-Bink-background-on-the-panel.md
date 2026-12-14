---
id: TASK-005
title: Put the Hacking screen's Bink background on the panel
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-14 09:28'
labels:
  - screens-in-the-world
dependencies:
  - TASK-001
ordinal: 5000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Hacking screen's interface (HackingPC.swf) already takes the panel route, but its background is a Bink video (HackingBGbots.bik) that draws outside PanelTextured's reach - earlier rounds point at it landing before the composite boundary, so it stays full-screen in the eye image while the hack UI floats on the panel.

First step is diagnostic and ini-only: move Hacking from the tester's PanelMovies to AnchorMovies for one run, so the already-built ANCHOR TEX probe logs the Bink's texture size and whether it draws before or after the composite boundary. The fix follows from that finding - likely extending the panel capture to the pre-boundary Bink draw, scoped by texture size while Hacking is up.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Log shows ANCHOR TEX lines for the Bink draw (texture size, before/after the boundary)
- [ ] #2 Hack background on the panel, eye image free of the full-screen video
- [ ] #3 Other screens unaffected
<!-- AC:END -->
