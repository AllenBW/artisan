# Roast #161 review (2026-11-28, India Natural 875 → 752 g)

Sources: the screen recording `session-20261128-214852.mkv` (frames via `dev/session_frames.py`), the interaction log
`interactions-20261128-214804.jsonl` and the alog. Build in use: release 85384eae5 (before the duplicate-free layout).

Roast: CHARGE (auto) → DRY 4:04 → FCs 5:22 → DROP 7:22 (auto), development 2:00 (27 %), loss 14.1 %.
Elements (from the alog): Right off at 4:50, Center at 4:52, Left at 7:08, 14 s before DROP. Preheat about 11 minutes (ON to START).

## What the recording shows

| # | Seen | Cost | Applied |
|---|------|------|---------|
| 1 | The guide grew from 2 to 5 lines and back, and the panel's width changed with it; the buttons under it moved. From the tap log, the same preset was up to 9 mm from where it had been at its previous tap (drum 30: 8.7 mm, drum 20: 6.4 mm, fan 30: 5.5 mm, fan 120: 4.2 mm); the buttons are about 10 mm tall. The Left element button moved 29 mm at START. (An earlier version of this note said 4 cm, from taps on Fan Run and Drum Run read as one button.) | A target that is not where the finger expects it. | Guide has a fixed height (5 lines); the "actual" line is always reserved; E2E fails if any panel button moves between phases or the panel scrolls. |
| 2 | DRY END and FC START were tapped on Artisan's small mark row under the graph (about 7 mm tall, far from the panel). COOL END too. | Small, distant targets for the one time-critical tap (FCs was missed in 18 % of past roasts). | One large mark button in the row under the top row that always shows the next mark (CHARGE → DRY END → FIRST CRACK → DROP → COOL END), with what it starts. Artisan's row is hidden while the panel is shown. A tap within 6 s of a mark is ignored, so a double tap never marks the next event. |
| 3 | A tap on Pan (toolbar) before the roast left the graph in pan mode for the whole roast. | A touch on the graph moves it. | Back/Forward/Pan/Zoom are greyed while the roaster is on; a pan/zoom mode is ended at ON. |
| 4 | Roast name stayed "Roaster Scope" (saved in the alog); green weight presets were 1200–2000 g for an 875 g batch (typed in Roast > Properties instead); the background list put the newest roast (1201 g) first. | Menu detour with mouse and keyboard; a misleading background. | Name defaults to the bean; weight presets are the most roasted batch sizes of the last 20 roasts; backgrounds sorted by closest batch size. |
| 5 | "Background #160 … not like this roast. Tap BEAN." stayed in the guide for the whole roast. | A warning that can no longer be acted on, taking guide lines. | Shown before CHARGE only. |
| 6 | The background roast's fan/drum step lines crossed the lower graph under the live ones and the RoR. | Clutter where the RoR is read. | Background event lines off (its curves and marks stay). |
| 7 | After OFF, File > Save As was opened just to check the roast was saved (it had been, automatically). | Doubt at the end of every roast. | The guide says "✓ Saved <file>" and the archive state (archiving…, ✓ archived, or the problem). |
| 8 | A touch landed on the menu bar while reaching for the Left element button. | 4 s lost near the drop. | Already addressed: the element buttons are in the row under the top row since 6e67ee65a. |
| 9 | ΔBT looked jumpy. | — | Not changed: from the alog the RoR swings about ±3 °C/min (BT has 1 °C resolution); spans of 30 s or a linear fit did not reduce it. The 0–25 axis makes it look larger. |
| 10 | DROP at 7:22 was 13 s after the drop window (6:43–7:09, 20–25 %). | — | Noted only; the target level and countdown (cd8a0d3f8) are the guide for this. |

## Not applied

- The screen recorder captures the whole desktop, so other windows appear in roast recordings and review frames.
  It should record only Artisan's windows.
