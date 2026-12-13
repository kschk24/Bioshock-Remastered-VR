<!-- METADATA -->

```yaml
work: Hand bugs
status: open
assignee: ""
```

<!-- DESCRIPTION -->

Two hand defects fixed in code, untested in the headset: the right hand vanishing after a weapon switch (settle timer underflow) and static sleeves for seconds after every level change or save load (stale camera reference and never-reset first try in the hand probe).

<!-- CONTEXT -->

Read AGENTS.md, CONTEXT.md and CLAUDE.md. Verification is a headset cycle: build with tools/build-linux.sh, copy BioshockVR.dll into the game folder while the game is closed, tester plays, read logs/BioshockVR.log (check the dllmain build stamp first). Tester ini is CRLF. Evidence lines: 'pose settled after 4294967295 ms' (should never appear again), 'RE-LOCK (camera jump' right after a level change (should never appear), time from 'pawn changed' to 'ARMHIDE: skeleton locked' (was 3.7 to 4.7 s on later loads, 0.17 s on the first).
