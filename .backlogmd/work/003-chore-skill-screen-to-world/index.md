<!-- METADATA -->

```yaml
work: Skill: move a game screen into the world
status: plan
assignee: ""
```

<!-- DESCRIPTION -->

Write a reusable skill describing the method: find the screen name in the log, route it to the panel, keep head and hands live, pin or hand-anchor the panel, then the build, deploy, test, log loop.

<!-- CONTEXT -->

Read AGENTS.md, CONTEXT.md and CLAUDE.md. Verification is a headset cycle: build with tools/build-linux.sh, copy BioshockVR.dll into the game folder while the game is closed, tester plays, read logs/BioshockVR.log (check the dllmain build stamp first). Tester ini is CRLF. Only after the playtest of item 001 passes. Use the write-a-skill skill.
