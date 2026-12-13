# Radial on the HUD panel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Show the weapon/plasmid radial on the head-locked HUD panel with the frozen world still in stereo behind it, instead of the flat full-screen route.

**Architecture:** InputHook publishes whether the mod is sending LB/RB. GameState combines that with `Level.Pauser`, the named-screen flags and camera starvation into a hysteresised `GameState_RadialPanelUp()`, and exposes `GameState_PanelRouteUp()` (panel movie OR radial panel). Hooks.cpp and DrawHook.cpp switch from `GameState_PanelMovieUp()` to `GameState_PanelRouteUp()`. Shipped in two builds: detector and logs only, then the routing change.

**Tech Stack:** C++20, 32-bit Windows DLL, cross-built on Linux with `tools/build-linux.sh` (clang-cl, lld-link, xwin sysroot in `~/.xwin`).

**Spec:** `docs/superpowers/specs/2026-12-13-radial-on-panel-design.md`

## Global Constraints

- New INI key `RadialOnPanel`, default `0`. New behaviour ships default-off.
- Hysteresis: 12 consecutive evaluations before switching either way.
- Log lines exactly: `>>> RADIAL PANEL ON`, `>>> RADIAL PANEL OFF`, `>>> RADIAL PANEL: starved, flat fallback`.
- Never use `GameState_RadialOpen()` or the input-context scan; it never locks.
- No per-frame memory scans. Cross-thread flags via `_InterlockedExchange` / volatile `long`, as the existing `g_panelMovie` does.
- User-facing text (the `dist/BioshockVR.ini` comment) has no dashes of any kind. Source keeps its ` -- ` house style.
- No line numbers in comments or docs; cite greppable anchors.
- `.bat` files are not touched.
- There is no test suite. Verification is: the build succeeds, the startup config echo shows the key, and the headset run's log shows the expected lines. Check `dllmain build:` advanced before reading anything else.

## Review Focus

- Grip tap shorter than the hysteresis window: route must not change, no ON/OFF pair logged. Checked in Task 3 cycle 1 (quick taps).
- Two-handed grip at the barrel (no LB sent) while paused: must stay OFF, since the mod did not send LB. Covered by publishing the final `btn` bits, checked in Task 3 cycle 1.
- Map or vending machine opened while a grip is held: anchor/follow screen keeps its route. Checked in Task 4 regression route.
- Camera starves while the radial is held (loading, death): flat fallback line logged, no stereo garbage. Checked in Task 3 cycle 1 log read.
- `RadialOnPanel=0`: behaviour identical to the current build. Checked in Task 3 (detector inert when off) and Task 4 before flipping the key.

---

### Task 1: `RadialOnPanel` config key

**Files:**
- Modify: `BioshockVR/Core/Config.h` (beside `char panelMovies[512]`)
- Modify: `BioshockVR/Core/Config.cpp` (beside `CfgStr("PanelMovies", ...` and its `CfgEcho("PanelMovies", ...`)
- Modify: `dist/BioshockVR.ini` (new block after the `PanelMovies=` line)

**Interfaces:**
- Produces: `bool g_cfg.radialOnPanel` (default `false`).

- [ ] **Step 1: Add `bool radialOnPanel = false;` to the config struct, read it as `RadialOnPanel` with the existing bool reader used for neighbouring keys, and add a `CfgEcho("RadialOnPanel", ...)` line that prints `1   (weapon/plasmid radial on the HUD panel, world in stereo)` or `0`.**
- [ ] **Step 2: Add the INI block.** Heading `; ---- THE WEAPON AND PLASMID RADIAL ----`, a short comment saying 1 puts the radial on the HUD panel with the paused world still in 3D behind it, 0 keeps the flat picture, then `RadialOnPanel=0`. CRLF like the rest of the file; no dashes in the prose.
- [ ] **Step 3: Build.** Run `tools/build-linux.sh`. Expected: three DLLs listed, no errors.
- [ ] **Step 4: Commit** `feat(config): RadialOnPanel key, default off`.

### Task 2: Publish "mod is sending LB/RB"

**Files:**
- Modify: `BioshockVR/Input/InputHook.cpp` (end of `FillFromPad`, just before `out->Gamepad.wButtons = btn;`; new accessor beside `Input_WeaponWheelHeld()`)
- Modify: `BioshockVR/Input/InputHook.h` (beside `Input_WeaponWheelHeld()`)

**Interfaces:**
- Produces: `bool Input_RadialHeld();` true when the last synthesised pad state had `XI_LSHOULDER` or `XI_RSHOULDER` set.

- [ ] **Step 1: Add `static volatile long g_radialHeld = 0;`, set it with `_InterlockedExchange` from `(btn & (XI_LSHOULDER | XI_RSHOULDER)) != 0` immediately before `out->Gamepad.wButtons = btn;`, and implement `Input_RadialHeld()` returning `g_radialHeld != 0`.** Comment: final bits, so the two-handed-grip and `TwoHandBlockRadial` suppression are already applied.
- [ ] **Step 2: Build.** `tools/build-linux.sh`, expected success.
- [ ] **Step 3: Commit** `feat(input): publish synthesised LB/RB hold`.

