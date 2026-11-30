Artisan, tailored for the FZ94
==============================

My fork of [Artisan](https://github.com/artisan-roaster-scope/artisan), the open-source software for recording, analysing and controlling coffee roasts. It's tailored to one machine: a Coffee-Tech FZ94 EVO, run from a Windows touch screen over Modbus.

Upstream Artisan supports hundreds of machines and devices. This fork adds what I wanted at this one roaster:
- a touch roast screen;
- a guide that reads the roast as it happens;
- a record of what I changed during the roast and how the coffee tasted;
- Claude as an assistant that can read every roast but can't touch the roaster.

No change reaches the roaster until it has passed an end-to-end test against a simulated roaster, including a run where the simulator fails on purpose.

> **This is a personal fork, not an Artisan release.** There are no builds, and it's only run and tested on Windows with this roaster. For Artisan itself, use the [official downloads](https://artisan-scope.org/download/).


What the fork adds
------------------

### At the roaster

- **Touch roast screen:**
  - fan and drum −/+ buttons with one-tap presets;
  - buttons that stay put, and one large button for the next roast mark;
  - BEAN / IN / OUT tiles that are always visible;
  - a charge preset;
  - a roast setup that picks a matched background roast from past roasts;
  - a weigh-out keypad that subtracts the container and checks the weight loss.
- **Guide.** Shows preheat readiness, phase times against the background roast, a first-crack ETA, live development time and ratio, and the cool-down after DROP.
- **Heating elements.** Left / center / right on-off buttons. Each switch is logged as an event and drawn as a lane on the graph.
- **Roast level countdown.** Names the level reached (Half City to Full City, using this roaster's own limits) and counts down to the next one, or to a target level with alerts.
- **Tasting and grind log.** Brew method, grind, dose, yield, time, a score and a development verdict, with *Start from last*.

### Claude, read-only

- **MCP server** (`http://127.0.0.1:8765/mcp`) and an in-app **Claude panel**. Claude can:
  - follow the live roast;
  - look up and compare past roasts and tastings;
  - add notes and tastings.

  It has no tool that changes fan, drum, heat or roast marks.

### Reliability

- **Modbus.**
  - A lost reply costs only that channel's reading, not the whole read pass.
  - Every write is confirmed: the panel shows *sending…* until the drive answers, and flags the command if it doesn't.
- **Roast archive.** Every roast and the tasting log are committed to a git repository and pushed after each save.

### Testing and updates

- **Simulated FZ94** ([`dev/fz94_sim.py`](dev/fz94_sim.py)). A Modbus TCP server with the roaster's slave IDs and registers, replaying a typical logged roast.
- **End-to-end test** ([`dev/e2e-test.ps1`](dev/e2e-test.ps1)).
  - Operates the app through a full roast by touch.
  - Checks the result against the interaction log, the Modbus trace, the saved `.alog` and the screen recording: about 250 checks.
  - `-Faults` makes the simulator drop readings, reject a command and leave writes unanswered.
- **Safe updates** ([`dev/update.ps1`](dev/update.ps1)).
  - Builds a commit outside the working copy and runs both test runs on it.
  - Only then does the roaster's desktop shortcut switch to the new build. `-Rollback` goes back.
- **Capture for review.** Interaction log, Modbus trace and screen recording, all started with the roaster build.


Getting started
---------------

Windows only. Every script and setting is described in [dev/README.md](dev/README.md).

```powershell
.\dev\setup-dev.ps1        # Git, uv, FFmpeg, Python 3.14 and the dependencies
.\dev\run-dev.ps1          # Artisan from source, with its own settings
.\dev\e2e-test.ps1         # a full roast against the simulator (-Faults for the fault run)
.\dev\update.ps1 -Pull     # release the newest pushed commit to the roaster if the tests pass
```

The end-to-end test takes over the screen for about five minutes per run. Run it on AC power, with the screen unlocked.


Upstream
--------

Artisan is developed by Rafael Cobo, Marko Luther and Dave Baxter, with many contributors.
- [artisan-scope.org](https://artisan-scope.org)
- [documentation](https://artisan-scope.org/docs/)
- [source](https://github.com/artisan-roaster-scope/artisan)
- [release history](wiki/ReleaseHistory.md)

This fork is based on upstream `master` of 13 October 2026 (version 4.2.1 in development). Questions about Artisan itself belong upstream.


License
-------

This is a modified version of Artisan, distributed under the same [GNU Affero General Public License v3](LICENSE). The changes are by [AllenBW](https://github.com/AllenBW), starting 23 October 2026. `git log 9f214d02d..` lists every one.
