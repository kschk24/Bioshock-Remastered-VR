<!-- METADATA -->

```yaml
task: Headset test hand fixes
status: review
priority: 10
dep: []
assignee: "claude"
requiresHumanReview: true
expiresAt: null
```

<!-- DESCRIPTION -->

## Description

Tester switches weapons and plasmids often, and goes through at least one level change and one save load.

<!-- ACCEPTANCE -->

## Acceptance criteria

- [ ] No invisible right hand after switches
- [ ] No 'settled after 4294967295' in log
- [ ] pawn changed to skeleton locked under 0.5 s on every load
