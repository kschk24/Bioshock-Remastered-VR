---
id: TASK-001
title: Headset test pinned panel pages
status: Done
assignee: []
created_date: '2026-12-14 09:28'
updated_date: '2026-12-14 09:29'
labels:
  - screens-in-the-world
dependencies: []
ordinal: 1000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Test the 21:35 build: map (frame and tabs on the panel now), pause menu, vending machine, in-game manual, all pinned in the room with a live view; crosshair dot hidden behind them.

Item context (Screens in the world): move the game's screens (radial, map, pause, vending, in-game manual) out of the flat full-screen picture onto panels in the 3D world, with a live view behind them. Radial on panel and hand radial are committed; pinned panel pages, PanelTextured and the hidden crosshair dot are built, tested and committed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Map frame, tabs and content all on the pinned panel, no stray square or dark box
- [x] #2 Pause, vending and manual pinned, usable, live head and hands
- [x] #3 Crosshair dot gone while any of them is open, back after
- [x] #4 Log shows PANEL PIN per open and the expected FLASHGUI panel lines
<!-- AC:END -->

## Comments

<!-- COMMENTS:BEGIN -->
created: 2026-12-14 09:29
---
## 2026-12-13 — HANDOFF (session context for whoever picks this up)

Read `AGENTS.md`, `CONTEXT.md`, `CLAUDE.md` first. Talk to the tester (repo
owner) in short plain English; they play in the headset and are not a
programmer. Also see the auto-memory file `bioshock-remastered-vr.md` and the
SDD ledger `.superpowers/sdd/2026-12-13-radial-on-panel/progress.md` (git-ignored,
full timeline of every headset cycle).

### Where things are

- Repo `~/projects/Bioshock-Remastered-VR`, branch
  `feat/radial-on-panel` (off `feat/steam-frame-controller` 3e40b80, katsanva
  fork). Not pushed anywhere.
- Game folder `~/Games/gog/bioshock-remastered/drive_c/GOG Games/BioShock Remastered/Build/Final`.
- **Deployed now:** the 21:35 build (`build-linux/BioshockVR.dll`), which
  contains ALL the uncommitted work below. Log stamp to expect:
  `dllmain build: ... (Dec 13 2026 21:35:..)`.

### Committed (headset-verified)

- c55e109 / 562d45e spec + plan (`docs/superpowers/`).
- 7ec7b01 `RadialOnPanel` config; 84c664f LB/RB hold published from
  `FillFromPad` (bits: 1 = LB, 2 = RB since 05400af); 693bcb2 detector
  `GameState_TickRadialPanel` (paused && held && !named && !starved, 12-tick
  hysteresis) + `GameState_PanelRouteUp()` (panel movie OR radial).
- 1590645 route consumers (`ordinaryMenu` in Hooks.cpp, HUD gate in
  DrawHook.cpp) use `PanelRouteUp`; `ViewHeldForUi()` and the sleeve gate
  (`pausedForUi`) exempt the radial so head + hands stay live. Tester: "looks
  pretty good", "arm fix looks great".
- 05400af `RadialOnHand`: quad in LOCAL space beside the grip pose, weapon
  radial left of right hand, plasmid right of left hand, yaw-only facing the
  head, centred square crop of the HUD capture (`RadialHandCrop` 0.70 was
  right first try). Tester: "looks great". Plasmid side untested (only one
  plasmid so far).

### Uncommitted, deployed, NOT yet headset-verified (this task)

1. **Live view for every panel page**: `ViewHeldForUi()` and `pausedForUi` in
   CameraHook.cpp now exempt `GameState_PanelRouteUp()` (was radial only).
2. **Panel pages routed by ini**: tester ini
   `PanelMovies=ingamemanual;craftingstationPC;PausePC;Maps`, and
   `AnchorMovies=PlasmidTraining;Hacking;GeneBank;PlasmidEquip;PlasmiNow;Warning`
   (ingamemanual, craftingstationPC, Maps removed). Vending machine =
   `craftingstationPC` (also U-Invent); `vendingStation` never appears in logs.
   "What's this" = `ingamemanual` (logged when tester pressed it). Ini backups:
   `BioshockVR.ini.bak-panelmovies`, `.bak-pausemap`.
3. **Pinned panel** (XRSession.cpp, banner `A PANEL SCREEN PINNED IN THE
   ROOM`): `PanelWorldLock=1`, `PanelWidth=1.0`, `PanelDistance=1.4`. Pose
   latched once per open from head yaw at head height, LOCAL space; logs
   `>>> PANEL PIN:`. Reason: manual on the head-locked HUD quad was "way too
   big, bigger than the view"; tester wants to look away and around.
