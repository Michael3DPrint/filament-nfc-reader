# Filament NFC Reader: overview
This project is a small ESP32-S3 touchscreen unit that shows what is loaded in a Bambu Lab AMS and assigns a spool to a slot when its NFC tag is scanned. It looks the spool up in Spoolman and records the assignment through Bambuddy. It also sets a spool's empty spool weight and writes and links NFC tags (design 05). It comes in two builds that share one firmware body (design 06): the reader, in a small case, and VerticalBuddy, a stand with a spool scale and a shelf temperature and humidity sensor that also shows the shelf climate and saves a spool's weight. It was built for the owner's own printer. `README.md` is the starting point for anyone building one.

## Reading order
1. `CLAUDE.md`
2. this file
3. `docs/ENGINEERING_STANDARDS.md`
4. `docs/OPEN_ITEMS.md`

## Document map
The table lists every document and folder, grouped as the repository is laid out: `docs/guides` for using a unit, `docs/builds` for building one, `docs/reference` for lookups, `docs/design` for plans, `cad/` for models, `firmware/` for code and `scripts/` for repository tools. `scripts/check.sh` fails if a file directly under `docs/design` is missing from it.

| Document | What it covers |
|---|---|
| `README.md` | short overview: what it is, the two builds, links to the guides |
| `docs/builds/reader.md` | building the reader: parts, wiring, case |
| `docs/guides/SETUP.md` | services, configuration, tagging, flashing, troubleshooting |
| `docs/guides/USING.md` | screens, result messages, behavior |
| `LICENSE` | the Apache License 2.0 that covers the project |
| `THIRD_PARTY_NOTICES.md` | licenses of the programs the project talks to or builds with |
| `SECURITY.md` | how to report a problem, design limits, what was checked |
| `docs/reference/bom-reader.md` | parts list for the reader |
| `docs/builds/verticalbuddy.md` | VerticalBuddy guide: parts, wiring, scale configuration, screens, troubleshooting |
| `docs/builds/verticalbuddy-assembly.md` | VerticalBuddy assembly steps and print settings |
| `docs/builds/verticalbuddy-display-board.md` | the display board's sockets, pins and dimensions that VerticalBuddy depends on |
| `docs/reference/bom-verticalbuddy.md` | parts list for VerticalBuddy |
| `docs/design/11-verticalbuddy-hardware.md` | VerticalBuddy's hardware design: the decisions, the computed checks behind the current build and the risks. Earlier drafts and the arm-era designs were removed and stay in the repository history |
| `docs/images/verticalbuddy/` | stage pictures and the render used by the assembly guide and the 3MF |
| `docs/reference/API.md` | every outside call the firmware and setup make, with behavior notes |
| `docs/reference/wiring-reader.svg` | PN532 to display board wiring (reader) |
| `docs/reference/wiring-verticalbuddy.svg` | VerticalBuddy wiring: PN532, HX711 and SHT31 |
| `docs/images/screens/` | one mock picture per screen (sample data): `reader-*` for the reader (design 06), `vb-*` for VerticalBuddy and the shared screens (design 05) |
| `docs/builds/reader-case.md` | the reader's printable case, print settings and fastening |
| `cad/reader-case/` | the case generator (`src/`) and the owner's re-saved 3MF (`3mf/`) |
| `cad/verticalbuddy/` | VerticalBuddy's CAD: generators and tests (`src/`), STLs, the 4-plate 3MF, its embedded PDFs (`attach/`), renders and the 3MF template |
| `firmware/` | the two unit files, the shared body in `common/`, the C++ headers and their host tests in `tests/` |
| `scripts/` | repository tools only: `check.sh` and the checks it runs, and `mock_screens.py` |
| `docs/ENGINEERING_STANDARDS.md` | the rules and the definition of done |
| `docs/DOCUMENTATION_GUIDE.md` | where each kind of content goes, what to update on a change, writing rules |
| `docs/design/01-readme-completeness.md` | sourced facts and plan for finishing the README, diagrams and BOM |
| `docs/design/02-documentation-guide.md` | plan for the documentation guide and the two documentation checks |
| `docs/design/04-scale-and-sht31-firmware.md` | plan for the scale and SHT31 firmware entries: weight on the Confirm screen, calibration keys, readings to Home Assistant |
| `docs/design/05-station-ui.md` | plan for the station UI: AMS and shelf climate on Main, Spool screen with weigh and save, tag linking, assign from a scan, on-screen scale calibration |
| `docs/design/06-reader-and-verticalbuddy-builds.md` | plan for one repository with two options: the reader without the scale and VerticalBuddy with it, sharing one firmware body; VerticalBuddy moves in; BOM check (its paths are superseded by design 09) |
| `docs/design/07-home-screen.md` | plan for the home screen: AMS slots on top, Scan spool and Config buttons below; the live scale reading moves to the Scale screen |
| `docs/design/08-pattern-audit-and-fix-plan.md` | audit of repeated code and screen patterns, the slot card redesign and the seven-step fix plan, built (OI-31) |
| `docs/design/09-repository-layout.md` | the directory layout: docs, firmware, cad and scripts in one place each |
| `docs/design/12-station-core-structure.md` | how `firmware/station_core.h` is organized: which rules are members of `Spool`, the scale reading and calibration types, and the reason enum |
| `docs/design/10-design-lifecycle-rules.md` | the rules that keep design documents and "not tested" claims in step with reality, and the check that enforces the status line |
| `docs/OPEN_ITEMS.md` | live status |
| `docs/TASK_LEDGER.md` | history of finished work |
