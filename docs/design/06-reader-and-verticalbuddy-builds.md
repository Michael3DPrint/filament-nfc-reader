# 06: One repository, two units: the reader and VerticalBuddy (OI-29)
Status: BUILT 2026-11-29 (steps 1 to 5, pushed to `main`), not compiled for the ESP32 or flashed (see section 7 and OI-29). Designed the same day, Q1 to Q4 answered, from the owner's request that the original NFC reader get the same features as VerticalBuddy, without the scale or the shelf temperature and humidity, that the BOMs be checked, and that VerticalBuddy merge into this repository as the option with the scale (owner, 2026-11-29). Builds on design 05 (station UI), which is built but not yet compiled for the ESP32 or flashed.

## 1. Write-up

### Goal
The plain reader (display board, PN532, printed case in `cad/reader-case`) gets every design 05 feature that does not need the scale or the SHT31: open a spool by scanning it, link and write a new tag, rewrite a linked tag, assign from a scan with the Loaded step, and set a spool's empty weight by typing it. VerticalBuddy keeps everything. Both units live in this repository and build from the same code, so a fix lands on both: one option without the scale (the reader), one with it (VerticalBuddy).

### User stories

| ID | Story | Acceptance |
|---|---|---|
| US-15 | As the owner, I want the reader to open a spool when I scan it with no slot selected, so that it works like VerticalBuddy without a scale. | The Spool screen shows name, material, color, Spoolman's remaining weight and label weight, and the empty spool weight with its source. It has Write tag and Assign. No gross, net, Zero or Save weight. |
| US-16 | As the owner, I want to link and write a new tag on the reader, so that I can tag spools at either unit. | Same Link list, write, check, retry once and link as design 05 US-8, with the same messages. |
| US-17 | As the owner, I want Assign on the reader to wait for Loaded, so that both units behave the same. | Pick slot, then Load: "Load the spool into slot N, then tap Loaded." No scale line. Nothing is sent until Loaded. |
| US-18 | As the owner, I want to set a spool's empty weight on the reader by typing it, so that I can fix a record without opening Spoolman. | The Empty weight screen opens straight on Type it (number pad and the brand's catalog choices). New spool, and with it the "Also save as the brand default" box, is not shown, because it needs the scale (design 05 offers the box on New spool only). Same request and messages as design 05 US-12. |
| US-19 | As the owner, I want the reader's Main screen to use the space the scale bar and shelf reading took, so that the slots are easier to read. | Header shows AMS temperature and humidity only. The four slot cards fill the screen below it. No Scale button. |
| US-20 | As the owner, I want VerticalBuddy to behave exactly as design 05 says after the split, so that nothing I already have changes. | The VerticalBuddy build validates and its generated code compiles (host syntax check) after the split, and every design 05 screen is still reachable. |
| US-21 | As the owner, I want both BOMs to match what each unit needs, so that I buy the right parts. | The reader BOM lists only reader parts and links to the VerticalBuddy BOM. Both BOMs carry the tag size and type limits that tag writing brings. The findings in section 1, "BOM check", are fixed or listed as open. |

