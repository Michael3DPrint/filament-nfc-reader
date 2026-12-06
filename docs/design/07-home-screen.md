# 07: Home screen with Scan spool and Config buttons (OI-30)
Status: BUILT 2026-12-05 (steps 1 to 4), not flashed or tried on the device. Q1 and Q2 answered the same day. Requested by the owner after first use on VerticalBuddy: the next step was not obvious (scale calibrated, but no clear way to start weighing a spool).

## 1. Write-up

### Goal
The Main screen shows the AMS slots at the top, as it does now, and puts two large buttons below them: **Scan spool** and **Config**. A first-time user can tell what to do next without knowing that an idle tag scan opens the Spool screen.

### User stories

| ID | Story | Acceptance |
|---|---|---|
| US-22 | As the owner, I want a Scan spool button on the home screen, so that I know how to start weighing a spool. | Tapping it opens a Scan screen that says "Hold a spool tag to the reader". A recognized tag opens the Spool screen. An unknown tag shows the existing "Unknown tag" result. A Back button returns to Main. |
| US-23 | As the owner, I want a Config button on the home screen, so that setup tasks have one obvious home. | On VerticalBuddy, Config opens the existing Scale screen (live weight, Zero, Calibrate). The Scale button and bottom bar leave the Main screen. |
| US-24 | As the owner, I want the AMS slots to stay at the top and stay tappable. | A tap on a slot starts the same assign flow as today (Scan "Assigning to slot N", then Confirm). Nothing about assigning changes. |
| US-27 | As the owner, I want the Confirm screen, shown after I tap a slot and scan a tag, to show the weight Spoolman has for the spool, so that I can check it before loading. | The line "Spoolman: N g left" shows Spoolman's remaining weight. The scale reading ("On scale: N g") shows only when a spool is on the scale (more than 20 g); an empty scale no longer shows "Weight: 0 g". |
| US-28 | As the owner, I want loading a spool into the AMS to go Confirm, then Insert into AMS, then a Loaded into AMS button, so that nothing is assigned until the spool is in. | After a tapped slot and a scan, Confirm leads to Insert into AMS (title "Insert into AMS slot N", buttons Cancel and Loaded into AMS). The assignment is sent only on Loaded into AMS. Cancel returns to the Spool screen. The Spool screen's Assign path ends on the same screen. |
| US-29 | As the owner, I want every way of putting a filament into the AMS to follow the same steps, and the screens to follow similar button patterns. | Both ways end on Insert into AMS, which is the only place that sends the assignment (one caller of the `assign` script). Bottom button rows sit at the same height on Confirm, Insert into AMS and Result. The Cancel buttons on Scan and Write are the same size and place. See decision 6. |
| US-25 | As the owner, I want scanning without pressing anything to keep working. | With no slot selected and no screen open, a scanned tag still opens the Spool screen, as in design 05, so the button is a guide and not a requirement. |
| US-26 | As the owner, I want the Spool screen to say what to do next, so that I am not left guessing why Save is grey. | The line that gave the block reason now starts with "Next:" and names the action: calibrate in Config, tap Set empty weight, wait for stable, tap Zero, or tap Save weight when nothing blocks. |

### Decisions and why
1. **Layout keeps the 2 x 2 slot cards, made shorter.** The cards go from 104 px to 98 px high so the two buttons, 56 px high, fit below. The owner asked for the buttons at about half the first size (112 px) and the slots larger. The card keeps the layout it had, with the swatch, slot number, percent, material name and remaining bar at full width. Four narrow cards in one row were rejected because material names such as "Polymaker PLA Pro" would not fit.
2. **Config opens the Scale screen directly.** The Scale screen is the only setup task today, so a menu with one entry would add a tap for nothing. If a second setting appears, Config becomes a list at that point.
3. **The reader has no Config.** It has no scale, so `has_scale: "false"` hides Config and Scan spool takes the full width. Shared code decides this with the same `${has_scale}` test design 06 uses.
4. **The live scale reading moves from the Main bottom bar to the Scale screen.** The bar is the space the buttons take. This supersedes design 05 US-3, which asked for the weight on the home screen (see Q1).
5. **No outside calls change.** The new Scan screen reuses the lookup and result messages in `docs/reference/API.md`.

6. **One pattern for loading, and the button rules.** The `assign` script has exactly one caller, the Loaded into AMS button on the Insert into AMS screen, so a spool reaches the AMS the same way from a tapped slot or from the Spool screen. The rules the screens follow (checked on 2026-12-05 by reading every page file, not on the device):

