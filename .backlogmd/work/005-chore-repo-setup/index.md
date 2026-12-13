<!-- METADATA -->

```yaml
work: Repo setup for the fork
status: done
assignee: ""
```

<!-- DESCRIPTION -->

AGENTS.md, CONTEXT.md, the backlog and tools/build-linux.sh committed.

<!-- CONTEXT -->

Read AGENTS.md, CONTEXT.md and CLAUDE.md. Verification is a headset cycle: build with tools/build-linux.sh, copy BioshockVR.dll into the game folder while the game is closed, tester plays, read logs/BioshockVR.log (check the dllmain build stamp first). Tester ini is CRLF.
