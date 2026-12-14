<!-- METADATA -->

```yaml
task: Find GOG engine exec offsets or another way to disable the reticle
status: open
priority: 10
dep: []
assignee: ""
requiresHumanReview: true
expiresAt: null
```

<!-- DESCRIPTION -->

## Description

Get `set ShockPlayer bReticleDisabled True` to run on the GOG build, or disable the reticle another way. Prefer an ini-only fix (option a).

<!-- ACCEPTANCE -->

## Acceptance criteria

- [ ] No "EnginePtrRva ... read NULL" in the log
- [ ] Tester sees no stock crosshair for weapons or plasmids
- [ ] Mod's own dot still works
