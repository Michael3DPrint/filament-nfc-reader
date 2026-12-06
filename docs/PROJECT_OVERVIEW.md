# Filament NFC Reader: overview
This project is a small ESP32-S3 touchscreen unit that shows what is loaded in a Bambu Lab AMS and assigns a spool to a slot when its NFC tag is scanned. It looks the spool up in Spoolman and records the assignment through Bambuddy. It also sets a spool's empty spool weight and writes and links NFC tags (design 05). It comes in two builds that share one firmware body (design 06): the reader, in a small case, and VerticalBuddy, a stand with a spool scale and a shelf temperature and humidity sensor that also shows the shelf climate and saves a spool's weight. It was built for the owner's own printer. `README.md` is the starting point for anyone building one.

## Reading order
1. `CLAUDE.md`
2. this file
3. `docs/ENGINEERING_STANDARDS.md`
4. `docs/OPEN_ITEMS.md`

## Document map
The table lists every document, and `scripts/check.sh` fails if a file under `docs/design` is missing from it.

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
| `docs/builds/verticalbuddy.md` | VerticalBuddy guide (parts, wiring, scale configuration, screens, troubleshooting) and its folder: CAD, STLs, 3MF, its BOM (`docs/reference/bom-reader.md`), build instructions, display board data and its own design history (`docs/design/01` to `15`) |
| `docs/reference/API.md` | every outside call the firmware and setup make, with behavior notes |
| `docs/reference/wiring-reader.svg` | PN532 to display board wiring (reader) |
| `docs/reference/wiring-verticalbuddy.svg` | VerticalBuddy wiring: PN532, HX711 and SHT31 |
| `docs/images/screens/` | one mock picture per screen (sample data): `reader-*` for the reader (design 06), `vb-*` for VerticalBuddy and the shared screens (design 05) |
| `cad/reader-case/README.md` | the reader's printable case and print settings |
| `docs/ENGINEERING_STANDARDS.md` | the rules and the definition of done |
| `docs/DOCUMENTATION_GUIDE.md` | where each kind of content goes, what to update on a change, writing rules |
| `docs/design/01-readme-completeness.md` | sourced facts and plan for finishing the README, diagrams and BOM |
| `docs/design/02-documentation-guide.md` | plan for the documentation guide and the two documentation checks |
| `docs/design/03-spool-scale.md` | plan for the HX711 spool scale: weight read after a tag scan, board in the case pillar, load cell external |
| `docs/design/04-scale-and-sht31-firmware.md` | plan for the scale and SHT31 firmware entries: weight on the Confirm screen, calibration keys, readings to Home Assistant |
| `docs/design/05-station-ui.md` | plan for the station UI: AMS and shelf climate on Main, Spool screen with weigh and save, tag linking, assign from a scan, on-screen scale calibration |
| `docs/design/06-reader-and-verticalbuddy-builds.md` | plan for one repository with two options: the reader without the scale and VerticalBuddy with it, sharing one firmware body; VerticalBuddy moves in; BOM check |
| `docs/design/07-home-screen.md` | plan for the home screen: AMS slots on top, Scan spool and Config buttons below; the live scale reading moves to the Scale screen |
| `docs/design/08-pattern-audit-and-fix-plan.md` | audit of repeated code and screen patterns, the slot card redesign and the seven-step fix plan, built (OI-31) |
| `docs/design/09-repository-layout.md` | the proposed directory layout: docs, firmware, cad and scripts in one place each, awaiting approval |
| `docs/OPEN_ITEMS.md` | live status |
| `docs/TASK_LEDGER.md` | history of finished work |