### Decisions and why
1. **Two top-level firmware files, one shared body.** `firmware/filament-selector.yaml` (the reader) and `firmware/verticalbuddy.yaml` (VerticalBuddy) hold only their substitutions, device name and a `packages:` list. The shared screens, scripts and NFC handling move to `firmware/common/station.yaml`; the HX711 and SHT31 move to `firmware/common/scale-sht31.yaml`, which only VerticalBuddy includes. ESPHome packages are the supported way to share configuration between devices, and the two C++ headers are already shared. Copying the 2,400-line file was rejected: every later fix would have to be made twice.
2. **Shared code never names a sensor.** A lambda that mentions `id(scale_g)` does not compile on a unit without the sensor. So the scale package writes its readings into globals that the shared body owns (gross grams, stable flag, raw reading, shelf temperature and humidity), and the shared code reads only those. With no scale package, they stay at "no reading".
3. **A `has_scale` substitution switches the scale screens off.** `"true"` in `verticalbuddy.yaml`, `"false"` in `filament-selector.yaml`. Lambdas test it (`if (${has_scale})`), so the compiler drops the dead branch. It hides the shelf reading, the scale bar and Scale button, the Spool screen's gross, net, Zero and Save weight, the New spool tab, the Confirm screen's weight line and the Load screen's scale line, and changes the Load text. Widget positions that differ (the taller slot cards) come from substitutions.
4. **Device names.** The reader keeps `filament-selector`, so the reader already in Home Assistant stays the same device. VerticalBuddy becomes `verticalbuddy`. See Q1: if the one display board moves from the reader case into VerticalBuddy, Home Assistant will see a new device.
5. **VerticalBuddy moves into this repository** as `cad/verticalbuddy/` and `docs/builds/verticalbuddy*.md` (the layout of design 09), next to the reader's `cad/reader-case/`. The owner asked for one repository with two options on 2026-11-29. The folder is about 38 MB and 212 files today (measured on the owner's Mac), not under git.
   - **Kept as it is inside the folder:** `cad/` (scripts, `stl/`, `3mf/`, `attach/`, `template/`, `ref/`, `render/`) and `docs/` (BOM, build instructions, display board data, images, its design history 01 to 15). Its scripts use paths relative to their own folder, so they keep working after the move; `scripts/sync_check.py` and the paths it checks are re-pointed.
   - **Merged into the repository's single homes:** its `OPEN_ITEMS.md` and `TASK_LEDGER.md` rows move into `docs/OPEN_ITEMS.md` and `docs/TASK_LEDGER.md` with a `VB-` prefix (hard rule 5: status lives in one place). Its `CLAUDE.md` rules that differ (no calipers; the CAD regenerate checklist; its one-home table) move into `CLAUDE.md` and `docs/DOCUMENTATION_GUIDE.md` under a VerticalBuddy heading.
   - **Retired:** its `firmware/` copy and patch, superseded by `firmware/verticalbuddy.yaml`; its wiring diagram moves to `docs/` next to the reader's, as `wiring-verticalbuddy.svg`.
   - **Left out (Q2):** `cad/verticalbuddy/archive/` (18 MB of older designs) and `cad/verticalbuddy/logs/`, which stay on the Mac.
   - **Copy of the display body:** VerticalBuddy builds from its own copy of `build_case.py` (`cad/verticalbuddy/src/ref/`). After the move it can import `cad/reader-case/src/build_case.py` directly, so the display body has one home. Done only if the regenerated STLs match the current ones.
   - **Public repository:** this repository is public. Before the move, the two VerticalBuddy 3MF projects are checked for a Bambu account id and other personal data, as was done for the reader's case file (OI-23), and nothing with the owner's name, addresses or keys goes in.
6. **The reader keeps Type it.** It needs no scale and fixes the record that VerticalBuddy (or any scale) needs later. Proposed; see Q3.

### BOM check (done 2026-11-29, by reading both BOMs against the firmware, design 05 and VerticalBuddy's `docs/builds/verticalbuddy-assembly.md`; no part was measured)

| Where | Finding | Fix |
|---|---|---|
| Reader BOM | Lists the HX711 with load cell and the SHT31 as optional reader parts. They are VerticalBuddy parts, and the reader firmware will not read them. | Remove both rows; add one line linking to the VerticalBuddy BOM. |
| Reader BOM | The tag row says any ISO 14443A tag works because the firmware matches the UID. That was true before tag writing. Writing needs an NTAG21x (Type 2) tag or a Mifare Classic 1K that opens with the default key B; Bambu factory RFID tags cannot be written. | Rewrite the row with these limits. |
| Both BOMs | The OpenTag3D record comes to 144 bytes with ESPHome's wrapper and rounding, exactly the user memory of an NTAG213 (calculated in design 05 decision 10; not tried on a tag). NTAG215 (504 bytes) leaves room. | Recommend NTAG215; say NTAG213 fits with nothing to spare. |
| VerticalBuddy BOM | The two washers for the fixed-end cell bolts (about 9 mm across, M3) appear only inside the bolt row's note and in build step 9. | Give them their own row with a quantity. |
| VerticalBuddy BOM | Build instructions list tools the BOM does not: a heat-set insert tip, a 2.5 mm hex key, flux, flush cutters, wire strippers, a multimeter, thin CA glue. | Add a Tools table. |
| VerticalBuddy BOM | The SHT31 row is TBD. | The owner has the board (Q4): status Have. |
| VerticalBuddy BOM | The heat-set insert count (12) matches build step B2 (2 pedestal, 4 base posts, 2 per cap, 2 sensing plate). The plate screw count (8) matches B3. | No change. |
| VerticalBuddy `cad/verticalbuddy/attach/BOM.pdf` | Built from `docs/reference/bom-reader.md`, so it goes stale when the BOM changes. | Rebuild with `cad/verticalbuddy/src/build_attachments.py` after the BOM edit, per VerticalBuddy's checklist. |

### Alternatives rejected
- One file with every scale entry kept and the sensors marked `disabled_by_default`: the HX711 would still be read on two GPIOs the reader does not wire, and the screens would still need switching.
- Two separate copies of the firmware: see decision 1.
- Keeping the scale bar on the reader showing "No scale": it takes space and offers nothing.

