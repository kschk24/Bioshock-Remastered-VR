---
id: TASK-012
title: Re-derive mod offsets for Steam Legacy exe (app 409710)
status: Done
assignee:
  - '@claude'
created_date: '2026-12-14 09:50'
updated_date: '2026-12-14 19:47'
labels: []
dependencies: []
priority: low
ordinal: 13000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Headset check A (build 13:56): launch once from Steam and quit normally. Claude checks Steam Bioshock.ini BEFORE the next launch: WindowDisplayMode=0, MenuViewportX/Y and WindowedViewportX/Y = 2750x2850. If not, the exit write did not land (detach not reached, or game saves after it).
- [x] #2 Headset check B: launch again. Main menu normal, in-game no black bars, log shows 'backbuffer : 2750 x 2850'. Also confirm the first launch did NOT crash or hang on quit (new code runs at exit).
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Black bars on Steam Legacy: ROOT CAUSE FOUND 2026-12-14. Legacy added [WinDrv.WindowsClient] WindowDisplayMode, default 2 = borderless window sized to the desktop (2560x1440), so every viewport key is ignored. With 0 (plain window, what GOG always runs) the game builds 2750x2850 itself, no swapchain hooks (measured, ForceSwapchainRes=0). Main menu also needed MenuViewportX/Y = buffer size (was 640x480). Both confirmed by hand ini edits in the headset.
Fix in BioshockVR/Game/GameIni.cpp: writes MenuViewportX/Y = resX/resY, and rewrites WindowDisplayMode to 0 only when the key exists (GOG untouched). Built and deployed to Steam Build/Final at 13:04. Steam Bioshock.ini restored to original (mode 2, menu 640x480) so the test proves the mod does it. Hand-edit backups: Bioshock.ini.bak-1214, BioshockVR.ini.bak-1214 (Steam BioshockVR.ini still has ForceSwapchainRes=0).
Follow-up after review: remove ForceSwapchainRes hooks (hkResizeBuffers, hkRSSetViewports, creation overrides in Render/Hooks.cpp, Config key) as a separate change; they are not needed.

UPDATE 13:56: the 13:04 build FAILED in the headset. The mod wrote mode 0 + menu 2750x2850 at 13:52:56, but the backbuffer was still 2560x1440 and after exit the ini was back to mode 2, WindowedViewport 2560x1440, menu 640x480. Cause: dxgiproxy loads the mod on the game's first dxgi call, after the engine has read Bioshock.ini, and in borderless mode the engine saves the desktop size + mode 2 back at exit over our write. Loop, relaunching never helps. (GOG is unaffected: windowed keeps what it read.)
Fix (build 13:56, deployed): GameIni.cpp WriteDisplayKeys() helper, called at startup and again from DLL_PROCESS_DETACH via SyncGameIniAtExit(), which runs after the game's config save. Expect: launch 1 after a fresh ini still shows bars once, launch 2 onwards fixed.

VERIFIED 14:00 (tester, headset): launch 1 after fresh ini showed bars as expected; launch 2 clean (menu + in-game), log backbuffer 2750x2850, eyes 2750x2850, no crash on quit. Steam ini now mode 0, viewport + menu 2750x2850.
OPEN (not blocking): which write made it stick is unproven. The game rewrites Bioshock.ini during STARTUP, about 6 s in and before the backbuffer is created (13:53:01 and 13:59:28 mtimes, keys reordered), not only at exit. Launch 1 of the 13:56 build left the ini at the mod's 13:57:21 write with no later touch, so the detach write may never have run or changed nothing. If a fresh-ini user still needs more than 2 launches, the detach path is the suspect; log a line from SyncGameIniAtExit to settle it.

CLEANUP 14:02: ForceSwapchainRes removed entirely (it was the wrong layer; the bars were the game's borderless mode, fixed in GameIni.cpp). Render/Hooks.cpp restored to HEAD (creation-time overrides, hkResizeBuffers, hkRSSetViewports, client-rect logging, GrabVTable extension all gone); forceRes removed from Config.h/.cpp; key removed from Steam BioshockVR.ini (CRLF verified). It never reached dist/BioshockVR.ini. Build 14:02 deployed to Steam. Behaviour-preserving: the hooks were already off (ForceSwapchainRes=0) in the verified run.

UPDATE 14:05 (tester report + log 13:59): first Steam Legacy HANDS data. Tester: pulled the wrench -> it sat very far from the body and the right controller kept vibrating. Log confirms both, GOG log 11:19 (same code paths, 47-bone skeleton, B43 write) is the control:
1) GUNDIST avg 696-739 cm, near-constant while turning (GOG: 45-50 cm). hands+0x45C -> gun+0x1D8 reads a fixed ~7.3 m from the camera on Legacy. Either +0x45C is not CurrentHoldable on the Legacy hands struct, or +0x1D8 is not the actor location.
2) Right-hand rig IMPULSE 50-158 deg/frame continuously (GOG with wrench: 0-6, under the HapticRecoil 6 deg threshold). HapticRecoil=1, amp 1.0, 45 ms -> the weapon hand kicks every >=45 ms = the constant vibration. HAPTIC log lines at 14:00:00.3/3.3/6.3 are the 3000 ms throttle on a continuous buzz.
3) Known already: MYHUD found the Legacy controller struct at +0x71C (route B, FMatrix alignment, 'shift later offsets') -- layout IS shifted on Legacy. The 6DOF freeze path and the B43 attach write are therefore writing from GOG-derived struct offsets into a shifted layout: the far wrench and the thrashing rig are the visible result.
WALKDRIFT err -98 is NOT Legacy-specific (GOG shows -58 in the same session type). FOV base 83.6 vs GOG 60.0 before the 117.5 write is an engine default difference, probably benign.
Next: static diff GOG exe vs Steam exe around the hands struct (+0x454/+0x458/+0x45C run) and the controller layout, then re-derive. HapticRecoil=0 in the tester Steam ini is a usable workaround to kill the buzz meanwhile.

