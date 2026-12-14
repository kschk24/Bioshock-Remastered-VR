---
id: TASK-011
title: Find GOG engine exec offsets or another way to disable the reticle
status: Done
assignee: []
created_date: '2026-12-14 09:29'
updated_date: '2026-12-14 09:29'
labels:
  - remove-game-reticle
dependencies: []
ordinal: 11000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Get 'set ShockPlayer bReticleDisabled True' to run on the GOG build, or disable the reticle another way. Prefer an ini-only fix (option a).

Item context: the stock BioShock crosshair (weapons and plasmids) still shows in the middle of the HUD. DisableReticle=1 runs the set command through UGameEngine::Exec, but on the GOG build the configured EnginePtrRva read NULL, so the command never ran. See docs/modules/gamestate.md (EngineExec), docs/ENGINE-MAP.md and the engine-offset skill before touching offsets. GOG BioshockHD.exe ChangeNumber 122872 (Oct 2017). Fail closed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 No "EnginePtrRva ... read NULL" in the log
- [x] #2 Tester sees no stock crosshair for weapons or plasmids
- [ ] #3 Mod's own dot still works
<!-- AC:END -->

## Comments

<!-- COMMENTS:BEGIN -->
created: 2026-12-14 09:29
---
## 2026-12-14 — GOG RVAs derived by static analysis, ini set, awaiting headset run

Method (offline, no headset, tools: objdump + plain python PE parse; scratch in
/tmp/bsstatic): the exe is 32-bit PE, preferred base 0x10900000, and it carries
MSVC RTTI with **VA-based** type descriptors. Chain:

1. Unique wide string L"SERVERTRAVEL" (rva 0xDB7D3C) pushed once, inside the
   function at rva 0x2C67B0 = **UGameEngine::Exec** (also pushes L"OPEN",
   L"QUIT"). L"SET"/L"GET" are pushed in UEngine::Exec at rva 0x486120 (Super).
2. A single vtable slot in the image points at 0x2C67B0: rva 0xDB97E8, a
   1-slot secondary vtable whose COL decodes to `.?AVUGameEngine@@` with
   **offset 0x40** -> the FExec base is at +0x40 (**EngineExecThis=0x40**).
   The primary vtable follows at rva 0xDB97F4 (**EngineVtableRva**) with its
   own COL (offset 0).
3. The constructor sites write both vtables; the class bootstrap (L"Engine"
   package, L"GameEngine" class, UClass global 0x11BD265C, InternalCtor at
   UClass+0x570) and the creation site at rva 0x6077xx lead to the single store
   `mov %esi,0x11BF1424` at rva 0x607872, immediately after the object factory
   and immediately before a virtual Init (slot 0xEC) on the stored object.
   VA 0x11BF1424 -> **rva 0x12F1424 = EnginePtrRva** (BSS, like Steam's
   0x1375368). Read 203x in .text with vtable dispatch.
4. Default.ini `GameEngine=Engine.GameEngine` -> the runtime engine is the
   native UGameEngine (no script subclass), so the vtable check passes.

Full provenance recorded in docs/ENGINE-MAP.md § "The engine-Exec chain on GOG".

**Tester ini** (backup `.bak-reticle-rvas`): uncommented and set
EnginePtrRva=0x12F1424, EngineVtableRva=0x00DB97F4, EngineExecRva=0x002C67B0,
EngineExecThis=0x40. DisableReticle=1 was already on. **No rebuild** — all four
keys are ini-read.

Next headset run checks: config echo shows the four values; log line
`exec: 'set ShockPlayer bReticleDisabled True' -> HANDLED`; no
"EnginePtrRva ... read NULL"; stock crosshair gone for weapons AND plasmids;
mod's own dot still visible.

## 2026-12-14 — 10:12 headset round: Exec HANDLED, stock crosshair gone

Log: config echo `DisableReticle 1  engine ptr 0x12F1424  exec 0x2C67B0`;
`exec: 'set ShockPlayer bReticleDisabled True' -> HANDLED` (every retry, device
calls=0 — a `set` never writes to the output device); no "read NULL" line.
Tester (in headset): "looks good, crosshair gone". The same
`bReticleDisabled` flag covers the plasmid crosshair too. Mod's own white dot
still present during normal play — pending explicit tester confirmation.

Tester also noted the vending machine button prompts are not on the panel and
the panel may be "a little too big". Prompts: expected panel-route behaviour
(panel shows only the screen's own frame; the HUD overlay with the button
prompts stays head-locked in the eye, and the game is paused while the page is
up). Size: item 001 task 002 territory (PanelWidth/PanelDistance, ini-only).

## 2026-12-14 — follow-up clarifications from tester

- "Too big" referred to the crosshair cutout, NOT the panel; the panel-width
  change was never applied (only proposed) — nothing to revert.
- Prompts off the panel: confirmed intended, no action.
- **HideReticle=0** set in tester ini (line 1234): with the engine flag killing
  the reticle at the source, the old <=6-vert draw filter only blanks a
  too-large patch of small eye draws around the centre. Crosshair stays gone via
  `bReticleDisabled`; next run should also confirm no residual cutout and that
  the mod's own white dot still works.
---
<!-- COMMENTS:END -->
