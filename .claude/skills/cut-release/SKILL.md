---
name: cut-release
description: Cut a release of this fork, through the headset gate. Use when the user wants to release a version, or to publish or abandon a draft release.
---

# Cut a release

CI builds and packages; a human tests; only then is it published. The **headset
gate** opens when the exact zip attached to the draft has passed step 5 in the
headset, reported by the user. A compile, a green CI run, a log, or a test of an
earlier build does not open it.

Versions are `<upstream base>-fork.<n>`: `1.0.3-fork.1`, then `1.0.3-fork.2`.
The `-fork.` part is what triggers CI and keeps us clear of upstream's tags.
Every `gh` command carries `-R kschk24/Bioshock-Remastered-VR`: the default repo
here is upstream.

## 1. Prepare

On a branch off `dev`:

- `BioshockVR/Core/dllmain.cpp`: the `BioshockVR version:` line **and** the
  `dllmain build:` label.
- The ` BioShock Remastered VR  |  <version>` header in `dist/README.txt` and
  `dist/changelog.txt`, plus the changelog entry.
- `dist/release-notes-<version>.md`, the public release text. State which new
  settings are off by default. `CLAUDE.md`'s no-dashes rule applies.

Done when `tools/build-linux.sh && tools/package-release.sh --release <version>`
succeeds **and** `git diff origin/dev` shows a new `dllmain build:` label, which
the script cannot judge.

## 2. Merge

PR into `dev`. Done when CI is green and the user has merged it.

## 3. Tag

Ask the user before pushing the tag. Tag the release PR's own merge commit,
since `origin/dev` may have moved on:

```bash
git fetch origin
sha=$(gh pr view <pr> -R kschk24/Bioshock-Remastered-VR --json mergeCommit -q .mergeCommit.oid)
git tag -a v<version> "$sha" -m "BioShock Remastered VR v<version>"
git push origin v<version>
```

Done when the `build` run for the tag is green and the draft exists with one zip.

## 4. Install the draft's zip

```bash
gh release download v<version> -R kschk24/Bioshock-Remastered-VR -D <new empty dir>
```

Its sha256 must match the draft body. Keep this zip until step 6. With the game
closed, back up the existing files, the tester's ini included, then install
everything **from that zip**, its `BioshockVR.ini` included. On Linux,
`openxr_loader_steam.dll` goes in as `openxr_loader.dll`, because `Setup.bat` is
not run there. Folders and the game-closed check: `build-deploy` skill.

Done when every installed file matches the zip.

## 5. Headset gate

Two launches. Read the log after each (`log-triage` skill), before the next
launch overwrites it; `BioshockVR version:` must show the new version.

1. **Shipped ini**, what a new user gets: main menu, load a save, look around,
   fight, pause.
2. **Tester's ini**, restored from the backup: the "Full route" in `CLAUDE.md`
   § *Test loop*, plus each feature the release notes name.

Done when the user has said both passed **and** both logs are healthy. Report
what was not covered (other storefront, other headset, `Setup.bat` on Windows).

**Failed?** Fix through a normal PR and restart at step 1 with the next
`fork.<n>`. Delete the failed draft after asking; leave its tag in place, so a
tag never changes meaning.

## 6. Publish

The draft must still hold the tested zip. These two hashes must be equal:

```bash
gh release view v<version> -R kschk24/Bioshock-Remastered-VR --json assets -q '.assets[].digest'
sha256sum <dir from step 4>/*.zip
```

If they differ, return to step 4. If equal, ask the user for the go-ahead, then
publish with the clean notes, which replace the draft's "not tested" warning:

```bash
gh release edit v<version> -R kschk24/Bioshock-Remastered-VR \
  --draft=false --latest --notes-file dist/release-notes-<version>.md
```

Done when the public release page shows the zip and no draft warning.
