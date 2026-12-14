---
id: TASK-005
title: Put the Hacking screen's Bink background on the panel
status: In Progress
assignee:
  - '@claude'
created_date: '2026-12-14 09:28'
updated_date: '2026-12-14 18:24'
labels:
  - screens-in-the-world
dependencies:
  - TASK-001
ordinal: 5000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Hacking screen's interface (HackingPC.swf) already takes the panel route, but its background is a Bink video (HackingBGbots.bik) that draws outside PanelTextured's reach - earlier rounds point at it landing before the composite boundary, so it stays full-screen in the eye image while the hack UI floats on the panel.

First step is diagnostic and ini-only: move Hacking from the tester's PanelMovies to AnchorMovies for one run, so the already-built ANCHOR TEX probe logs the Bink's texture size and whether it draws before or after the composite boundary. The fix follows from that finding - likely extending the panel capture to the pre-boundary Bink draw, scoped by texture size while Hacking is up.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Log shows ANCHOR TEX lines for the Bink draw (texture size, before/after the boundary)
- [ ] #2 Hack background on the panel, eye image free of the full-screen video
- [ ] #3 Other screens unaffected
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
CORRECTION 2026-12-14 18:45: the earlier resume note said AC #2/#3 would be verified in the combined run -- the combined run happened (18:03-18:10) but the tester did NOT reach a hacking minigame ('havent tested yet'). AC #2 and #3 remain UNVERIFIED. Next time the tester hacks something, the log carries the verdict (ANCHOR TEX / BINK DRAW lines).

2026-12-14: TASK-018 found the black world behind Bink pages = engine ClearRenderTargetView(backbuffer, black) after the composite. PanelLiveWorld=1 (c65ed8a on vibe/legacy-diag-cycle2) skips it on all PanelMovies pages incl. Hacking. Tester has it on; hacking not yet reached in-game. Check log for 'BB CLEAR: ... AFTER the composite ... SKIPPED' while hacking.
<!-- SECTION:NOTES:END -->

## Comments

<!-- COMMENTS:BEGIN -->
created: 2026-12-14 16:12
---
2026-12-14 (resume, Steam Legacy lineage): WIP 53afb37 finished. PanelBinkTex now takes a LIST of square video-texture widths ("1080,512") - single number still works - so the hacking Bink (1080, GOG-measured) and the commentary tapes' unmeasured DC_*.bik can both be captured. Capture mechanism root-caused and complete: pre-boundary Bink draw redirected into the HUD target whenever a panel page is up (not gated on boundary state), backbuffer treated as capture host while a panel page is up (world paused -> no scene votes -> no composite detected), texOk excludes Bink-sized textures, hkDraw rebinds game RTs after the redirected draw. Build passes (build-linux). AC #2/#3 not headset-verified yet: the combined run with vibe/legacy-diag-cycle2 verifies; tester ini needs Hacking in PanelMovies and PanelBinkTex=1080.
---
<!-- COMMENTS:END -->

## Notes

2026-12-14 10:34 diagnostic (Hacking in AnchorMovies): the ANCHOR TEX probe
named the Bink draw - a 4-vertex quad sampling a 1080x1080 fmt 28 texture into
the 2750x2850 scene RT, BEFORE the composite boundary. AC #1 met.

2026-12-14 10:37 build: new PanelBinkTex ini key (default 0). While a panel page
is up, the pre-boundary draw sampling a PanelBinkTex-wide square texture is
redirected into the HUD capture (lazy clear so the later boundary clear does
not wipe it), and hkDraw rebinds the game's render targets right after the
draw so mid-pass world rendering continues on the scene RT. Tester ini:
Hacking back in PanelMovies, PanelBinkTex=1080, backups .bak-hacking-diag and
.bak-binkfix. Expect `>>> PANEL BINK: captured pre-boundary video draw
1080x1080 fmt 28` in the log.

2026-12-14 10:39 round (10:37 build): capture FIRED ("PANEL BINK: captured
pre-boundary video draw 1080x1080 fmt 28", every 3s while the hack was up; the
screen routed to the panel; PanelBinkTex 1080 echoed) but the tester reports it
still did not work. No post-boundary 1080 draw anywhere in the log (no PANEL
TEX line for 1080x1080), so the eye's video is not a post-boundary copy.

Suspects: a second Bink draw on another lane (DrawIndexed - the capture only
matches plain Draw, and the old ANCHOR TEX probe deduped by texture size, so a
second indexed copy was invisible to it), or the video reaching the eye by a
different path entirely. Cannot distinguish the old probe's two 2750x2850 RTs
(scene vs backbuffer - same size, only pointers differ).

10:44 build: BINK WATCH diagnostic added - while a panel page is up and the F3
frame dump is armed, every draw sampling the PanelBinkTex-sized square texture
is logged with its lane, RT pointer, whether that RT is the backbuffer, and
whether the capture took it. Also fixed the stale "Numpad 9" log message (the
key has been F3 for months). No behavior change; awaiting the F3-during-hack
run. What exactly the tester saw (video still in the eye? video on the
panel?) is still unconfirmed.

2026-12-14 11:19 run (11:13 build) F4 dumps, root cause chain complete:
- eye0/cap0 (normal play): eye = 3D world, cap = HUD bars. Baselines sane.
- eye1 (hack open): full hack UI in the EYE, black background, no video, no
  world. cap1 (hack open): the Bink video frame (gears) IN THE CAPTURE.
So the video capture works (earlier !g_hudHost gate was frame-order dependent;
now it captures every frame while a panel page is up). Remaining bug: during
the hack the world is paused -> no geometry votes -> SceneLeader() null ->
composite boundary never detected -> g_hudHost null -> the UI capture branch
(g_curRT == g_hudHost) never fires -> the interface stays full-screen in the eye.

11:22 build: while GameState_PanelMovieUp() and the draw targets the
BACKBUFFER, treat the backbuffer as the capture host (lazy clear included);
world composite still excluded via the RT-bind / eye-sized texOk checks; the
Bink-sized texture is excluded from texOk (owned by the PANEL BINK branch).
F4 now writes numbered dumps (cap0/eye0, cap1/eye1, ...). Awaiting run.