4. **PanelTextured** (DrawHook.cpp capture condition, `texOk`): while
   `GameState_PanelMovieUp()`, textured GameSWF draws are captured too. Reason:
   map content went onto the pinned panel but its textured frame/tabs/paper
   stayed full-screen in the eye image (tester screenshot). RISK: the HUD
   square (textured full-screen quad, Little Sister rescue) is kept out by
   `PSSrv0Res(ctx) == nullptr`; this widens that only while a panel page is
   named. Watch for a stray square or dark box on the panel.
5. **Crosshair dot hidden** (XRSession.cpp, `xhUi`) while Paused or
   PanelRouteUp. Tester: dot "sticks with the hud and is frozen".
6. **Hand fixes** (belong to backlog item 002, same deploy):
   - ArmHide.cpp settle: `elapsed` clamped at 0. `now` read before
     `ArmHide_ReleaseWeaponHand()` stamped a newer tick, so the unsigned diff
     wrapped ("pose settled after 4294967295 ms"), timeout fired at once and the
     cluster froze on the pre-equip pose = invisible right hand.
   - HandsProbe.cpp: re-lock camera reference moved to file scope
     (`g_lastCam`/`g_haveLastCam`) and the first-try flag (`g_firstTried`),
     both cleared in `HandsProbe_Reset()`. Before: RE-LOCK fired 10 ms after a
     correct lock on a new level (7715 cm "jump" from the OLD level's camera),
     and every load after the first paid HandsRetryCalls (3.7 to 4.7 s of
     static sleeves). The RE-LOCK part is verified gone (21:09 log); the
     first-try part is not yet verified.

### What to ask the tester (this task)

Map (frame + tabs on the panel now?), pause, vending, manual: pinned in the
room, size OK, usable, head + hands live, no white dot, no stray square. Then
weapon switching (hand never vanishes) and one level change + one save load
(how long sleeves show). Read the log the moment they quit; a relaunch
overwrites it.

Log greps: `dllmain build`, `PanelMovies|PanelTextured|PanelWorldLock` (config
echo), `FLASHGUI: (\*\*\*|---)`, `PANEL PIN`, `RADIAL (PANEL|HAND)`,
`settled after`, `RE-LOCK`, `pawn changed`, `skeleton locked`.

### If something fails

- Map still split: check `PanelTextured 1` in the echo; check the frame draws
  reach the post-composite slot (enable boundary report).
- Square/dark box with PanelTextured: set `PanelTextured=0` in the tester ini
  (no rebuild), then think about scoping by draw size instead.
- Panel too big/small/far: ini only (`PanelWidth`, `PanelDistance`).
- Pause menu misbehaves on the panel route: drop `PausePC` from `PanelMovies`.

### Process notes

- Build `tools/build-linux.sh` (~13 s). Deploy only when
  `pgrep -f '^C:.*BioshockHD\.exe'` is empty; never kill the game.
- Tester ini is CRLF; append with `printf '...\r\n'`, edit with sed keeping `\r`.
- After a pass: commit per feature (panel pages / PanelTextured / crosshair as
  item 001 task 005; hand fixes separately as item 002 task 003), caveman
  commit style, `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Pending tester asks: write a skill for the method after a passing playtest
  (item 003); intro skip via `-nointro` in Lutris (item 004).
- Still open from the plan: final whole-branch review (fresh reviewer) and
  finishing-a-development-branch.

## 2026-12-14 — tester round at 02:20 (build 02:19:18)

Verified OK: map/pause/vending/manual pinned and usable, sizes fine for now
(revisit later), crosshair dot hidden behind them, wheel + switching OK,
sleeves after load fixed (tester + log: lock 0.45 s, 0 underflow, 0 RE-LOCK).

Still broken, next session:

1. **Player view inside page backdrops** (worst in pause menu: the
   translucent background shows the live player view, squashed). The
   render-target filter fired (`PANEL TEX: skipped render-target sample
   2750x2850 fmt 28`) but the view still shows, so the game also samples a
   plain (non-RT) copy of the scene. Next: log unique SRV sizes/formats of
   textured draws captured under PanelTextured (diagnostic), then exclude by
   size/aspect matching the eye RT (2750x2850, ~0.965) or its downsamples.
2. **Stock reticle**: HudCenterMask blanked 171x171 of the HUD capture
   (`HUD MASK ... ready`) and the reticle stayed, so the reticle is NOT in the
   HUD capture: it is a textured draw left in the eye image. Tester ini set
   back to HudCenterMask=0 (code stays, default 0). Real fix is item 006 or a
   draw filter on the eye image (fingerprint tooling: Numpad * clear, 3 dump).
3. **Hacking still full screen**: routed correctly (`HackingPC.swf ... ON THE
   HUD PANEL`) but its background is a Bink video (`HackingBGbots.bik`),
   probably drawn before the composite boundary, so it stays in the eye image.
   Diagnose with the boundary report.
4. **Hand radial crop**: right side (money) now cut, left side (health/EVE)
   still visible at RadialHandCrop 0.55. The HUD capture is one eye's and
   offset, so a centred crop is lopsided. Add a horizontal crop shift setting
   (e.g. RadialHandShift) rather than shrinking further.

Uncommitted code now also includes: render-target skip in DrawHook `texOk`,
HudCenterMask (XRSession, banner `THE STOCK RETICLE, CUT OUT`).

## 2026-12-14 — backdrop diagnostic deployed (build 02:31)

Added a deduplicated log of unique SRV0 sizes/formats for textured draws
that PASS the PanelTextured filter (line `>>> PANEL TEX: captured textured
draw samples WxH fmt F`, every 3 s per unique size). Goal: identify the plain
(non-RT) scene copy that slips through the RT check and shows the live view
inside pause-menu backdrops. After the tester opens the pause menu, grep the
log for `PANEL TEX: captured` — any entry at or near the eye RT size
(2750x2850) or a downsample (e.g. 1375x1425) is the culprit; page art should
be much smaller. Next step once identified: exclude by size/aspect matching
the eye RT or its downsamples.

## 2026-12-14 — 02:37 test round results (build 02:35 log)

- **Hand fixes verified**: `pose settled after 354-356 ms` (no 4294967295
  underflow), `skeleton locked` 0.27 s after pawn changed, zero RE-LOCK.
- **PANEL TEX captured** unique sizes: 64x64, 256x1, 512x512(f65), 768x96,
  1024x1024, 1920x1080, 2048x2048, 2280x861, **2750x2850 fmt 44**. The
  2750x2850 fmt 44 is the plain (non-RT) scene copy leaking into panel backdrops
  — the RT check only caught 2750x2850 fmt 28 (render-target). FIX: exclude
  textures at/near eye RT size with matching aspect.
- **RETICLE? probe**: `5-vert draw samples 64x64 fmt 28` on eye during normal
  play = the stock crosshair. Also `39-vert ... 64x64` (different element, same
  texture). FIX: skip ≤6-vert draws sampling 64x64 on eye during normal play.
- **Hacking**: tester moved Hacking to PanelMovies. Bink video
  (HackingBGbots.bik) draws BEFORE the composite boundary, so PanelTextured
  (post-boundary only) cannot capture it. Still full-screen. Harder problem.
- **RadialHandShift**: tester reports health/EVE on left visible, cash on right
  cut at crop 0.55 → crop centre needs to shift RIGHT. Set to 0.10.

## 2026-12-14 — backdrop size filter + HideReticle + RadialHandShift (build 02:46)

1. **Backdrop fix**: PanelTextured texOk now also excludes textures with both
   dims >= 50% of eye RT and aspect within 5% of eye aspect. Kills the
   2750x2850 fmt 44 scene copy. Log: `PANEL TEX: skipped scene copy`.
2. **HideReticle=1** (new ini, tester ini set): skips ≤6-vert textured draws
   sampling ReticleTexW×ReticleTexH (64×64) on the eye during normal play.
   Log: `>>> RETICLE: skipped`. Scoped to !PanelRouteUp.
3. **RadialHandShift=0.10** in tester ini: shifts hand-radial crop right.

## 2026-12-14 — 02:48 test round + fixes (build 02:54)

Tester feedback from 02:46 build:
- Backdrop: live view GONE (fix works), but pause backdrop now black not
  transparent. Acceptable — world shows around the panel in VR.
- Reticle: STILL VISIBLE despite `RETICLE: skipped 5-vert 64x64` firing. So 64x64
  is NOT the reticle. Other small 5-vert textures on eye: 87x86, 256x200,
  256x264. Changed filter to skip ALL ≤6-vert draws sampling textures
  < ReticleTexMax (256px) on eye during normal play.
- RadialHandShift 0.10: no visible change. Bumped to 0.25 for a clear signal.
- Backdrop filter was too wide: 2048x2048 (page art, aspect 1.0) was being
  skipped because aspect diff 0.035 < 0.05. Tightened to 0.02.

Build 02:54: ReticleTexMax=256 (skip all small), aspect threshold 0.02,
RadialHandShift=0.25 in tester ini. Hacking Bink video still unfixed (draws
before composite boundary, PanelTextured cannot reach it).

## 2026-12-14 — 02:58 test round (build 02:54 log)

- Backdrop: live view GONE, black backdrop with art intact. ACCEPTED.
- Reticle: STILL VISIBLE. Filter skips 64x64 + 87x86 (log confirms) but crosshair
  persists. Remaining candidates on eye: 5-vert draws sampling 256x264, 256x1,
  2048x2048. 256x264 escapes the <256 filter (one dim = 264). Try ReticleTexMax=512
  or target 256x264 directly.
- RadialHandShift 0.25: NO visible change per tester. Either shift not applied
  or crop too large to notice. ROOT CAUSE NEEDED: log g_hudScW/H, side_px, cx,
  ox, oy at quad build time.
- Hand fixes: VERIFIED again (355 ms settle, 0.27 s lock, no RE-LOCK).
- HANDOFF written to /tmp/bioshock-vr-handoff-2026-12-14.md for fresh agent.

## 2026-12-14 — root cause: shim ignored imageRect (build 03:08)

- **RadialHandShift / RadialHandCrop never worked on the shim route.** The
  OpenXR-over-OpenVR shim (`OpenXRShim/src/shim_render.cpp`, quad layers) drew
  every quad with UVs 0..1 over the WHOLE swapchain and never read
  `subImage.imageRect`. The mod's crop math was right (echo `shift 0.25`, HUD
  swapchain 2750x2850 -> crop 1567 px square at x 1183); the runtime threw it
  away. FIX: shim maps imageRect to UVs (`QuadDraw.u0..v1`), fail closed to the
  whole image on an empty or out-of-range rect. All other quads (HUD, menu,
  crosshair dot) send full-extent rects, so they are unchanged.
  Old shim backed up as `openxr_loader.dll.bak-0254` in the game folder.
- **Reticle probe** now keyed on (texture, vertex count). The old key showed only
  the first draw per texture, so a <=6-vert draw sampling the 2048x2048 atlas
  could hide behind the logged 11-vert one. Diagnostic only, no visual change.
- Next cycle for the reticle: read the new `RETICLE?` lines, then bisect with
  `ReticleTexMax` (2049 covers everything except the 2750x2850 composite).

## 2026-12-14 — 03:10 round (build 03:08) + build 03:13

- Shim imageRect fix CONFIRMED: radial on hand now cropped, shift takes effect.
  Too tight now: weapon name text cut. Not guessing a third number:
  `DumpRadialHud=1` (new, default-off, diagnostic) writes
  `logs\radial_hud.bmp` 500 ms after the radial first opens; fit crop from pixels.
- New reticle probe: persistent <=6-vert textured draws on eye are 5v 2048x2048,
  5v 512x512 fmt 65, 5v 256x264, 5v and 2v 256x1 (plus transient 64x64, 87x86).
  Bisect step 1: tester ini `ReticleTexMax=2049` (skips all of them, not the
  2750x2850 composite). Tester ini backed up as `.bak-0313`.

## 2026-12-14 — 03:15 round (build 03:13) + build 03:18

- **ReticleTexMax=2049 result:** crosshair STILL visible, and letters vanished
  from text ("Vendin achin", "Pi tol oun"). So the 5-vert 2048x2048 draws are
  font glyphs, and the crosshair is NOT any <=6-vert textured eye draw. Reverted
  to 256. Remaining: >6 verts, untextured (then it is in the HUD capture), or
  drawn before the boundary.
- **radial_hud.bmp measured** (2750x2850): radial column centre x~1335 (not
  offset right: the old shift 0.25 was fitted to the shim's full-image bug),
  label y 555-675, icons y 705-2145, prompt x 945-1710 y 2160-2310; health/EVE
  bars x 135-630 y 180-540. A square crop tall enough for the label clips the
  bars, so new `RadialHandCropW` (rect crop, width as fraction of capture
  height; quad width follows aspect, RadialHandSize is now the height).
  Tester ini: Crop 0.65, CropW 0.35, Shift -0.015, Size 0.30 (backup `.bak-0318`).
- New one-shot `logs\hud_play.bmp` after 10 s of ordinary play (same
  DumpRadialHud switch): shows whether the crosshair is in the HUD capture,
  off-centre, which would explain why the centred HudCenterMask missed it.

## HANDOFF — 2026-12-14 03:20 (resume here)

**State:** build 03:18 deployed (BioshockVR.dll sha1 `d4393e16...`, shim
`af06ade6...`), tester ini set, game closed. Tester has NOT run it yet (resumes
next day). Branch `feat/radial-on-panel`, all uncommitted.

**Uncommitted code this session:**
- `OpenXRShim/src/shim.h`, `shim_main.cpp`, `shim_render.cpp`: quad layers honour
  `subImage.imageRect` (`QuadDraw.u0..v1`), fail closed to whole image. CONFIRMED
  in headset (crop took effect).
- `BioshockVR/Hud/DrawHook.cpp`: `RETICLE?` probe keyed on (texture, vert count).
- `BioshockVR/Render/XRSession.cpp`: `DumpHudBmp()` (banner `RADIAL HUD DUMP`),
  one-shot `logs\radial_hud.bmp` (500 ms after radial opens) and
  `logs\hud_play.bmp` (after 10 s of ordinary play); rect crop for hand radial
  (`RadialHandCropW`, size = height, width follows aspect).
- `Config.h/.cpp`: `DumpRadialHud` (default 0), `RadialHandCropW` (default 0 =
  square). `dist/BioshockVR.ini` documents both.
- Game folder backups: `openxr_loader.dll.bak-0254`, `BioshockVR.ini.bak-0313`,
  `.bak-0318`.

**Tester ini now:** `HideReticle=1 ReticleTexMax=256 DumpRadialHud=1
RadialHandSize=0.30 RadialHandCrop=0.65 RadialHandCropW=0.35
RadialHandShift=-0.015 HudCenterMask=0`.

**Asked of tester:** play 15 s normally (no menus), open weapon radial, open
plasmid radial, quit. Report: weapon name complete? bars gone? size OK?

**After the run:**
1. Check stamp `Dec 14 2026 03:18` in `dllmain build`.
2. Convert `logs\hud_play.bmp` (scratch python+PIL, composite over grey, 250 px
   grid, downscale 3x) and look for the crosshair. If present: note its pixel
   position, and remove it from the capture there (HudCenterMask is centred
   at 1375x1425; capture is offset, so a positioned mask may be the fix). If
   ABSENT: crosshair is drawn on the eye as a >6-vert textured draw or before
   the composite boundary; next probe = F3 boundary report / pre-boundary draws.
3. Look at the fresh `radial_hud.bmp` for the plasmid radial too, if the tester
   opened it first (dump fires once per session, on whichever radial opens first).
4. Once crop is accepted: set `DumpRadialHud=0` in tester ini.

**Still open:** #3 Hacking Bink background (pre-boundary draw, untouched), #4
pause backdrop black (low priority, accepted).

## 2026-12-14 — 09:44 round (build 03:18): crop accepted, crosshair ruled out of HUD capture

- **Weapon hand radial LOOKED GOOD** (tester's words) with the 03:18 rect crop
  (Crop 0.65 / CropW 0.35 / Shift -0.015 / Size 0.30). Plasmid radial still
  untestable (no second plasmid yet) — task 003 stays blocked on game progress.
- **hud_play.bmp analysed** (10 s of ordinary play, 2750x2850): centre 500x500
  pure black; bright content only top-left (bars) and bottom-left (prompts).
  **The stock crosshair is NOT in the HUD capture.** So HudCenterMask/positional
  masks can never remove it; it is a >6-vert textured draw on the eye image or
  drawn before the composite boundary. Reticle hunt continues under item 006;
  probe next: boundary report / pre-boundary draws, or bisect by vertex count
  (persistent candidates this round: 7v/9v 256x1, 23v/83v 2048x2048,
  35v 512x512 fmt 65).
- **Hand fixes verified again**: settle 354-362 ms, skeleton lock 0.29 s after
  pawn change, zero RE-LOCK.
- **DumpRadialHud=0** set in tester ini (backup `.bak-0950`); dumps off until
  the plasmid radial test needs them.

Task 001 acceptance: all four criteria verified across the 02:20 round (map,
pause, vending, manual pinned, usable, live; crosshair dot hidden behind them)
and this round (log lines present). Backdrop black accepted; Hacking Bink
background still full screen (tracked separately, see 02:37 notes).
---
<!-- COMMENTS:END -->
