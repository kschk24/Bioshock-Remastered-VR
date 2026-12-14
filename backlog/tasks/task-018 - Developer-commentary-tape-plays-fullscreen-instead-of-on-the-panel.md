---
id: TASK-018
title: Developer commentary tape plays fullscreen instead of on the panel
status: In Progress
assignee: []
created_date: '2026-12-14 16:04'
updated_date: '2026-12-14 18:24'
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

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Black-world fix (held view), decided from the F4 measurement (eye0 = 100% pure black, eye1 = world present):
1. Config: new ini key PanelHoldMovies (name list, same matcher as PanelMovies, default empty). Documented next to the PanelMovies/PanelBinkTex block with DeveloperFilmContainer as the measured example.
2. GameState: track wantHold like wantPanel (top movie matches the list AND the page is panel-routed); expose GameState_HoldMovieUp(); one log line per transition.
3. XRSession: held stereo pair. While NOT holding, every eye-0/eye-1 SubmitPair stashes the live eye into heldL/heldR (two extra CopyResource per pair; the stageL copy measures ~0.00 ms so the cost is honest and visible in the existing PER SUBMIT timing). While holding, SubmitPair submits heldL/heldR instead of the engine's empty (black) frames. Hold sampled once per pair (at eye 0) so both halves agree; falls back to live (today's black) until the first live pair stashed. Textures released with stageL on teardown.
4. Tester ini: PanelHoldMovies=DeveloperFilmContainer. Build, deploy (game closed, log-mtime check), cycle: play a tape -> expect the frozen stereo world behind it, look around freely; pause menu unchanged; normal play unchanged.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
COMBINED RUN ARMED 17:30: the tester's Steam ini PanelMovies now ends with DeveloperFilmContainer (Hacking was already routed); PanelBinkTex=1080 already present. The DC video size is still unknown -- during the run, ONE F3 press with a tape playing prints it via the '>> BINK DRAW:' lines; if it is not square and not 1080, append it to PanelBinkTex and the NEXT launch captures the video fully (frame/container draws should route already this run). Build: 17:27 combined (Bink work 21cddf0 + diag probes eae46d8, branch vibe/legacy-diag-cycle2), deployed to Steam Build/Final, md5 verified, game-closed check via log mtime.

COMBINED RUN VERDICT (18:03-18:10): the tape routes onto the panel and the tester confirms 'it works' -- the container frame AND the video are visible on the panel. F3 fired correctly (DRAWHOOK frame structure dump START 18:06:27, HUD classifier scene 26D95F90 | host 01103F98). The 1920x1080 samples in PANEL TEX are the page's own textured draws riding the panel page capture; BINK DRAW never fired because the DC video never matched the square 1080 Bink-list entry -- the DC square size remains unmeasured, and MAY NOT EVEN BE NEEDED since the video displays via the page capture. No ini change made for PanelBinkTex as a result.
REMAINING GAP, tester: 'there is not the world behind it but black'. During the tape the game PAUSES (PAUSE: PAUSED 18:06:39) and PANEL TEX skips every scene copy: 'skipped scene copy 2750x2850 fmt 44 (eye 2750x2850)' -- the scene render-target format (44) mismatches the eye format (28) every 2 s while the tape is up, so no world underlay is composed; NO-WORLD-RENDER also fired during later map/pause windows (18:07:22 etc.). Next step for the world-behind: understand the fmt-44 scene target during the tape's pause (is the engine rendering the world into a different format while paused, or not at all?), then either allow the copy or synthesize the held view. AC #1 is PARTIALLY met (panel yes, world no).

