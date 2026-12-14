---
id: TASK-015
title: Menu scroll dead in pause menu lore section (right stick)
status: Done
assignee: []
created_date: '2026-12-14 15:53'
updated_date: '2026-12-14 17:17'
labels:
  - menus
  - input
dependencies: []
ordinal: 16000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tester, 2026-12-14 Steam Legacy session: in the in-game pause menu, the lore items section shows the hint 'right stick up and down' for scrolling, but pushing the right stick does nothing. Menus otherwise navigate fine (stick/dpad reach the section), so it is specifically the scroll axis.

Measured so far (log 16:46-16:52): PausePC.swf routes onto the HUD panel (FLASHGUI 'THIS SCREEN ON THE HUD PANEL'), pause state confirmed (DPAD menuUp=1 samples while in menu). InputHook.cpp ~line 1610 already forwards s.turnY to the synthesized pad sThumbRY while GameState_Paused() (menuUp), so the mod-side axis path exists in menus. The PAD 1 Hz samples in the menu window show no nonzero R axis, but sampling is too slow to prove the stick was pushed.

Open question: does the PC pause menu (PausePC.swf, controller hints shown) read XInput right-stick Y for the lore list scroll at all, or does it expect the mouse wheel / a look-axis path the mod suppresses (HeadAimMode=2 erases injected pitch)? Needs a live diagnostic: log the synthesized sThumbRX/RY while the tester pushes the right stick in that exact screen.

Fix shape if the axis path is right: deadzone/repeat handling for the Flash scrollbar, or forward the axis through another lane (synthetic key repeats / mouse wheel emulation) while that screen is up.
<!-- SECTION:DESCRIPTION:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
CYCLE 1 ARMED 17:00: same diagnostic build as TASK-012 cycle 2. New ini key MenuPadProbe (default 0, =1 in tester Steam ini): while a menu is up, the synthesized pad axes are logged at 200 ms (MENUPAD line: raw s.turnX/turnY -> pad RX/RY), because the 1 Hz PAD samples missed every push in the session that found the bug. Read-only. Tester instructions: pause menu -> lore items section -> push the right stick up and down, hold each direction about a second, several times; then quit. The log then answers: axis leaves the mod but the screen ignores it (game-side expectation, e.g. mouse wheel), or the axis never leaves (mod-side forwarding gap).

RESOLVED in the combined run (18:03-18:10, build 17:27): the lore screen scrolls and MENUPAD logged full-stick RY reaching the game (raw turnY -1.00 -> pad RY -32666). The mod-side forwarding path is proven end to end. The earlier failure (16:46 session, build 14:02:42) did not reproduce on the current build; no code change was needed. Closing.
<!-- SECTION:NOTES:END -->
