# 08: Pattern audit and fix plan (OI-31)
Status: DESIGNED 2026-12-05; the owner approved the plan and the order the same day. Steps 1 to 6 and the pattern lint of step 7 are built; the layout-overlap lint and the Config and Scan mocks of step 7 are open (OI-31).

## 1. Write-up

### Goal
Find where the firmware repeats itself, where one job is done in two ways, and where screens do not follow a common pattern, then plan fixes the owner can approve before any code changes. The owner also asked for a redesign of the Main slot cards (full filament type, smaller percent, reorganized labels, an intentional font scale), which is planned here as one of the fixes.

### How the audit was done
Every file under `firmware/common/` and `firmware/common/pages/`, plus `firmware/station.h`, `firmware/station_core.h`, the two unit files and the docs that describe screens, was read or searched on 2026-12-05. Counts below come from `grep` over those files. A secret inside a substitution was tested with `esphome config` and resolves correctly. Nothing was flashed or run on the device.

### Not checked
- How any screen looks or behaves on the device. The audit reads code, not the display.
- Whether every `ESP_LOGW` text, comment or document sentence is consistent. Only result messages, headers, buttons, colors and fonts were compared.
- Bambuddy's reply fields beyond the ones the firmware already reads (see the filament type question in section 2).

### Findings

| ID | Finding | Evidence | Why it matters |
|---|---|---|---|
| F1 | The unit decides what a scan does by asking which page is on screen. | `nfc.yaml` tests `is_showing()` on five pages and `timers.yaml` on four more. | A new screen needs edits in two places. This caused the Scan spool bug found while building design 07 (the Scan screen was not in the list). |
| F2 | One page, the question screen, does four jobs chosen by the magic numbers 1 to 4 in `ask_action`. | Two `switch` blocks in `ask.yaml`, one test in `timers.yaml`, the comment in `globals.yaml`. | A new question means touching three files and remembering the numbers. |
| F3 | Back and Cancel do not follow one rule. | Spool and Link headers go to Main through `go_main`. Scale goes to Main directly. Pick and Empty weight go back to the Spool screen. Only Spool and Scale show a `<`; Pick, Empty weight and Link have a tappable header with no arrow. Cancel on the question screen goes to the Spool screen. | The owner cannot predict where a back tap lands, and three headers do not look tappable. |
| F4 | Five screens each copy the same header bar, and nothing is shared for colors or buttons. | Header block repeated in 5 page files. The color `0x30363D` appears 46 times and `0xE6EDF3` 36 times as literals. No `style_definitions` or include with `vars` is used anywhere. | One change to the look is dozens of edits. Colors drift. |
| F5 | Buttons are built two ways. | The keypad and brand chips are made in C++ by `add_button` in `station.h`; every other button is YAML. | Each way has its own sizes and colors, so they can disagree. |
| F6 | The Bambuddy key is written out in six requests. | `X-API-Key: !secret bambuddy_api_key` appears 4 times in `scripts-requests.yaml` and 2 times in `scripts-saves.yaml`. | This is why the owner's secret name differed from the repo's and every copy needed renaming. A secret in a substitution resolves into the header (tested), so one line would do. |
| F7 | Reply handling is repeated and inconsistent. | Eight status-code checks: the AMS status and lookups accept only 200, saves and assign accept any 2xx. Failure wording varies: "Lookup failed", "Assign failed", "Save failed", "Empty weight not saved", "Tag data not loaded". The "no connection to" messages are consistent. | A reply code treated differently in two places is a bug waiting to happen, and the messages do not read as one family. |
| F8 | The JSON list reply is copied into a second string in two places, with no reserve. | `std::string wrapped = ...` in `scripts-requests.yaml` (lookup) and `scripts-saves.yaml` (catalog). | The lookup copy ran the unit out of memory and crashed it on the owner's unit. The owner's merged files already carry a fix; the repository does not. |
| F9 | The reader is made by three mechanisms: a `${has_scale}` substitution in five files, hand-written C++ in `core.yaml` that hides and moves widgets, and widgets that exist but are never shown. | `grep` count of `has_scale`; the `gone[]` block in `core.yaml`. | A new widget has to be added to the hide list or the reader shows it by mistake. |
| F10 | Layout numbers are repeated across files and must match. | The bar width `202` is in `main.yaml` and in the fill code in `scripts-requests.yaml`; changing one without the other broke the fill. Screen size 480 x 320 is written into every page. | A silent mismatch, found only by looking at the device. |
| F11 | Font sizes are not tied to roles. | On a slot card the percent is the largest text (size 24) and the filament name is smaller (20). Sizes 14, 16, 20 and 24 are all used, 12 times, 23 times and so on, with no stated rule. | The eye lands on the least useful number. |
| F12 | The Pick slot screen draws its own four slot cards. | Four 226 x 124 buttons in `pick.yaml`, filled by text lambdas in `spool.yaml`. | The same slot looks different on two screens. |
| F13 | Screen pictures are not reproducible and are incomplete. | The mock generator is not in the repository. There is no mock for Confirm, Scan, Insert into AMS on the reader's flow beyond `reader-04-load`, or Config. The Spool mocks (`vb-02`, `vb-03`) predate the "Next:" line. | The docs can disagree with the screen without any check noticing. |
| F14 | Tests cover the logic only. | `firmware/tests/station_core_test.cpp` tests `station_core.h`. No check covers the screen lambdas, the routing or the geometry. | Overlaps and off-screen widgets reach the device. |

