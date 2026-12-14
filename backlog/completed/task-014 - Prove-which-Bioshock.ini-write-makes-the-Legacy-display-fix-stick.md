---
id: TASK-014
title: Prove which Bioshock.ini write makes the Legacy display fix stick
status: Done
assignee: []
created_date: '2026-12-14 13:02'
updated_date: '2026-12-14 19:53'
labels:
  - needs-human-review
dependencies:
  - TASK-012
priority: low
ordinal: 15000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Steam Legacy (409710) needs WindowDisplayMode=0 and MenuViewportX/Y = buffer size in Bioshock.ini, or the eyes get a 2560x1440 strip with black bars (TASK-012). GameIni.cpp writes these keys twice: at startup (SyncGameIni -> WriteDisplayKeys) and at process exit (SyncGameIniAtExit, from DLL_PROCESS_DETACH). It works (verified 2026-12-14: launch 1 bars, launch 2 clean) but which write lands is unproven.

Facts measured so far:
- The mod is loaded on the game's first dxgi call, after the engine has read the ini, so no write can affect the current launch.
- The game rewrites Bioshock.ini during STARTUP, about 6 s after dllmain and before the backbuffer is created (mtimes 13:53:01 and 13:59:28, key order changes). With mode 2 in memory it wrote back mode 2, 2560x1440, menu 640x480 over the mod's startup write.
- Launch 1 of build 13:56 (fresh mode 2 ini): ini mtime stayed at the mod's 13:57:21 write, nothing later, yet the next launch read mode 0. So either the game skipped its startup rewrite that time, or the exit write ran and Wine left mtime unchanged. Unknown.

Goal: know which write is load-bearing, then keep only that one (or keep both with the reason written down). The exit write runs under the loader lock, so dropping it if unneeded is the preferred outcome.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Log proves whether SyncGameIniAtExit runs on a normal quit under Proton
- [ ] #2 Known whether the game's startup rewrite of Bioshock.ini happens every launch or only when in-memory values differ
- [ ] #3 With only the kept write, a fresh mode-2 ini is clean by launch 2 (headset check)
- [ ] #4 Result documented; unneeded write removed or both kept with the reason in a code comment
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Diagnostic only, no behaviour change: log one line from SyncGameIniAtExit (entered, values written), and log in SyncGameIni the ini mtime + WindowDisplayMode read back once again ~10 s after startup (one-shot timer in InitThread, no per-frame work). Exit log survives only until next launch: read it right after quit.
2. Reset Steam Bioshock.ini to the .bak-1214 original (mode 2, 640x480). Launch, quit normally. Read log + ini before relaunch.
3. Variant runs, one per cycle: (a) exit write disabled by INI switch, (b) startup write disabled. Fresh ini each time. Count launches until clean.
4. Record result in docs/ENGINE-MAP.md or docs/modules/config.md and DECISIONS; remove the write that is not needed.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
RESOLVED 2026-12-14 by adopting upstream PR #10 (katsanva, merged into dev). Exit write (SyncGameIniAtExit) removed; the load-bearing write is the rewrite after the first wrong-sized backbuffer (Hooks.cpp DescribeOnce -> SyncGameIni), which lands after the game's own startup save. Kept DLL MenuViewportX/Y write. Headset 19:40 on a reset mode-2 ini: launch 1 wrong size, launch 2 2750x2850 and main menu right. AC #1/#2 moot (exit write gone).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Resolved by adopting upstream PR #10 (katsanva, WindowDisplayMode), merged into dev; no further work.

AC #1 (log proves SyncGameIniAtExit runs): MOOT — the exit write was removed with the PR #10 adoption, the question no longer exists.
AC #2 (startup rewrite every launch or only on drift): MOOT for the same reason; the load-bearing write is now the rewrite after the first wrong-sized backbuffer (Hooks.cpp DescribeOnce -> SyncGameIni), which lands after the game's own startup save regardless.
AC #3 (only kept write, fresh mode-2 ini clean by launch 2): MET — headset 19:40 on a reset mode-2 ini: launch 1 wrong size, launch 2 2750x2850 and main menu right.
AC #4 (result documented, unneeded write removed): MET — exit write removed; result documented in docs/modules/packaging.md ('The game also saves its ini a couple of seconds into startup, so the DLL writes a second time when the first backbuffer has the wrong size') and the WindowDisplayMode section there. Kept the DLL MenuViewportX/Y write.

The task's facts feed the PR #10 comment suggestion (TASK-024) and any follow-up PR on upstream.
<!-- SECTION:FINAL_SUMMARY:END -->