### Open questions
- Q1: answered 2026-11-29: two boards. The reader stays `filament-selector`; VerticalBuddy is `verticalbuddy` (decision 4).
- Q2: answered 2026-11-29: `cad/verticalbuddy/archive/` stays out of the repository, on the Mac.
- Q3: answered 2026-11-29: the reader keeps Type it (decision 6).
- Q4: answered 2026-11-29: the owner has the GY-SHT31-D; its BOM status becomes Have.

## 2. Wireframes
Rendered one screen per file as `docs/images/screens/reader-01` to `reader-04` (the four screens that differ). Every other screen is design 05's.

```
Main (reader)
+------------------------------------------------------------------+
| AMS 24C 18%                                                      |  header 40
+--------------------------------+---------------------------------+
| (o) SLOT 1  72%                | (o) SLOT 2  40%                 |  cards 226 x 128
| PLA Basic                      | PETG HF                         |
| [=========      ]              | [=====           ]              |
+--------------------------------+---------------------------------+
| (o) SLOT 3  Empty              | (o) SLOT 4  15%                 |
+--------------------------------+---------------------------------+

Spool (reader)
+------------------------------------------------------------------+
| <  Spool #12   Polymaker                                         |
+------------------------------------------------------------------+
| ( big )  PolyLite PLA Galaxy Black                               |
| (swatch) 845 g left   of 1,000 g, from Spoolman                  |
|          Empty spool 212 g (filament)   tap to change            |
| [      Write tag      ]        [        Assign        ]          |
+------------------------------------------------------------------+
```

## 3. Flowchart (reader; VerticalBuddy is design 05 section 3)

```mermaid
flowchart TD
  M["Main<br/>AMS climate, 4 slots"] -- "tap a slot" --> S["Scan"]
  S -- "known tag" --> C["Confirm"] -- "Confirm, one request" --> R["Result"]
  S -- "unknown tag or failed" --> R
  M -- "scan, no slot" --> L{"Spoolman lookup"}
  L -- "known tag" --> SP["Spool<br/>remaining, empty spool"]
  L -- "unknown tag" --> LK["Link"]
  L -- "failed" --> R
  SP -- "tap Empty spool line" --> EW["Empty weight<br/>Type it only"]
  EW -- "Save, one request" --> SP
  EW -- "failed" --> R
  SP -- "Assign" --> PS["Pick slot"] --> LD["Load"]
  LD -- "Loaded, one request" --> R
  LD -- "Cancel" --> SP
  SP -- "Write tag, two confirmations" --> WR["Writing, Checking,<br/>retry once"]
  LK -- "pick, confirm" --> WR
  WR --> R
  R -- "OK" --> M
  SP -- "back" --> M
  LK -- "back" --> M
```

## 4. Data flow
Unchanged from design 05 section 4, minus the HX711 and SHT31 lines and the Save weight PATCH on the reader. Inside the firmware:

```
verticalbuddy.yaml     -> packages: common/station.yaml + common/scale-sht31.yaml, has_scale "true"
filament-selector.yaml -> packages: common/station.yaml,                           has_scale "false"
scale-sht31.yaml: hx711, sht3xd -> on_value -> globals (gross, stable, raw, shelf_t, shelf_h)
station.yaml lambdas -> read the globals only; scale-only branches under if (${has_scale})
```

## 5. Steps (each its own commit, check green between)
1. **Split without changing behavior.** Move the shared body to `firmware/common/station.yaml` and the sensors to `firmware/common/scale-sht31.yaml`, add the globals bridge, and make `firmware/verticalbuddy.yaml`. Check: `esphome config`, and the host syntax compile of the generated code.
2. **Reader build.** `firmware/filament-selector.yaml` with `has_scale: "false"`, the reader layout and texts (US-15 to US-19). Same checks.
3. **Checks.** `scripts/check.sh` validates both top files and scans `common/` for messages and API paths.
4. **Bring VerticalBuddy in.** Check the 3MF files for personal data, then copy the folder into `cad/verticalbuddy/` and its documents into `docs/` (decision 5), merge its status rows and rules, re-point `sync_check.py`, and add it to `scripts/check.sh`.
5. **Documents.** README (two options, which file to flash, which case to print), both BOMs (findings above, rebuilt `BOM.pdf`), design 05 cross-reference, `docs/PROJECT_OVERVIEW.md`, open items, ledger, mocks into `docs/images/`.

## 6. Risks and tests

