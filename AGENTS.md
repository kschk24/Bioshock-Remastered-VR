# AGENTS.md: this fork

Personal fork of katsanva/Bioshock-Remastered-VR (itself a fork of BioVRDev's
BioshockVR). Played on the GOG build (pre-Legacy-update, ChangeNumber 122872)
through Lutris + Proton 11.0 + SteamVR on Linux, with a Steam Frame headset.

**Read `CLAUDE.md` first.** It holds the upstream project's rules (context
ladder, graveyard, test loop, style) and every one of them applies here. This
file only adds what the fork is for and how it is worked on Linux.
**`CONTEXT.md` is the glossary.** Use its terms (screen, route, panel page,
pinned panel, radial, held view vs paused, sleeves, hand lock, settle).

## What this fork is for

Get the game's screens out of the flat full-screen picture and into the 3D
world, without the world disappearing behind them. In order of arrival:

1. **Radial on the panel** (`RadialOnPanel`): the weapon and plasmid radial
   takes the panel route. The world stays 3D, paused and desaturated behind it.
2. **Live view behind screens**: behind the radial and every panel page the
   head and hands keep tracking and the sleeves stay hidden; only game time is
   paused. Screens on other routes still hold the view.
3. **Hand radial** (`RadialOnHand`): the radial stands beside the hand that
   opened it, upright, facing the head, on the inside towards the other hand.
4. **Panel pages** (`PanelMovies`): the map, pause menu, vending machine
   (`craftingstationPC`, shared with U-Invent) and in-game manual take the panel
   route.
5. **Pinned panel** (`PanelWorldLock`, `PanelWidth`, `PanelDistance`): a panel
   page is fixed in the room where it opened, so the player can look away.
6. **Whole panel pages** (`PanelTextured`): a panel page's textured frame,
   tabs and backgrounds go onto the panel too, not just its vector parts.
7. **Crosshair dot** hidden behind any paused screen or panel route.
8. **Hand fixes**: settle timer underflow (invisible hand after a weapon
   switch); stale camera reference and never-reset first try in the hand
   probe (several seconds of static sleeves after every level change or load).
9. **Steam Frame bindings** and the **Linux cross-build**.

Every feature ships default-off in `dist/BioshockVR.ini` (upstream rule) and is
switched on in the tester's own ini.

Open and planned work lives in `backlog/` (Backlog.md CLI; see the
Backlog.md Workflow section below). The design history of
items 1 to 3 is `docs/superpowers/specs/` and `docs/superpowers/plans/`.

## Linux workflow

- **Build:** `tools/build-linux.sh` (clang-cl targeting i686-pc-windows-msvc,
  lld-link, MSVC CRT and SDK from `xwin` in `~/.xwin`, OpenXR headers from
  `/usr/include/openxr`). Output in `build-linux/` (git-ignored): the mod,
  `dxgi.dll` and the shim. About 13 s. MinGW does not work: the source uses
  MSVC `__try`/`__except`.
- **Game folder:**
  `~/Games/gog/bioshock-remastered/drive_c/GOG Games/BioShock Remastered/Build/Final`
- **Deploy:** copy `build-linux/BioshockVR.dll` there only while the game is
  closed. Check with `pgrep -f '^C:.*BioshockHD\.exe'`; a bare
  `pgrep -f BioshockHD.exe` matches the checking shell itself. Never kill the
  game; ask the tester to quit.
- **Tester ini** is CRLF. Edit with care, keep `\r\n`, and back it up as
  `BioshockVR.ini.bak-<what>` before a routing change.
- **Log:** `logs/BioshockVR.log` in the game folder, rewritten every launch.
  Read it the moment the tester quits; a relaunch destroys it. First line to
  check: `dllmain build:` must carry the new build time.
- **Never make `openvr_input/actions.json` read-only.** The shim rewrites it
  every launch; read-only kills all controller input.
- The official 1.0.3a files are backed up in `vr-backup-1.0.3a/` in the game
  folder.

## Working with the tester

The tester is the repo owner, plays in the headset and is not a programmer.
One headset cycle at a time: say what changed, whether it is visible or only
diagnostic, and exactly what to try and look for. Ask only what they saw. Their
words go into the code comment that explains the fix.

Facts learned the hard way in this fork:

- The radial is drawn by the ordinary HUD movie, so no screen name can route
  it; it is detected as a held radial button over a paused game. A **tap** only
  draws the weapon; only a **hold** opens the radial.
- Game screen names come from the live log (`FLASHGUI:` lines), never from
  the game's file list: the vending machine is `craftingstationPC`, not
  `vendingStation`.
- Function-static "first time" flags and references survive a level change.
  Two hand bugs were exactly that. Anything that must reset per level belongs
  at file scope and in a reset function.
- Elapsed-time math on `GetTickCount()` must not go negative when a stamp is
  taken after `now`.

## Releases

**No release without a headset test.** The exact zip being published must have
passed the full route in the headset, reported by the tester. CI only ever
creates drafts. Procedure: the `cut-release` skill.

## Commits

Conventional commits, caveman style, author email from the repo owner's git
config, ending with the `Co-Authored-By` trailer. One feature per commit,
after its headset cycle passed.

<!-- BACKLOG.MD GUIDELINES START -->
<CRITICAL_INSTRUCTION>

## Backlog.md Workflow

This project uses Backlog.md for task and project management.

**For every user request in this project, run `backlog instructions overview` before answering or taking action.**

Use the overview to decide whether to search, read, create, or update Backlog tasks.

Use the detailed guides when needed:
- `backlog instructions task-creation` for creating or splitting tasks
- `backlog instructions task-execution` for planning and implementation workflow
- `backlog instructions task-finalization` for completion and handoff

Use `backlog <command> --help` before running unfamiliar commands. Help shows options, fields, and examples.

Do not edit Backlog task, draft, document, decision, or milestone markdown files directly. Use the `backlog` CLI so metadata, relationships, and history stay consistent.

</CRITICAL_INSTRUCTION>
<!-- BACKLOG.MD GUIDELINES END -->
