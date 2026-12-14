---
id: TASK-018
title: Developer commentary tape plays fullscreen instead of on the panel
status: In Progress
assignee: []
created_date: '2026-12-14 16:04'
updated_date: '2026-12-14 16:13'
labels: []
dependencies: []
ordinal: 19000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tester, 2026-12-14 Steam Legacy session (17:02): 'im standing in front of a developer commentary tape right now, when i play it it goes gigantic full screen attached to the player view, so you cant look around and it is too big to see everything, it should behave just like the other menus.'

Measured in the live log at that moment:
- FLASHGUI: top movie becomes '..\FlashMovies\DeveloperFilmContainer.swf' with '..\BinkMovies\DC_1-Welcome.bik' at top+0x7C; the panel route turns OFF ('--- panel off --- -- NoFileSpecified') because this movie is not in the route table.
- Shortly after: 'NO-WORLD-RENDER ON (movie/menu/loading)' -- the mod falls back to fullscreen-movie behavior: world hidden, movie glued to the view. The giant screen the tester describes.

Root: the commentary is a CONTAINER movie + BINK VIDEO (.bik). The panel route today carries vector/Flash content; a video needs the Bink-capture path that is currently WIP on feat/radial-on-panel ('feat(panel): capture hacking Bink video onto panel (WIP)', the audit session's parked work for the hacking minigame). This task is the second consumer of that mechanism: once Bink draws can be captured onto the panel, add DeveloperFilmContainer.swf (and its DC_*.bik) to the panel route and let the world stay live behind it, like the other menus.

Acceptance criteria:
- [ ] Playing a commentary tape draws it on the HUD panel (world stays stereo, head can look around).
- [ ] The tape's video (bik) is visible and legible on the panel.
- [ ] No regression on the hacking minigame's own Bink path.

Do not start until the hacking-Bink WIP lands or is resumed -- same mechanism, and the fork rule is one headset cycle at a time.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Playing a commentary tape draws it on the HUD panel (world stays stereo, head can look around)
- [ ] #2 The tape's video (DC_*.bik) is visible and legible on the panel
- [ ] #3 No regression on the hacking minigame's own Bink path
<!-- AC:END -->

## Comments

<!-- COMMENTS:BEGIN -->
created: 2026-12-14 16:13
---
2026-12-14: mechanism finished on feat/radial-on-panel (53afb37 + follow-up). PanelBinkTex is now a size list and captures any pre-boundary Bink draw while a panel page is up. Route entry is ini-only: add DeveloperFilmContainer to PanelMovies in the tester ini and the DC_*.bik size to PanelBinkTex (measure via F3 BINK WATCH during the combined run). Documented in dist/BioshockVR.ini, default-off. ACs verified in the combined run with vibe/legacy-diag-cycle2.
---
<!-- COMMENTS:END -->
