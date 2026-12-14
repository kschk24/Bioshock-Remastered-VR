<!-- METADATA -->

```yaml
work: Remove the game's own reticle on the GOG build
status: open
assignee: ""
```

<!-- DESCRIPTION -->

The stock BioShock crosshair (weapons and plasmids) still shows in the middle of the HUD. DisableReticle=1 runs `set ShockPlayer bReticleDisabled True` through UGameEngine::Exec, but on the GOG build the configured EnginePtrRva reads NULL ("!!! exec: EnginePtrRva (module+0x1375368) has read NULL 15 times"), so the command never runs. ExecCommand1..8 are dead for the same reason.

<!-- CONTEXT -->

Read AGENTS.md, CONTEXT.md, CLAUDE.md, docs/modules/gamestate.md (EngineExec), docs/ENGINE-MAP.md and the engine-offset skill before touching offsets. GOG BioshockHD.exe ChangeNumber 122872 (Oct 2017). Options: (a) find GOG EnginePtrRva / EngineVtableRva / EngineExecRva by static analysis and set them in the tester ini (no rebuild); (b) write bReticleDisabled directly on the pawn (offset unknown; docs/ARCHITECTURE.md says reflection is usable); (c) drop the reticle draw from the HUD capture if it is a distinguishable draw. Fail closed.