| Risk | Mitigation |
|---|---|
| ESPHome packages merge lists in a way that drops or duplicates an entry | Each package owns whole blocks (`sensor:` only in the scale package; `lvgl:` only in the shared body). Checked with `esphome config` output for both top files. |
| A shared lambda still names a scale sensor | The reader build fails to compile it; the host syntax compile of the reader's generated code catches it. |
| The split changes VerticalBuddy's behavior | Compare `esphome config` output before and after for the VerticalBuddy build; only ids and file positions should differ. |
| Line limit | `common/station.yaml` took the allowlist entry at first. On 2026-11-29 the owner asked for the body to be split; it is now a `packages:` list of files under `firmware/common/`, each under the limit, and the allowlist is empty (see the note at the end). |
| Device name collision | Different names (decision 4); Q1 settles the board question. |
| Personal data in the VerticalBuddy 3MF files reaches a public repository | Checked and blanked before the copy (decision 5), as OI-23 did for the reader case. |
| VerticalBuddy's CAD scripts break after the move | They use paths relative to their own folder; run its install tests and `sync_check.py` in the new place before the commit. |
| The repository grows by about 20 MB of STL, 3MF and renders | Acceptable for a hardware repository; the 18 MB archive stays out (Q2). |

Tests: `scripts/check.sh`, `esphome config` on both files, the host syntax compile of both generated programs. Nothing is flashed; the owner compiles and flashes each unit.

## 7. Validation of this plan

| Check | Result | How |
|---|---|---|
| Every story has a step | US-15 to US-19 step 2; US-20 step 1; US-21 step 5; the merge step 4 | Cross-read sections 1 and 5 |
| Every reader screen has a way back to Main | Yes | Section 3 |
| VerticalBuddy folder size and contents | About 38 MB, 212 files; `cad/verticalbuddy/archive` 18 MB, each 3MF about 5 MB; not a git repository | Listed on the owner's Mac, 2026-11-29 |
| BOM findings sourced | Both BOMs, `docs/builds/verticalbuddy-assembly.md` (VerticalBuddy), design 05 decision 10 | Read 2026-11-29 |
| Split does not change VerticalBuddy | The merged configuration of `firmware/verticalbuddy.yaml` (`esphome config --show`) differs from the single file before the split only in the intended places: the bridge globals, the widget ids added for the reader layout, the `${has_scale}` guards and the sensor reads moved to `common/scale-sht31.yaml`. Packages merged the `globals:` and `script:` lists from both files. | Diff of the two validated configurations, 2026-11-29 |
| Both builds compile on the host | The generated `main.cpp` of each unit passes `g++ -fsyntax-only` against ESPHome 2026.11.1's headers and the LVGL 9.6.0 headers, with one harmless deprecation warning. The reader's program names none of the scale or SHT31 sensors; VerticalBuddy's does. | ESPHome host-platform output and g++, 2026-11-29 |
| VerticalBuddy files safe to publish | Both 3MFs carry an empty `DesignerUserId`; the only name in them is the designer handle "Michael3DPrint". No file brought in contains a home path, a LAN address or an email address. `cad/verticalbuddy/archive` and `cad/verticalbuddy/logs` were left out (Q2). | Text scan of the unpacked 3MFs and of every file copied, 2026-11-29 |
| VerticalBuddy sync after the move | `scripts/vb_sync_check.py` passes all nine checks after the BOM edit, the attachment rebuild and the 3MF rebuild. The rebuilt 3MF differs from the old one only in the project description, the three attachment PDFs and the two model pictures (re-encoded). | `scripts/check.sh`, and a member-by-member comparison of the old and new 3MF, 2026-11-29 |
| Not established | A full ESP32 compile (blocked here, as for design 05); behavior on either device; whether the rebuilt 3MF opens and slices in Bambu Studio (VB-09) | Owner compiles, flashes and opens the 3MF |

## Note: the shared body split into files (2026-11-29)

The owner asked for the shared body to be split, which reverses the earlier one-file decision. This changes layout only, not behavior, so it needed no new design. `firmware/common/station.yaml` now holds the header, the substitution defaults and a `packages:` list: `core.yaml` (board, boot, logger, API, OTA, WiFi, HTTP), `hardware.yaml` (I2C, SPI, backlight, display, touch), `globals.yaml`, five script files by concern (`scripts-screens.yaml`, `scripts-requests.yaml`, `scripts-saves.yaml`, `scripts-empty-weight.yaml`, `scripts-tag-write.yaml`), `timers.yaml`, `nfc.yaml` and `screens.yaml`, which includes one file per screen from `pages/` in the original order.

How the no-change claim was established: `esphome config` output for both builds, parsed and compared with the version before the split, is identical except for the order of the script list. The host compile of both builds generated the same C++ as before apart from automatic id numbering and line markers. Not checked: an ESP32 compile and a run on the device (OI-28).

