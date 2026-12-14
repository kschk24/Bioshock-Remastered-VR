---
id: TASK-013
title: Fix VR view loss on vita-chamber revive
status: To Do
assignee: []
created_date: '2026-12-14 10:43'
updated_date: '2026-12-14 10:44'
labels:
  - bug
dependencies: []
ordinal: 14000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Bug report from tester (headset): when the player dies and is revived at a vita chamber, the game leaves the VR view for a few seconds before returning. Likely cause: the death/revive sequence opens or routes a full-screen HUD movie or overlay that the mod treats as a screen route (flattening the view), or the revive triggers a camera/re-init path that temporarily drops VR presentation. Investigate with a live log run: have the tester die once and quit without relaunching, then read logs/BioshockVR.log for FLASHGUI lines and route/screen changes around the death timestamp. Fix so the revive stays in VR view throughout.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Reproduce with a live log capture around a death/revive and identify the exact cause (screen name, route decision, or other)
- [ ] #2 During vita-chamber revive the view never leaves VR presentation; no flat screen flash or theater fallback appears
- [ ] #3 Fix verified in one headset cycle by the tester with a fresh log read
<!-- AC:END -->

## Comments

<!-- COMMENTS:BEGIN -->
created: 2026-12-14 10:43
---
Code pointers from initial look: (1) BioshockVR/Game/GameState.cpp ~line 483 -- MEASURED: a vita chamber respawn drives controller+0x45C (FOV) from 75 to 139.9 and +0x648 mirrors it; ClampWorldFov exists to catch this, but only while the controller pointer is live and the config fields are set. If the respawn also churns the controller the clamp may miss the window. (2) BioshockVR/Render/Hooks.cpp ~line 562-586 -- theater vs quad route classifier: a misclassified frame during respawn would flip the presentation out of VR for a moment. (3) Fork fact from AGENTS.md: function-static flags/references survive level change; a respawn path may reuse a stale one. Next step is a live log run: die once, quit (no relaunch), read logs/BioshockVR.log around the death for FLASHGUI movies, WORLDFOV clamps, and theater-route lines.
---

created: 2026-12-14 10:44
---
CAUSE IDENTIFIED from the Steam Legacy log (session 11:27-11:40, today; death at ~11:40:04, revive completes 11:40:45). Timeline: 11:40:04.192 death screen WarningPC.swf appears, game PAUSED, screen anchored (warning route, world still stereo). 11:40:05.932 unpaused. Then several PausePC windows (tester in pause menu) until 11:40:44.795. 11:40:41.838 >>> NO-WORLD-RENDER ON (movie/menu/loading) -- the death->vita-chamber fade draws almost no world geometry with no scene host, so the draw classifier fires (BioshockVR/Hud/DrawHook.cpp DrawHook_EndFrame, raw = no hud host && <=8 indexed draws, 250 ms dwell). 11:40:41.871 >>> THEATER ROUTE: QUAD (BioshockVR/Render/Hooks.cpp Present hook: theater = cutsceneTheater && (NoWorldRender || GameState_Theater())). 11:40:41.906 >>> MENU SCREEN ON (camera starved cutscene paused drawmenu) -- flat quad anchored at yaw 19.1 deg: this is the out-of-VR moment, 3.3 s long. 11:40:44.795 PAUSE unpaused + GameState_Theater cutscene detector on. 11:40:45.160 NO-WORLD-RENDER off, THEATER off. 11:40:45.164 THEATER ROUTE: stereo -- back in the world at the vita chamber. No pawn change during any of it (same pawn 0x4CD4FE50): unlike a real level load, the revive keeps the pawn. Fix direction: the classifier cannot tell this in-level fade from a prerendered movie/loading screen by draw counts alone. A real level load changes the pawn and the controller shows the LOADING string at +0xE08 (GameState.cpp GAMESTATE scan); the intro movie plays while not in game. So gate the NO-WORLD-RENDER -> theater-quad flip: allow it when NOT GameState_InGame(), or when the controller is in the LOADING state / a pawn change just happened; suppress it for an in-level transition with a live unchanged pawn (death fade, door transitions -- the door case is already MEASURED at 2 s in the DrawHook comment). While suppressed, keep submitting the stereo pair (frozen world frame) so the player stays in VR behind the fade.
---
<!-- COMMENTS:END -->