| Pattern | Rule | Where it holds |
|---|---|---|
| Two-button question | Cancel on one side and the action on the other, 200 x 64 px, bottom row at y 244. The sides swap between steps (Confirm is left, Loaded into AMS is right) so one double tap cannot pass two steps. | Confirm, Insert into AMS and the tag-write questions |
| Single button | A lone Cancel is 140 x 44 px at the bottom centre and a lone OK is 180 x 64 px at y 244. | Scan, Write tag, Result |
| Action row | Equal-height buttons at y 256 along the bottom, the main action in blue or green. | Main, Spool, Scale |
| Going back | A header bar you tap on Spool, Scale and Pick slot; a Cancel button on the transient screens. | all screens |
| Not unified | The two Save buttons on the Empty weight screen differ in height and place because each sits under a different input. Left as is. | Empty weight |

### Alternatives rejected
- A separate start screen before Main: one more tap on every use, and the AMS is the screen the owner looks at most.
- A Weigh button instead of Scan spool: weighing needs the spool's record, so the scan comes first either way.
- Keeping the Scale button and bottom bar next to the new buttons: too crowded at 480 x 320.

### Risks and open questions
- Q1: answered 2026-12-05: the live scale reading lives only on the Scale screen, not on Main.
- Q2: answered 2026-12-05: yes, the Spool screen gets a "Next:" line (US-26), built with this design.
- The reader's Main no longer uses the taller slot cards of design 06 US-19; it uses the same shorter cards so Scan spool fits below them.
- Not checked: how the shorter cards look on the real screen (long material names are cut with an ellipsis at 202 px), and whether the Scan spool screen swallows a scan meant for a tapped slot. Both need the owner to flash and try.

## 2. Wireframes
```
Main (VerticalBuddy)
+------------------------------------------------------------------+
| AMS 24C 18%            | Shelf 22C 41%                    (wifi) |  header 40
+--------------------------------+---------------------------------+
| (o) SLOT 1                     | (o) SLOT 2                      |
| 72%                            | 40%                             |  cards 226 x 98
| PLA Basic                      | PETG HF                         |
| [========         ]            | [=====            ]             |
+--------------------------------+---------------------------------+
| (o) SLOT 3                     | (o) SLOT 4                      |
|                                | 15%                             |
| Empty                          | PLA Matte                       |
| [                 ]            | [=                ]             |
+--------------------------------+---------------------------------+
|          [ Scan spool ]            |         [ Config ]           |  buttons 56 high
+------------------------------------------------------------------+

Main (reader): the same, with Scan spool across the full width and no Config.

Scan spool
+------------------------------------------------------------------+
| <  Scan spool                                                    |
|                                                                  |
|            Hold a spool tag to the reader                        |
|                                                                  |
+------------------------------------------------------------------+
```

## 3. Flowchart
```mermaid
%%{init: {"flowchart": {"useMaxWidth": false}}}%%
flowchart TD
  M["Main"] -- "tap a slot" --> A["Scan: Assigning to slot N (unchanged)"]
  M -- "Scan spool" --> S["Scan spool"]
  M -- "Config (VerticalBuddy)" --> C["Scale screen"]
  M -- "tag scanned, nothing selected" --> L["Lookup"]
  S -- "tag scanned" --> L
  S -- "Back" --> M
  L -- "found" --> SP["Spool screen"]
  L -- "unknown or failed" --> R["Result message"]
  C -- "Back" --> M
```

## 4. Data flow
No new calls. Scan spool sets the same state an idle scan uses (`selected_slot` = 0) and shows the Scan screen; the `lookup` script then runs as it does now.

## 5. Steps (each its own commit, check green between)
1. Shorten the four slot cards and add the two buttons to `pages/main.yaml`; hide Config and widen Scan spool when `has_scale` is `"false"`.
2. Add the Scan spool screen and its Back button; route a recognized tag to the Spool screen.
3. Point Config at the Scale screen; remove the bottom bar and Scale button from Main.
4. Add the "Next:" line (US-26): `next_step` in `firmware/station_core.h`, used by `show_spool`, with host tests.
5. Update the screen mocks `vb-01-main` and `reader-01-main` in `docs/images/screens/`, the screen-flow diagram and behavior text in `docs/guides/USING.md`, and `docs/design/05-station-ui.md` US-3.

## 6. Risks and tests
| Risk | Mitigation |
|---|---|
| The shorter slot cards crowd the text | Check the layout with the screen mock before flashing; the owner confirms on the device. |
| The Scan spool screen swallows a scan meant for assigning | The assign flow sets `selected_slot` first; the Scan screen is only reachable with it at 0. Check with `esphome config`; the owner tries both paths on the device. |
| Layout, touch and the calls are not proved by `esphome config` | Untested by the check; needs the owner to flash and try. |