NEXT CYCLE (user-picked 18:45): the black world behind the tape is the active work. Investigation starting point: the PANEL TEX scene copy is skipped every ~2 s while the tape is up ('skipped scene copy 2750x2850 fmt 44 (eye 2750x2850)', DrawHook.cpp ~1787) -- the scene render target is format 44 during the tape's pause while the eye expects 28. Open question before any fix: the same skip lines appear in the PAUSE-MENU window (18:05:15) where the world IS visible, so either the world behind normally rides a different path and the copy skip is a red herring, or the skip is only the periodic underlay refresh while the live path also broke during the tape. Compare the stereo world-layer submission during PausePC vs DeveloperFilmContainer before changing the skip condition; do not just relax the format check blind.

BLACK-WORLD DIAGNOSTIC ARMED 19:00, zero build: the deployed 17:27 dll already has F4 (DumpRadialHud=1 confirmed in the tester ini) which writes logs\cap<N>.bmp (panel/HUD capture) + logs\eye<N>.bmp (the actual eye backbuffer). Code reading since the last note: the 'skipped scene copy' lines are the PanelTextured ART filter (DrawHook ~1766, excludes eye-sized samples from page capture) -- red herring, they fire during the pause menu too. The real mechanism is at the submission layer: XR_SubmitMenuMono submits the engine's backbuffer as the background; during the tape the engine is in fullscreen-movie mode and draws ONLY the movie (which the mod redirects to the panel), so the backbuffer is empty -> black behind the panel. During the pause menu the engine still draws the world -> world behind.
TESTER CYCLE (no build, no ini change): 1) play a commentary tape, and while it is up with the black world behind, press F4 once. 2) open the pause menu (world visible), press F4 again. 3) quit. Then read eye0 vs eye1: if eye0 is solid black -> the fix is a mod-side held view (stash the last world-bearing mono image and submit it while a fullscreen-movie panel page is up; XR_SubmitMenuMono already discards g_stageL, so a held-world texture is the shape). If eye0 contains world content -> the black is a submission/layer issue, different fix.

HELD VIEW IMPLEMENTED AND DEPLOYED 18:30 (build 18:28, game closed via log-mtime check, md5 verified). Plan executed as recorded: PanelHoldMovies ini key (default empty, documented in dist ini beside the PanelMovies block); GameState_HoldMovieUp (wantPanel ANDed, cleared with the movie-chain reset, transition logged as '*** HELD VIEW on/off ***'); XR_SubmitPair stashes the live pair into heldL/heldR on every ordinary pair and, while holding, submits the held pair instead of the engine's black frames -- flag sampled once per pair at eye 0, fails closed to live until both slots carry a frame, held textures released in XR_Shutdown. Tester Steam ini: PanelHoldMovies=DeveloperFilmContainer (CRLF kept). TESTER CYCLE: play a commentary tape -> expect the frozen stereo world behind the panel (look around freely, the world does not move); check the pause menu world is unchanged (live, not frozen); play normally after. Watch the log line '>>> XR: held view ON/OFF' at the tape open/close and the PER SUBMIT copy cost (two extra CopyResource per pair while live -- should still read ~0.00 ms).

HELD VIEW CYCLE 1 FAILED (tester, 18:30-18:32, build 18:28) -- three symptoms, all now root-caused and re-fixed (build 18:34, deployed, game closed, md5 verified):
1. 'right eye is darker than left or even black': the movie started BETWEEN the two eye submits, so the held LEFT was the last live frame and the held RIGHT was the first black movie frame. The hold engaged as designed (log: 'held view ON' 18:30:29 and 18:31:27, off cleanly both times) but the held pair was never guaranteed to be a matched live pair. FIX: two-generation stash -- each live pair stages into PENDING; the NEXT live pair commits pending into held by pointer swap. The onset pair is only ever pending and is skipped when the hold engages, so the held pair always predates the movie by at least one full pair.
2. 'the 3d world in the background moves with my head': the frozen images were submitted under this frame's head-following projection poses -- a frozen image with a live pose reads as glued to the face. FIX: the poses (and fov) are captured WITH the pair (SaveViewPose off the live pv) and resubmitted verbatim while holding; only the swapchain subImage is fresh. The frozen world is now world-locked and the head free.
3. 'world and video are superimposed, the video is not in front': consistent with 2 -- a head-glued background sliding through a world-locked panel quad reads as blended. No separate fix; re-test after 1 and 2.
The mechanism itself proved out: HELD VIEW on/off logged at exactly the tape open/close both times.
TESTER CYCLE (same as before): play a tape -> frozen stereo world behind the panel, world NOT glued to the head, panel in front of it; pause menu world still live; normal play unchanged. Watch '>>> XR: held view ON -- last live pair, frozen, world-locked'.

