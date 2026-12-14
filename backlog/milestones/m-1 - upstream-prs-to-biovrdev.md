---
id: m-1
title: "Upstream PRs to BioVRDev"
---

## Description

Small pull requests from this fork to upstream BioVRDev/Bioshock-Remastered-VR: PRs 1 to 4 are independent; PR 5 is stacked on PR 4. A separate task covers a comment on katsanva's PR #10.

Shared steps for every PR:
- Fresh branch off upstream `main` (54061e9), one cherry-picked commit, nothing else. Exception: PR 5's branch is cut from PR 4's branch, not from `main`; base the PR on PR 4's branch until PR 4 merges, then rebase onto `main`.
- Commit message reworded in upstream's style: plain sentence title, short prose body, no `fix(...)` prefix, no backlog or tester-session references.
- Keep a `Co-Authored-By` line for the tool that wrote the original commit: Mistral Vibe for PR 1, PR 4 and PR 5, Claude for PR 2 and PR 3.
- Before pushing: applies cleanly, builds with tools/build-linux.sh, diff touches only the intended files.
- PR text: what was wrong, what changed, how it was verified, then a handwritten note on using AI tools (naming the tool that applies). No dashes, no filler opener, no closing summary.
- Tester reviews each branch and PR text here; push to the fork and open the PR only after their yes.

Order: PRs 1 to 4 one at a time or all together; PR 5 only after PR 4 is open. For PR 5 also check no backlog or task references are left in the docs diff.

Later, separate plan: the stacked series (radial on panel, panel pages, crosshair fixes, live world), maybe tools/build-linux.sh, and exe-version autodetect for the engine-Exec offsets.