What is already consistent: base URLs come from substitutions; the "no connection to <service>" wording is the same in all six places; the palette is small (13 colors, 5 of them carrying meaning: grey, blue, green, amber, red); every assignment now goes through one screen and one caller of `assign` (design 07); host tests cover the pure logic.

### Slot card redesign (owner's request)
The card today (226 x 98): swatch, SLOT n, a large percent, the short name, a bar. The proposal, with one font role per line:

```
+----------------------------------------------+
| (o)  SLOT 1                          72%     |   caption 14 grey, percent 16 right-aligned
|      Polymaker PLA Pro                       |   name 20 white, up to two lines
|      Black                                   |   detail 14 grey (color or subtype)
| [==========                    ]             |   bar 6 px
+----------------------------------------------+
```

- **Percent smaller** (16, right-aligned in the caption row) so the filament name is the main text.
- **Font roles** (the owner asked for intention): 24 for the one value a screen is about (the weight on Scale, the slot percent no longer), 20 for the main line on a card or screen, 16 for supporting text and headers, 14 for captions and units. Section 3 lists where each is applied.
- **"The whole type of filament"** is the open question. The printer's own tray report holds the material (`tray_type`, for example `PLA`) and the sub-brand (`tray_sub_brands`, for example `PLA Basic`); it holds no vendor name, as a sample report in the ha-bambulab issue tracker shows. The firmware shows only the sub-brand today. A vendor and name such as "Polymaker PLA Pro" would have to come from the Spoolman spool assigned to that slot, which costs one more request. Bambuddy's reply for that was not checked, so it is Q1.

### Questions and how they were settled
The owner approved the plan and its order on 2026-12-05 (Q3). The ledger records that Q1 and Q2 were built as follows; no separate answer text was kept.
- Q1: option B with the A fallback is what is built: slot cards show the Spoolman vendor and name for the assigned spool, an `AMS data:` line carries the printer's material and sub-brand, and a spool the unit does not know falls back to that line (API calls 10 and 11 in `docs/reference/API.md`).
- Q2: the font roles in section 3 are applied as substitutions in the shared parts.
- Q3: the order below.

Each step is its own commit with `scripts/check.sh` green. Steps 1 to 3 change no visible behavior.

| Step | Fix | Findings | Size |
|---|---|---|---|
| 1 | Put the Bambuddy key in one substitution (`bambuddy_key: !secret bambuddy_api_key`) and use it in all six requests. Add a helper `wrap_array(body)` that reserves once and use it in both places. Apply the same memory fix the owner's files carry. | F6, F8 | small |
| 2 | One reply rule and one message family in `station_core.h`: `http_ok(code)` (any 2xx) and `fail_text(action, code)`, covering the eight handlers; add host tests; update the message table in `docs/guides/USING.md`. Decide the AMS status check once (2xx). | F7 | small |
| 3 | Name the question-screen jobs (an enum in `station_core.h`) and replace the magic numbers; add one `Screen` variable set by one `show_screen` script, and let `nfc.yaml` and `timers.yaml` read it instead of `is_showing()`. | F1, F2 | medium |
| 4 | Shared look: `style_definitions` for the palette and the four font roles, one header include with `vars` (title, back target), one two-button row include; put every header on the same back rule: a `<` on every screen with a header, going to the screen you came from. Keep the transient screens' Cancel. | F3, F4, F5, F10, F11 | medium |
| 5 | Slot card redesign and the shared card on Pick slot, with the data decided in Q1; layout constants (screen size, bar width) in one place. | F10, F11, F12 | medium |
| 6 | Reader build: widgets are always built and one `apply_build` function hides what the unit lacks; remove the `gone[]` list. | F9 | small |
| 7 | Layout and pattern lint added to `scripts/check.sh`: no widget off screen or overlapping, every header has a back target, every two-button row follows the rule. Commit the mock generator and draw a mock for every screen, including Confirm, Scan and Config; refresh `vb-02` and `vb-03`. | F13, F14 | medium |

Risks: steps 3 to 6 move working screens. `esphome config` and the host tests cannot prove the screens still work, so the owner flashes and tries after each of steps 3 to 6. Step 1 changes `secrets.yaml.example` and the setup guide, because the key moves to one place.

## 3. Font roles

| Role | Size | Used for |
|---|---|---|
| Value | 24 | The one number a screen is about: the weight on Scale, the keypad digits, the button label on Main |
| Main | 20 | The filament name on a slot card, button labels, screen titles on the transient screens |
| Support | 16 | Header text, the percent on a card, hints and notes |
| Caption | 14 | SLOT n, units, small status words |

## 4. Steps
Steps 1 to 6 are built, and step 7 is built except the layout-overlap lint and the Config and Scan mocks (OI-31). None of it has been run on a device by the check; the owner flashes and tries.
