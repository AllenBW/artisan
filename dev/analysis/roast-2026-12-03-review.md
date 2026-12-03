# Roast #162 review (2026-12-03, Honduras Pacavita Washed 1800 → 1569 g)

Sources: the saved roast (`162 Honduras Pacavi 26-12-03_1313 1569.alog`), the app log of the roaster build and the
live readings during the roast. Build in use: release b1aba0505 (Artisan 5.0.1, the first roast on it, and the first
roast with a bean plan).

## What it was aimed at, and what happened

The plan was written that morning for 1200 g, from the supplier's facts and the roast history; the batch was 1800 g.
Mid-roast the 1800 g targets were estimated by hand (and given in the chat, not in the guide, which kept showing the
1200 g times).

| | Plan as written (1200 g) | Estimate for 1800 g, given mid-roast | Roast #162 |
|---|---|---|---|
| Charge | ET 195, all three elements on | same | ET 195, BT 246 |
| DRY END | 5:45 | 7:30 | **5:44**, BT 146 |
| First crack | 8:45, BT 188 | 12:00 | **10:12**, BT 188 |
| Development | 2:15 | 2:30 | **1:30** (13 %) |
| Drop | 11:00, at City (BT 200) | 14:30 | **11:42**, BT 204 |
| Weight loss | 14.5–15.5 % | | **12.8 %** |

Rate of rise (60 s): 14–15 °C/min at 2:30–3:30, then 9–11 from 4:30 to the drop. It did not decline: 10 at first
crack, 10 a minute later, 12 at the drop.

Controls: fan 120 at charge, 30 at 0:19; drum 30 at 1:58; drum 50 at 5:31 and back to 30 at 6:04 (the toss before DRY
END); fan 120 and drum 50 at 7:19–7:25, fan 30 and drum 25 at 8:03–8:05; all three elements off at 10:34–10:35, 22 s
after first crack; drum 50 and fan 120 at 11:21–11:24; drop at 11:42.

## Reading

- **The roast never slowed down.** With all three elements off 22 s after first crack, BT still rose 16 °C in the next
  90 s. An 1800 g batch and the drum carry more than a minute of heat: a heat cut at first crack is too late to shape
  the development.
- **Short development, high end temperature, low loss.** City+ on the roast level scale (BT 204) was reached in 1:30,
  with 12.8 % loss where the roasts of this roaster usually lose 14–15 %. Expect a bright cup, possibly sharp or
  grassy; the tasting log will tell.
- **The estimate for 1800 g was too slow** (first crack 12:00 against 10:12). The roast history's 1800 g roasts are
  mostly naturals that stalled; with every element on to first crack this bean did not.

## Next time (1800 g)

- Right element off at BT 175, about 1:30 before first crack.
- Center element off and fan to 120 at first crack.
- Drop at City (BT 200), about 2:15 after first crack: 16–20 % development.

These are in the bean's plan (`bean-plans.json` in the roast folder) as its targets, cues and first lesson.

## The software

| # | Seen | Applied |
|---|------|---------|
| 1 | The Charge button set the speeds of fan and drum but never started them. In this roast its two commands were also not answered: for the first 20 s after ON no device answered anything (log 13:00:48–13:01:08), then everything did, with no error until OFF. Why the roaster was silent is not known. | Charge presses Run for both, then sets the speeds. |
| 2 | The guide kept the 1200 g times for an 1800 g batch. | Plans follow the batch size set (by the ratio of the median times of the two sizes in the roast history). |
| 3 | It was not clear where the guidance was, nor that the box of text was it. | The guide has a coloured edge and a caption that says what its targets are from. |
| 4 | Which line was which: four reds and three blues on the graph, no legend. | A legend row; six colours that can be told apart pairwise; the background roast dashed. |
| 5 | What can be pressed did not look different from what shows a value. | Buttons and tiles are raised; the guide and the values are flat. |
| 6 | "Ask Claude". | "Ask agent", with any model plugged in. |
| 7 | The roast was saved by Artisan into Documents, not the roast folder (no folder was set in Config > Autosave; earlier roasts were put there with Save As). | Roasts are saved into the roast folder. #162 was copied there by hand. |
| 8 | The guide would have taken #162 as the target for the next roast of the bean (development 1:30). | The plan comes before the last roast. |
| 9 | What the roast was aimed at was nowhere in the roast file. | At DROP the plan goes into the roast's notes; lessons are kept in the plan; the roast archive commits the plans. |

Communication: 0 lost readings in 1185 samples on all channels, and no error in the log from 13:01:08 to OFF at
13:53. The first roast on Artisan 5.0.1 and pymodbus 3.16 on the roaster's serial line.

## Not applied

- The weigh-out dialog opened taller than the room under its position; Windows moved it (log 13:53:02).
- The roast level badge and the guide both name the roast level, and the DEV% reading and the guide both give the
  development ratio.
