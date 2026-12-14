---
id: m-0
title: "Upstream PRs to BioVRDev"
---

## Description

Four small pull requests from this fork to upstream BioVRDev/Bioshock-Remastered-VR. One PR per task, no dependencies between them.

Shared steps for every PR:
- Fresh branch off upstream `main` (54061e9), one cherry-picked commit, nothing else.
- Commit message reworded in upstream's style: plain sentence title, short prose body, no `fix(...)` prefix, no backlog or tester-session references.
- Keep a `Co-Authored-By` line for the tool that wrote the original commit: Mistral Vibe for PR 1 and PR 4, Claude for PR 2 and PR 3.
- Before pushing: applies cleanly, builds with tools/build-linux.sh, diff touches only the intended files.
- PR text: what was wrong, what changed, how it was verified, then a handwritten note on using AI tools (naming the tool that applies). No dashes, no filler opener, no closing summary.
- Tester reviews each branch and PR text here; push to the fork and open the PR only after their yes.

Later, separate plan: the stacked series (radial on panel, panel pages, crosshair fixes, live world) and maybe tools/build-linux.sh.
