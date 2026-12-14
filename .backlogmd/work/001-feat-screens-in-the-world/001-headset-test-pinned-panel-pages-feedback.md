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
