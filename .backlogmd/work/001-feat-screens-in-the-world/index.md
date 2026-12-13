<!-- METADATA -->

```yaml
work: Screens in the world
status: in-progress
assignee: "claude"
```

<!-- DESCRIPTION -->

Move the game's screens (radial, map, pause, vending, in-game manual) out of the flat full-screen picture onto panels in the 3D world, with a live view behind them. Radial on panel and hand radial are committed; pinned panel pages, PanelTextured and the hidden crosshair dot are built and deployed but untested and uncommitted.

<!-- CONTEXT -->

Read AGENTS.md, CONTEXT.md and CLAUDE.md. Verification is a headset cycle: build with tools/build-linux.sh, copy BioshockVR.dll into the game folder while the game is closed, tester plays, read logs/BioshockVR.log (check the dllmain build stamp first). Tester ini is CRLF. Settings: RadialOnPanel, RadialOnHand (+RadialHand*), PanelMovies=ingamemanual;craftingstationPC;PausePC;Maps, PanelWorldLock, PanelWidth, PanelDistance, PanelTextured. Map test (21:20 build): map content on pinned panel OK, textured frame stayed full screen; PanelTextured is the fix for that.