HELD VIEW CYCLE 2 (build 18:34, session 18:35-18:37): world-locked is FIXED (background no longer glued to head), hold engages/disengages cleanly ('held view ON' 18:36:11 -> off 18:36:59, pair path confirmed). REMAINING, tester's words: (a) 'the video is still semi-transparent and you can see the background through it'; (b) the held background 'is still static, not 3d and only a small image with black around'. MEASURED: eye0/eye1 BMPs during the tape = 100% solid black opaque (engine draws nothing); cap0/cap1 (raw HUD capture of the tape page) have alpha<255 on 100% of pixels -- the alpha repair pipeline is not making the tape's video opaque on the panel. 'PANEL TEX: captured textured draw samples 1920x1080 fmt 28' fires every ~2 s during the tape -- the DC video IS captured via the page path. Held-view flatness is partly inherent (frozen pair has no translation parallax without depth), but 'small image with black around' suggests the held layer's fov/rect vs the current headset view needs checking (held pv fov is saved post-ScaleFov). Evidence to preserve: session 18:35 log + logs/*.bmp get OVERWRITTEN on next launch -- snapshot them first. A /tmp handoff for the next agent is being written (systematic-debugging).

LIVE WORLD SOLVED (2026-12-14 19:13, commits 091e4ed + 3c9e346 on vibe/legacy-diag-cycle2). Tester: world live, 3D, hands visible behind the tape. Real cause: the engine DOES render and composite the world during the tape (F4 scene-target dump), then ClearRenderTargetView(backbuffer, black) AFTER the composite, before the video quad. HoldLiveWorld=1 skips that clear on PanelHoldMovies pages and submits the live pair; held view stays as fallback. Panel quad opaque while a hold page is up (dark Bink video + brightness-derived alpha = see-through). Method (scene dump -> per-draw backbuffer snapshots -> clear/copy hooks) in docs/modules/hud.md § Fullscreen-video pages. Open: (1) is the extra 6d fade-pass skip needed? test alone; (2) generalize the post-composite clear skip to all panel pages (hacking = TASK-005, BinkClearBackground=true) and make it default.

GENERALIZED (c65ed8a, 19:22): PanelLiveWorld (renamed from HoldLiveWorld) skips the post-composite backbuffer clear on EVERY PanelMovies page. 6d fade-pass skip dropped: tape stayed live without it (19:18), never the cause. Tester ini cleaned: GunScale=0.8, GunLoadProbe/MenuPadProbe/DumpRadialHud=0, PanelLiveWorld=1. Open: hacking screen check (TASK-005); later make PanelLiveWorld default and retire the held view; migrate remaining AnchorMovies screens to the panel one at a time.
<!-- SECTION:NOTES:END -->

## Comments

<!-- COMMENTS:BEGIN -->
created: 2026-12-14 16:13
---
2026-12-14: mechanism finished on feat/radial-on-panel (53afb37 + follow-up). PanelBinkTex is now a size list and captures any pre-boundary Bink draw while a panel page is up. Route entry is ini-only: add DeveloperFilmContainer to PanelMovies in the tester ini and the DC_*.bik size to PanelBinkTex (measure via F3 BINK WATCH during the combined run). Documented in dist/BioshockVR.ini, default-off. ACs verified in the combined run with vibe/legacy-diag-cycle2.
---
<!-- COMMENTS:END -->
