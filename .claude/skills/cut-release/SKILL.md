---
name: cut-release
description: Cut a release of this fork - version bump, tag, CI draft, headset test, publish. Use when the user wants to release, ship or tag a version, or to publish or abandon a draft release.
---

# Cut a release

CI builds and packages; a human tests; only then is it published. The **headset
gate** is the rule this skill exists for: the exact zip attached to the draft has
passed the route in step 5, in the headset, reported by the user. A compile, a
green CI run, a log, or a test of an earlier build does not open the gate.

Versions are `<upstream base>-fork.<n>`: `1.0.3-fork.1`, then `1.0.3-fork.2`.
The `-fork.` part is what triggers CI and keeps us clear of upstream's tags.
Always pass `-R kschk24/Bioshock-Remastered-VR` to `gh`: its default repo here
is upstream.

## 1. Prepare

On a branch off `dev`:

- `BioshockVR/Core/dllmain.cpp`: the `BioshockVR version:` line **and** the
  `dllmain build:` label.
- The ` BioShock Remastered VR  |  <version>` header in `dist/README.txt` and
  `dist/changelog.txt`, plus the changelog entry.
- `dist/release-notes-<version>.md`, the public release text. State which new
  settings are off by default. `CLAUDE.md`'s no-dashes rule applies.

Done when `tools/build-linux.sh && tools/package-release.sh --release <version>`
succeeds.

## 2. Merge

PR into `dev`, CI green, the user merges.

## 3. Tag

Ask the user before pushing the tag. Tag the merge result on `origin/dev`:

```bash
git fetch origin
git tag -a v<version> origin/dev -m "BioShock Remastered VR v<version>"
git push origin v<version>
```

Done when the `build` run for the tag is green and the draft exists with one zip.

## 4. Install the draft's zip

Download it with `gh release download v<version>` into a new empty directory and
compare its sha256 with the draft body. Game closed, existing files backed up,
then install **from that zip**, never from `build-linux/`. Keep the tester's ini.
On Linux, `openxr_loader_steam.dll` goes in as `openxr_loader.dll`, because
`Setup.bat` is not run there. Folders and the game-closed check: `build-deploy`
skill.

## 5. Headset gate

Ask the user to play the full route: main menu, load, combat, crate, vending
machine, **Little Sister rescue**, pause. Add each feature the release notes
name. Then read the log (`log-triage` skill): `BioshockVR version:` must show the
new version.

Done when the user has said it passed **and** the log is healthy. Record in the
report what was not covered (other storefront, other headset, `Setup.bat` on
Windows).

**Failed?** Fix through a normal PR and restart at step 1 with the next
`fork.<n>`. Delete the failed draft after asking; leave its tag in place, so a
tag never changes meaning.

## 6. Publish

Ask the user for the go-ahead, then replace the draft body, which carries the
"not tested" warning, with the clean notes:

```bash
gh release edit v<version> -R kschk24/Bioshock-Remastered-VR \
  --draft=false --latest --notes-file dist/release-notes-<version>.md
```

Done when the public release page shows the zip and no draft warning. On the
first release, also fix the "there is no download yet" passage in `README.md`.
