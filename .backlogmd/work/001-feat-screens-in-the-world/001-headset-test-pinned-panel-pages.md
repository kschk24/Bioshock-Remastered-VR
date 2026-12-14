<!-- METADATA -->

```yaml
task: Headset test pinned panel pages
status: done
priority: 10
dep: []
assignee: ""
requiresHumanReview: true
expiresAt: null
```

<!-- DESCRIPTION -->

## Description

Test the 21:35 build: map (frame and tabs on the panel now), pause menu, vending machine, in-game manual, all pinned in the room with a live view; crosshair dot hidden behind them.

<!-- ACCEPTANCE -->

## Acceptance criteria

- [x] Map frame, tabs and content all on the pinned panel, no stray square or dark box
- [x] Pause, vending and manual pinned, usable, live head and hands
- [x] Crosshair dot gone while any of them is open, back after
- [x] Log shows PANEL PIN per open and the expected FLASHGUI panel lines
