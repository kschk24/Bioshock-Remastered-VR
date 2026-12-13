# Radial on the HUD panel, world in stereo behind it

Status: design approved 2026-12-13. Not implemented.

## Goal

Opening the weapon or plasmid radial currently pauses the game and the mod
switches to the flat route: the whole composed frame, world and radial
together, is shown as one mono quad. The world behind the radial is lost.

Wanted: the radial sits on the head-locked HUD panel, centred like the health
and EVE bars, and the world behind it stays a **stereo** image, frozen (the game
is paused) and desaturated (the game does that itself while the radial is up).

Scope: the radial only. Pause, map, machines and pop-ups keep their current
routes. Widening the scope is a later, separate change.

## Facts this design rests on

- The radial is **not a separate Flash movie**. During ordinary play the single
  playing movie reports `HUDRadial.swf` at `+0x40` and `HUDPC.swf` at `+0x4C`,
  and opening the radial does not change the stack. Name matching
  (`PanelMovies`, `AnchorMovies`) therefore cannot tell "radial open" from
  "ordinary HUD". This is also why `dist/BioshockVR.ini` forbids naming
  `HUDRadial` in those lists.
- `GameState_RadialOpen()` (input context `RadialActive`) is **inert**: the
  context scan has never locked (`GameState.h`, *THE SCAN HAS NEVER LOCKED*).
  It must not be used, and no heuristic may stand in for it.
- `GameState_Paused()` (`Level.Pauser`) is reliable. The radial pauses
  (`MENU SCREEN ON (paused drawmenu)` in the log on every open).
- The mod itself synthesises LB/RB for the radial: in `FillFromPad`,
  `radialOpen = gripLOn || gripROn || bumper` (grip past `GripThreshold` with
  hysteresis, or a Steam Frame bumper).
- `PanelMovies` already implements the wanted presentation for named screens:
  `Hooks.cpp` drops the flat route (`!GameState_PanelMovieUp()` in
  `ordinaryMenu`), and the HUD gate in `DrawHook.cpp` stays open while paused
  (`wantOpen = GameState_PanelMovieUp() || ...`).
- `ViewHeldForUi()` in `CameraHook.cpp` already holds the view while paused, so
  head and gun motion do not move the world behind a paused screen.

## Design

### 1. Detection: `GameState_RadialPanelUp()`

True when all of these hold:

1. `g_cfg.radialOnPanel` is set (new INI key `RadialOnPanel`, default `0`).
2. `GameState_Paused()`.
3. The mod is currently holding LB or RB for the player. `InputHook.cpp`
   publishes this as an interlocked flag set from the final LB/RB bits at the end of `FillFromPad`, after the two-handed-grip suppression
   (`Input_RadialHeld()`), so no other module re-derives grip thresholds.
4. Neither an anchor nor a follow screen is up (`AnchorMovies` /
   `FollowMovies` do not match). Named screens keep their routes.
5. The camera is not starved (see *Failure mode*).

Hysteresis: the combined state must hold for 12 consecutive evaluations before
it switches either way, the same count the HUD gate uses, so a grip tap or a
one-frame pause flip cannot flicker the route.

Every switch logs `>>> RADIAL PANEL ON` / `>>> RADIAL PANEL OFF` with the
values of the three inputs, so a log can be lined up with what the tester saw.

Known edge: pausing by another route (Menu button) while a grip is squeezed
shows that menu on the panel route for as long as the grip stays held. Accepted.

### 2. Routing

`GameState_RadialPanelUp()` joins `GameState_PanelMovieUp()` at the two places
that decide presentation, and nowhere else:

- `Hooks.cpp`, `ordinaryMenu`: `!GameState_PanelMovieUp() && !GameState_RadialPanelUp() && (...)`.
- `DrawHook.cpp`, HUD gate: `wantOpen = GameState_PanelMovieUp() || GameState_RadialPanelUp() || ...`.

To keep one owner, both call sites read a single helper,
`GameState_PanelRouteUp()`, returning the OR of the two. The existing
`PanelMovies` behaviour is unchanged.

Expected result: stereo projection layer with the frozen, game-desaturated world
plus the radial on the HUD quad at `HudWidthDeg`.

### 3. Failure mode: fail closed

If `CameraHook_Starved()` is true (no view for more than 250 ms), the game is not
rendering a world and there is no stereo pair to show. Detection term 5 then
forces the predicate false, the flat route takes over exactly as today, and the
mod logs `>>> RADIAL PANEL: starved, flat fallback` once per open.

### 4. Config

`RadialOnPanel` in `Core/Config.cpp` and `dist/BioshockVR.ini`, default `0`,
with a config echo line. The INI comment follows the no-dashes rule for
user-facing text.

## Test plan

One change per headset cycle. Check the `dllmain build:` stamp first, every time.

**Cycle 1, diagnostic only (no visible change).** Build with the detector and its
log lines but without the routing change. Tester opens each radial 3 to 5 times,
briefly and held. Read from the log:

- `RADIAL PANEL ON/OFF` lines line up with each open and close, and none fire
  during ordinary play.
- While the radial is open, the camera is not starved and stereo pairs keep
  coming (`EYEQ: depth min=1 max=1`, no `MENU SCREEN ON (camera starved)`).

If the camera starves while the radial is open, stop: approach 2 (freeze-frame
snapshot of the last stereo pair) replaces this design.

**Cycle 2, feature (`RadialOnPanel=1`).** Tester checks in the headset:

- The world stays 3D, frozen and desaturated behind the radial.
- The radial is centred in view on the HUD panel and readable.
- Selecting weapons and plasmids still works with both grips and bumpers.
- No flicker on open or close, and no doubled radial (flat picture plus panel).

Regression route after cycle 2: main menu, load, combat, crate, vending machine,
Little Sister rescue, pause.

## Out of scope

- Other screens (pause, map, machines, pop-ups).
- A live (unpaused) world behind the radial.
- Placing the radial at the hand or world-locking it.
- Re-sizing the radial separately from `HudWidthDeg`.
