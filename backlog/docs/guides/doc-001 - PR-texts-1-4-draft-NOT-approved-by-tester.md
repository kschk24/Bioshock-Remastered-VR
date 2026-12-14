---
id: doc-001
title: PR texts 1-4 draft (NOT approved by tester)
type: guide
created_date: '2026-12-14 21:05'
updated_date: '2026-12-14 21:05'
---
# PR texts 1-4 (drafts, not approved)

Status: DRAFT. The tester has NOT approved these PR texts or the opening of the PRs. Do not push or open PRs based on this doc until the tester says yes.

Context: heads-up plan is a comment on the tester's own PR #12 (series announcement) and a comment on upstream issue #8 (offset docs offer + autodetect proposal, TASK-025).

## PR 1 — shim imageRect (branch fix/shim-quad-imagerect, commit 98fffcb)

The shim drew every quad layer with UVs 0..1 across the whole swapchain and never read subImage.imageRect, even though the OpenXR spec says a quad shows only that region of the swapchain. A game that crops a quad was therefore showing more than it asked for.

The quad path now maps the rect to UVs, failing closed to the whole image when the rect is empty or out of range, so a broken or missing rect behaves exactly as before.

Verified in headset with a cropped quad layer: the crop took effect immediately, and an unset rect still shows the full image.

This fix was found and implemented with Mistral Vibe, an AI coding agent; the derivation and headset verification were done by hand.

## PR 2 — settle timer (branch fix/hands-settle-timer, commit bb1a534)

After a weapon switch, the right hand froze on the pose from before the equip played and then lowered out of view. The switch stamped g_wpKeyChanged after now had been read, so the unsigned elapsed difference wrapped to 4294967295 ms and the settle timeout fired on the very frame of the switch.

Elapsed time is now clamped at zero, and the still test uses the clamped value: a timestamp from the future means zero elapsed, never a timeout.

Verified in headset: settle lands 354-362 ms after a weapon switch, hand stays visible and settles normally.

This fix was found and implemented with the Claude AI coding agent; the headset verification was done by hand.

## PR 3 — hand probe reset (branch fix/hands-probe-level-reset, commit 4118ef3)

After every level change or load, the game's own untracked stock arms showed for several seconds instead of the mod's hands. The hand probe's re-lock camera reference and first-try flag were function statics, so they survived the level change: the first frame after a fresh lock measured the jump from the previous level's camera (7715 cm), dropped the hands it had just found ten milliseconds after locking them, and then waited out a whole retry interval.

Both now live at file scope and are cleared in HandsProbe_Reset(), so each level starts the probe from a clean state.

Verified in headset: hands lock 0.29 s after a pawn change, with no re-lock and no stock arms.

This fix was found and implemented with the Claude AI coding agent; the headset verification was done by hand.

## PR 4 — GOG offsets (branch docs/gog-engine-exec-offsets, commit dd80d92)

The engine-Exec reticle disable (DisableReticle) fails on the GOG build, and upstream's own docs say so, but no GOG offsets were documented anywhere.

This PR documents them, derived statically from the GOG BioshockHD.exe (ChangeNumber 122872) via its RTTI: UGameEngine::Exec at 0x2C67B0, FExec base +0x40, primary vtable 0xDB97F4, engine global at 0x12F1424. The full derivation chain, so anyone can reproduce or redo it on a different build, is in docs/ENGINE-MAP.md. dist/BioshockVR.ini documents the GOG values next to the Steam ones, commented out as usual.

Verified in headset on the GOG build: 'set ShockPlayer bReticleDisabled True' returned HANDLED.

This documentation was derived and written with Mistral Vibe, an AI coding agent; the headset verification was done by hand.