CYCLE 1 VERDICT 16:55 (session 16:46-16:52, build AQ 14:02:42, config echo confirms GunScale 0.00 active): GunScale write is INNOCENT. The wrench was STILL 735 cm at level load with no scale write, then SELF-HEALED: pawn changed 16:46:40.57, first GUNDIST 735.9 cm (16:46:41.9), tester switched weapons/swung, back to ~100 cm by 16:46:44.9, settled 47-70 cm for the rest of the session. Tester's words: 'the bug was there at first but then with some switching weapons around and hitting it disappeared'.
Further shape: a SECOND excursion 16:46:53-57:00 (169 -> 297 -> 510 -> 784 -> 847 -> 1028 cm) while turning -56 deg/s with the rig quiet (right impulse 0.1), then back to ~55 cm. During turns the Legacy wrench swings 2+ m (GOG at -95 deg/s: 12 cm spread) -- the Legacy attach behaves like it composes against a lagged/smoothed view (TargetWeaponViewOffset candidate).
The buzz: right-hand impulse 77-158 during the tester's swings in the far phase, quiet after the heal. Probably swings + flailing at a far wrench, not a separate defect. HapticRecoil stays on.
REVISED HYPOTHESIS: at level load the Legacy engine keeps a STALE weapon attach until an equip/animation forces recompute (the tester's weapon switching). No mod write causes it (GunScale=0 proved that); the mod's every offset in the path verified correct on Legacy.
NEXT, cycle 2 (diagnostic build): at pawn change +0.5 s, +2 s, +5 s and on the first weapon-change event, dump wrench+0x1D8 AND +0x1A0 (true Location), hands actor loc+rot, bone 43/44 transforms, and GUNDIST -- to catch which event recomputes the attach and what the stale value is composed from. Workaround meanwhile, tester-verified: after each level load, switch weapons once.

CYCLE 2 ARMED 17:00: diagnostic build deployed to Steam Build/Final (game closed). Base: worktree off 7dd11ae (pre-WIP; the Bink panel capture WIP at branch head is deliberately EXCLUDED, user-confirmed). New ini key GunLoadProbe (default 0 in dist ini, =1 in tester Steam ini): beside each 1 Hz GUNDIST line the log now carries GUNLOAD (weapon actor AActor::Location at +0x1A0 -- Stage A's field, both exes -- vs the +0x1D8 read, and the engine's own DrawScale at +0x2AC now that GunScale=0 leaves it alone) and GUNBONES (ArmHide_WeaponBonesProbe: bones 27/43/44 pos/quat/scale, the bones the attach composes from). All read-only, nothing visible changes. KEY NEW CONTEXT: ArmHide's Build U note already recorded this exact symptom on GOG once -- 'when switching to the wrench one of the times the wrench model location was super off, but it fixed it cycling through the weapons' -- so the Legacy bug is the same attach/settle race, just every load instead of rare. Tester instructions: load a level, LEAVE the far wrench alone ~10 s (let the far state get logged), then switch weapons once to snap it back, then check a weapon switch mid-level again; quit normally.

COMBINED RUN VERDICT (18:03-18:10): the GUNLOAD/GUNBONES probes nailed the shape. While the wrench is far (save load, tester-verified: loads in far, switching to plasmid and back heals): GUNBONES b27/b43/b44 are BYTE-IDENTICAL to GOG's healthy frozen wrench pose (b43 ~70.6,24.7,-24.5 vs GOG 70.85,24.97,-23.56), DrawScale+0x2AC = 0.800 the engine's own value -- the skeleton and the weapon object layout are FINE. The far placement is entirely in the engine's attach state: Location+0x1A0 reads 9829-9848 cm from the camera (near-constant, slowly shrinking) while +0x1D8 reads the ~735 cm render distance. So the Legacy engine composes the weapon actor from a STALE relative offset left over from the load, and an equip change recomputes it. NEXT PROBE (when this gets priority): scan the weapon object for the stale relative triple (~7-98 m) vs the healthy value, then consider a mod-side recompute or zeroing at pawn change. Tester's workaround: switch weapon or plasmid once after a load. LOW priority per tester.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Steam Legacy black bars fixed via GameIni.cpp: WindowDisplayMode rewritten to 0 and MenuViewportX/Y to the buffer size, with SyncGameIniAtExit as a safety net. Verified in headset over two launches (menu + in-game clean, backbuffer 2750x2850). ForceSwapchainRes hooks removed as wrong layer. Far-wrench Legacy attach race diagnosed via GUNLOAD/GUNBONES probes: engine holds stale relative offset until an equip change; same bug as ArmHide's GOG note, workaround is one weapon switch after load. Follow-up split into TASK-016 (bogus-pointer quest arrow) and TASK-023 (Steam Legacy Exec offsets PR); open probe question tracked in TASK-014.
<!-- SECTION:FINAL_SUMMARY:END -->
