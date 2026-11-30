# Commit IDs before 2026-11-30

On 2026-11-30 the history of this branch was rewritten to replace the author e-mail address with the GitHub
noreply address. The code is unchanged (every commit has the same tree), but every commit ID changed. Notes,
release folders (`%LOCALAPPDATA%\artisan-fork\r\<id>`) and posts written before then cite the old IDs.

| Old | New | Commit |
|-----|-----|--------|
| ab63426a0 | 656115aad | Add dev environment, workflow recording and interaction log |
| e48e3a1c6 | fe010fb5c | Interaction log: record main panel visibility/placement and window geometry changes |
| fec859d5d | 477fd1033 | Preserve the original install; Modbus trace, FZ94 simulator and end-to-end capture test |
| e763db7f2 | 1d8eec85d | Settings fixes (quantifier scaling, 2 s sampling) and full-screen layout checks |
| bd2b92f70 | dd99d46c5 | Touch control panel for fan and drum, taskbar-safe layout, roast screen display preset |
| b07401b62 | bb7711ff9 | Mock-up v2: curve toggles (exhaust, ET RoR, heat limit, background ET), roast time, live phase times, phase-labelled marks |
| 4f53074c4 | 4728b11c0 | Modbus audit; mock-up v3: ET heat limit, timer-driven simulation, early-DROP confirmation, standalone charset/viewport/hidden |
| fce1accdf | e2bf0d511 | Mock-up v4: roast setup (name, bean, grams in, background roast from logged roasts), settable ET heat limit with lock |
| 98a68bf16 | 09f53941a | Modbus robustness and review fixes; fault-injection end-to-end test |
| 324a69443 | 9112acb27 | First real roast with the dev build: live notes, session review; run-dev enables the MODBUS trace |
| 06a0148d6 | 46ffdba54 | Roast assistant: guide, element logging, charge preset, roast setup, weigh-out; MCP server for Claude |
| 9cc00fa8e | 65c8fcd3d | Tasting and grind log, in-app Claude panel, roast archive, tested updates |
| 3a8490af9 | eb70f34eb | Touch panel fits the screen; E2E checks every window for overlapping or cut-off buttons |
| 8d065e706 | f40d672ce | Tasting dialog: sized once shown, so it fits the screen |
| 0333e2a4e | 0fdae28db | Touch panel: always-visible BEAN / IN / OUT tiles |
| 3103dd95e | 3bd53bf65 | update.ps1: never wait on git's retry prompt when an old release is in use |
| fb899cbbe | e1efacfbd | Heating elements in the top bar with lanes on the graph; Modbus labels in Hz |
| 67e22b207 | e0d58fa40 | update.ps1: never wait on git's retry prompt anywhere in the script |
| 5f466dc70 | 580a2e6b5 | Element buttons anchored after the toolbar, so they never move when the phase LCDs widen |
| 85384eae5 | 9d53910b3 | Top row: the plot toolbar no longer takes spare width, so the element buttons stay put at START |
| 579b97132 | a16e1e9bf | Roast level indicator with a countdown to the next level |
| e660685c0 | 2e5510361 | Roaster shortcut records the screen with Artisan; Update shortcut; build named at startup |
| 8ccc834ea | 04a741b93 | Roast level: this roaster's own limits, a target level with alerts, a steadier countdown |
| 12545586e | 65c6e3870 | Heating elements on from the start of every recording, lanes clear of the statistics; target level in the roast setup |
| cd8a0d3f8 | 54742b1a0 | Roaster build always records the screen; recorder stops with its launcher; docs |
| 294d05df0 | 2cb8e2c84 | Roast screen without duplicates: readings in a row under the top row, no sliders or On/Off buttons by default |
| 6e67ee65a | 0b2c560a9 | E2E: read the bare test remote with --git-dir, element places taken anew after showing the sliders |
| 4ce3968d3 | da1c8e4b1 | Roast screen from roast #161's recording: buttons that never move, one large next-mark button |
| 1a950305a | 85f2202f5 | Panel: presets always sent while the drive ramps; the mark button makes only the mark it showed |
| c647696da | b990cf29e | Roast #161 review: the buttons moved up to 9 mm between taps, not 4 cm |
| cf10fc3c3 | 1a0b67a59 | Guide: the roast level countdown stays readable while the guide blinks; E2E grabs full-resolution screenshots |
| 14f9065c6 | 3196af6e7 | Roast #161 review: element times from the alog (4:50, 4:52, 7:08), not the button labels |
