---
id: TASK-024
title: 'Comment on katsanva''s PR #10: suggest MenuViewportX/Y write'
status: In Progress
assignee: []
created_date: '2026-12-14 19:07'
updated_date: '2026-12-14 19:44'
labels:
  - upstream
milestone: m-1
dependencies: []
priority: low
ordinal: 25000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Public comment on katsanva's PR #10, posted under the tester's own account: suggest the DLL also writes MenuViewportX/Y = the buffer size, because on Legacy the main menu renders wrong at 640x480 when Setup.bat has not run. Include the measurement and offer the snippet. Short, no AI-trope phrasing, tester's AI note at the end. If #10 merges without the suggestion landing, a small follow-up PR off upstream main instead. Tester drafts and posts the comment themselves; this task covers drafting the text and the snippet.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Comment suggests writing MenuViewportX/Y = buffer size, with the measurement and a snippet offer
- [x] #2 Short, no AI-trope phrasing, tester's handwritten AI note at the end
- [ ] #3 If #10 merges without it, follow-up PR off upstream main is tracked
<!-- AC:END -->

## Comments

<!-- COMMENTS:BEGIN -->
created: 2026-12-14 19:26
---
DRAFTED 2026-12-14. Target confirmed: BioVRDev/Bioshock-Remastered-VR PR #10, katsanva, 'Set WindowDisplayMode so the configured resolution is used', state OPEN, branch fix/window-display-mode. The PR's SyncGameIni writes the windowed+fullscreen viewport pairs but NOT MenuViewportX/Y; only the new Setup.bat powershell line writes the menu pair. Gap: hand-edited ini or DLL-only users still get a wrong main menu. PR comment draft (tester reviews, posts under own account):

===== PR COMMENT DRAFT =====
Found one more key while testing this on the Steam Legacy exe: [WinDrv.WindowsClient] MenuViewportX/Y.

Ships at 640x480, and with WindowDisplayMode=0 the main menu renders wrong inside the portrait buffer (squashed/stretched, in-game is fine). Setup.bat covers it, but SyncGameIni writes the other two viewport pairs, so if someone sets the ini by hand the menu stays broken. Measured on Steam Legacy, 2750x2850 buffer: 640x480 menu = wrong, menu keys = buffer size = correct. My GOG ini already had it at the buffer size, which is why GOG never showed it.

I added it next to the viewport writes in my fork:

```cpp
WriteInt(path, kSecWin, "MenuViewportX", g_cfg.resX);
WriteInt(path, kSecWin, "MenuViewportY", g_cfg.resY);
```

Same pair Setup.bat already writes, so it just closes the hand-edit path. Happy to open a small PR if you'd rather take it that way.

AI note per repo policy: drafted with AI assistance, measured and verified by me in the headset.
===== END DRAFT =====

If #10 merges first: small follow-up PR off upstream main with the two WriteInt lines + a line in packaging.md. TASK-024 covers tracking that; do not close until the comment (or follow-up PR) lands.
---

created: 2026-12-14 19:35
---
DRAFT REVISED 2026-12-14 (option 2: hand-edit is the whole Linux audience, not a corner case). Setup.bat's ini step is pure PowerShell (Add-Type P/Invoke), so under Proton/Lutris it cannot run — every Linux player hand-edits, and the repo documents no manual path. Current PR comment draft (tester reviews, posts under own account):

===== PR COMMENT DRAFT v2 =====
Found one more key while testing this on the Steam Legacy exe: [WinDrv.WindowsClient] MenuViewportX/Y.

Ships at 640x480, and with WindowDisplayMode=0 the main menu renders wrong inside the portrait buffer (squashed/stretched, in-game is fine). Setup.bat writes it, but SyncGameIni doesn't — and on Linux the setup step can't run at all, because its ini writes go through PowerShell, which doesn't exist under Proton/Wine. Linux players edit the ini by hand, and for them the menu stays broken. Measured on Steam Legacy, 2750x2850 buffer: 640x480 menu = wrong, menu keys = buffer size = correct. My GOG ini already had it at the buffer size, which is why GOG never showed it.

I added it next to the viewport writes in my fork:

```cpp
WriteInt(path, kSecWin, "MenuViewportX", g_cfg.resX);
WriteInt(path, kSecWin, "MenuViewportY", g_cfg.resY);
```

Same pair Setup.bat already writes, so the DLL covers the setups the bat can't reach. Happy to open a small PR if you'd rather take it that way.

AI note per repo policy: drafted with AI assistance, measured and verified by me in the headset.
===== END DRAFT =====

v1 is in the earlier comment; v2 replaces it. Fallback unchanged: if #10 merges first, small follow-up PR off upstream main with the two WriteInt lines + a packaging.md note.
---

created: 2026-12-14 19:37
---
FINAL DRAFT (suggestion-block form, verified against katsanva/fix/window-display-mode fetched 2026-12-14): his WriteInt(path,sec,key,val), kSecWin and g_cfg.resX/Y match ours, snippet drops into his SyncGameIni if-block cleanly. Post as a review comment on the PR's Files changed tab, BioshockVR/Game/GameIni.cpp, anchored on the line 'WriteInt(path, kSecWin, "FullscreenViewportY", g_cfg.resY);' — use 'Start a review' then submit as Comment if the Commit-suggestion button does not appear on a single comment. Body: intro naming MenuViewportX/Y + 640x480 symptom + Linux/PowerShell reason + measurement (2750x2850, GOG had buffer size already), then a ```suggestion block that repeats the anchored FullscreenViewportY line and adds the MenuViewportX/Y pair with a comment in his file's style, closing line 'DLL covers the setups the bat can't reach', AI note at the end. Full text in this task's parent session transcript; core suggestion block:

WriteInt(path, kSecWin, "FullscreenViewportY", g_cfg.resY);

// MENU. A third pair the front end reads. Left at 640x480 the main
// menu renders wrong inside the portrait buffer -- MEASURED on Steam
// Legacy (2026-12-14); the GOG ini had it at the buffer size already.
WriteInt(path, kSecWin, "MenuViewportX", g_cfg.resX);
WriteInt(path, kSecWin, "MenuViewportY", g_cfg.resY);

Remaining: tester reviews + posts (AC#2), then check AC#2/#3 on outcome. Fallback unchanged: follow-up PR off upstream main if #10 merges first.
---

created: 2026-12-14 19:44
---
POSTED 2026-12-14: tester submitted the review comment with the ```suggestion block on GameIni.cpp R204 of BioVRDev/Bioshock-Remastered-VR#10 (katsanva, fix/window-display-mode). Suggestion rendered as 'Suggested change' in preview before submit. AC#1 and AC#2 done. AC#3 stays open until #10's outcome is known: if it merges without the MenuViewportX/Y write, open the follow-up PR off upstream main.
---
<!-- COMMENTS:END -->