### Task 3: Detector, logs, diagnostic headset cycle

**Files:**
- Modify: `BioshockVR/Game/GameState.cpp` (beside `GameState_PanelMovieUp()`)
- Modify: `BioshockVR/Game/GameState.h` (beside `GameState_PanelMovieUp()`)
- Modify: `BioshockVR/Render/Hooks.cpp` (one call in Present, next to `const bool paused = GameState_Paused();`)

**Interfaces:**
- Consumes: `g_cfg.radialOnPanel` (Task 1), `Input_RadialHeld()` (Task 2), `GameState_Paused()`, `GameState_AnchorMovieUp()`, `GameState_FollowMovieUp()`, `CameraHook_Starved()`.
- Produces: `void GameState_TickRadialPanel();` (call once per Present), `bool GameState_RadialPanelUp();`, `bool GameState_PanelRouteUp();` returning `GameState_PanelMovieUp() || GameState_RadialPanelUp()`.

- [ ] **Step 1: Implement `GameState_TickRadialPanel()`.** Raw condition: `radialOnPanel && Paused && Input_RadialHeld() && !AnchorMovieUp && !FollowMovieUp && !CameraHook_Starved()`. Debounce with a run counter: flip the published `volatile long g_radialPanel` only after the raw value differs from it for 12 consecutive ticks. On each flip log `>>> RADIAL PANEL ON` / `OFF` followed by `paused=%d held=%d starved=%d`. Separately, log `>>> RADIAL PANEL: starved, flat fallback` once on the rising edge of `radialOnPanel && Paused && Input_RadialHeld() && CameraHook_Starved()`.
- [ ] **Step 2: Implement `GameState_RadialPanelUp()` and `GameState_PanelRouteUp()`; declare all three in `GameState.h`.** No consumer uses `PanelRouteUp` yet.
- [ ] **Step 3: Call `GameState_TickRadialPanel()` once per Present in `Hooks.cpp`, next to the `paused` read.**
- [ ] **Step 4: Build.** `tools/build-linux.sh`, expected success.
- [ ] **Step 5: Deploy for cycle 1.** Game closed (`pgrep -f BioshockHD.exe` empty). Copy `build-linux/BioshockVR.dll` into `Build/Final`, set `RadialOnPanel=1` in the game's `BioshockVR.ini` (routing is not wired yet, so nothing visible changes).
- [ ] **Step 6: Headset cycle 1 (user).** Load a save, open the weapon radial and the plasmid radial 3 to 5 times each, some quick taps, some held 2 seconds; once with a two-handed grip at the barrel.
- [ ] **Step 7: Read the log.** Pass when: `dllmain build:` shows the new stamp; config echo shows `RadialOnPanel 1`; one `RADIAL PANEL ON`/`OFF` pair per held open and none for quick taps or the two-handed grip; no ON during ordinary play; while ON, no `MENU SCREEN ON (camera starved` and `EYEQ: depth min=1 max=1`. If the camera starves while the radial is open, stop and report: the spec's approach 2 replaces Task 4.
- [ ] **Step 8: Commit** `feat(gamestate): radial panel detector, diagnostic`.

### Task 4: Route the radial onto the panel, feature headset cycle

**Files:**
- Modify: `BioshockVR/Render/Hooks.cpp` (`ordinaryMenu`: replace `!GameState_PanelMovieUp()`)
- Modify: `BioshockVR/Hud/DrawHook.cpp` (HUD gate `wantOpen`: replace `GameState_PanelMovieUp()`)
- Modify: `docs/modules/hud.md` (one paragraph under *Other responsibilities* naming `GameState_PanelRouteUp()` as the panel-route owner)

**Interfaces:**
- Consumes: `GameState_PanelRouteUp()` (Task 3).

- [ ] **Step 1: In both call sites use `GameState_PanelRouteUp()` in place of `GameState_PanelMovieUp()`.** Update the adjacent comments to say a radial held over a paused world takes the same route as a panel screen.
- [ ] **Step 2: Add the hud.md paragraph.**
- [ ] **Step 3: Build.** `tools/build-linux.sh`, expected success.
- [ ] **Step 4: Deploy** `BioshockVR.dll` (game closed), `RadialOnPanel=1` stays set.
- [ ] **Step 5: Headset cycle 2 (user).** Open both radials several times and select items with grips and with bumpers. Report: world 3D, frozen and desaturated behind the radial; radial centred and readable; selection works; no flicker, no doubled radial. Then the regression route: main menu, load, combat, crate, vending machine, Little Sister rescue, pause.
- [ ] **Step 6: Read the log.** Pass when: `RADIAL PANEL ON` coincides with `HUD GATE OPEN` and no `MENU SCREEN ON (paused drawmenu)` during the open; vending machine and pause still log their usual routes; `EYEQ: depth min=1 max=1`.
- [ ] **Step 7: Commit** `feat(hud): radial on HUD panel behind RadialOnPanel`.
