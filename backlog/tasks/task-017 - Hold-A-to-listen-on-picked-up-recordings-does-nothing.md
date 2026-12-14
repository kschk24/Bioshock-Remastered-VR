---
id: TASK-017
title: Hold A to listen on picked-up recordings does nothing
status: Done
assignee: []
created_date: '2026-12-14 16:01'
updated_date: '2026-12-14 17:17'
labels: []
dependencies: []
ordinal: 18000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tester, 2026-12-14: 'when you pick up a recording it says you can hold a to listen to it, that doesnt work either, we should add that if it wont break anything.'

Ground truth from the game's own config (Steam Build/Final DefUser_int.ini, [Default] context):
XENON_A=Use | onRelease UseStopped | TopMovieFunction APressed | LogsPlaybackButtonPressed | onHold LogsPlaybackButtonHeld | onRelease LogsPlaybackButtonReleased
So the listen handlers ride the game's A button, and the tester's ControllerLayout=0 maps their physical A to XENON_A (aUse = s.a), the same button that picks things up -- which works, so the button reaches the game. The question is why the hold chain does not fire, or fires and nothing plays.

ARMED 17:01 in the same diagnostic build (MenuPadProbe=1 in the tester Steam ini): the mod now logs face-button edges at the synthesis exit -- 'PADBTN: A down' / 'PADBTN: A up after N ms' -- so one pickup with a held A proves whether a held A left the mod. Read-only.

Verdict tree:
- PADBTN shows a held A (hundreds of ms) and nothing plays -> the game received it; next cycle hunts the game side (which input context is live during the hint, whether TopMovieFunction APressed reaches the HUD movie, whether the Legacy exe's LogsPlayback path differs).
- No PADBTN A edges while the tester is sure they held A -> the mod drops A in that moment (layout/chord/radial gating) -- fix in the mod.

Note: the tester asked for the FEATURE ('add that'). This cycle only measures; the fix lands once the verdict is in. Related: TASK-015 (same lore/messages screen family, scroll axis dead).
<!-- SECTION:DESCRIPTION:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
RESOLVED in the combined run: hold-A listening works, PADBTN logged the A edges (down/up after ~100-112 ms). Same story as TASK-015: earlier failure on the pre-audit 14:02 build, not reproducible on the combined build. The tester's feature ask is satisfied by the existing binding; no code change needed. Closing.
<!-- SECTION:NOTES:END -->
