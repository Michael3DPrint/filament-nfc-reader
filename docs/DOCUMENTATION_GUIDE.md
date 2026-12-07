# Documentation guide

Each fact belongs in one place, in the form that suits it, and every place that repeats it must change together. This guide says which form and which file to use, what to update when something changes, and how to write. It is for anyone who edits this repository, human or AI.

## Which form for which content

| Content | Form | Example here |
|---|---|---|
| A flow with branches, or a physical layout | Diagram (Mermaid for flows, SVG for wiring) | Screen flow, wiring diagram |
| What a screen looks like | One picture per screen, placed next to the text about that screen, at `width="360"` | `docs/images/screens/` |
| Facts a reader looks up: values, parts, calls, messages, symptoms | Table | BOM, API calls, troubleshooting |
| Short parallel facts, or steps in a fixed order | Bullet list, or numbered list for steps | Setup steps, "behavior you will notice" |
| Reasoning: why, trade-offs, caveats | Narrative paragraph, with the point first | "How it works" introduction, design documents |
| Open work and finished work | The open-items list and the ledger, nowhere else | `docs/OPEN_ITEMS.md`, `docs/TASK_LEDGER.md` |

Keep each diagram and picture to one subject: one flow per diagram, one screen per picture, one build per wiring diagram. Split a diagram when its labels overlap at GitHub's page width. Start a Mermaid flowchart with the line `%%{init: {"flowchart": {"useMaxWidth": false}}}%%` unless it is much wider than it is tall, because GitHub otherwise scales the diagram up on a wide window inside a frame of fixed height and cuts off its bottom. A diagram, a table and a list that describe the same thing must agree. The screen-flow diagram and the result-message table are one example.

## Where each kind of content lives

| Content | Home |
|---|---|
| What the unit is, the two builds, links to the guides (kept short) | `README.md` |
| Building the reader: parts, wiring, case, reader-only screens | `docs/builds/reader.md` |
| Building VerticalBuddy: parts, wiring, scale configuration, its screens and troubleshooting | `docs/builds/verticalbuddy.md` |
| Services, configuration, tagging, flashing, shared troubleshooting | `docs/guides/SETUP.md` |
| Screens, result messages, shared behavior | `docs/guides/USING.md` |
| Parts and quantities | `docs/reference/bom-reader.md` (reader), `docs/reference/bom-verticalbuddy.md` (VerticalBuddy) |
| Every outside call and its behavior | `docs/reference/API.md` |
| Wiring | `docs/reference/wiring-reader.svg` (reader) and `docs/reference/wiring-verticalbuddy.svg`, with the pin tables in `docs/builds/reader.md` and `docs/builds/verticalbuddy-assembly.md` |
| Case files, print settings, fastening | `docs/builds/reader-case.md` |
| VerticalBuddy assembly: wiring, steps, print settings, what is not verified | `docs/builds/verticalbuddy-assembly.md` |
| Display module, socket and pocket data with sources | `docs/builds/verticalbuddy-display-board.md` |
| What the repository contains and in what order to read it | `docs/PROJECT_OVERVIEW.md` |
| Rules for working here | `CLAUDE.md`, `docs/ENGINEERING_STANDARDS.md` |
| A plan for a change, written before the code | `docs/design/NN-name.md` |
| Open work, finished work | `docs/OPEN_ITEMS.md`, `docs/TASK_LEDGER.md` |
| The secrets template | `firmware/secrets.yaml.example` |

Other files link to the home instead of repeating the fact.

## When something changes, update these

| Change | Update |
|---|---|
| A key or default in the firmware that a user may edit | The "What to change and where" tables in `docs/guides/SETUP.md` (or the VerticalBuddy guide for its own keys) and the `CHANGE ME` comment in the YAML |
| An outside call (path, header, body, timing) | `docs/reference/API.md`, and the architecture diagram in `README.md` if the flow changes |
| A screen or a message the unit shows (and its mock picture in `docs/images/screens/`, one file per screen) | The screen-flow diagram, the result-message table and the behavior bullets in `docs/guides/USING.md`, or the "On the screen" section of the build's guide if only one build shows it |
| The look: a color, a font size, the header, a bottom-row button or the slot card | The substitutions at the top of `firmware/common/station.yaml` (`c_` colors, `f_` font roles) or the shared pieces in `firmware/common/parts/`, the three colors repeated in `firmware/station.h`, and the screen mocks (`python3 scripts/mock_screens.py`). `scripts/check_patterns.py` fails when a screen goes around them, and `scripts/check_layout.py` fails when a widget lies off the 480 x 320 screen or two buttons overlap partly. |
| Wiring, a pin or a socket | The SVG, the build's pin table, the BOM if parts change, and the troubleshooting rows |
| A part or a quantity | `docs/reference/bom-reader.md`, and `docs/builds/reader-case.md` if it is a printed part or a fastener |
| A printed file or a print setting | The tables in `docs/builds/reader-case.md`, and the BOM if fastener sizes change |
| A minimum or tested software version | The software table and tested-versions sentence in `docs/guides/SETUP.md`, and the header of `docs/reference/API.md` |
| A new feature or a changed behavior | A design document first, listed in the overview's document map |
| A design finished, replaced or duplicated | Its `Status:` word (DESIGNED to BUILT); its flowchart is replaced by a link to `docs/guides/USING.md`; a superseded design is deleted in the same commit as its replacement; the overview row |
| The owner reports a test, print or flash result | The open item, the ledger row, and every document that said it was untested, unprinted or unverified (search for the claim) |
| Anything finished | A ledger row, and remove it from the open-items list |
| A rule or a check | The rule in `docs/ENGINEERING_STANDARDS.md`, its summary in `CLAUDE.md`, the list under "Enforced by the build" in this guide, and the check script itself, in one commit |
| A fact that could not be verified | Say so next to the claim, and add an open-items row if the owner can settle it |

## VerticalBuddy: CAD, attachments and the 3MF

VerticalBuddy's printed parts and its Bambu Studio project are built from scripts in `cad/verticalbuddy/src/`, so its facts have homes in code as well as in documents. Change the home first, then each dependent, then run `python3 scripts/vb_sync_check.py`.

| Fact | Home | Must also agree |
|---|---|---|
| Part list, dimensions | `cad/verticalbuddy/src/build_model.py` and `cad/verticalbuddy/stl/` | `cad/verticalbuddy/3mf/`, `docs/reference/bom-verticalbuddy.md`, `docs/builds/verticalbuddy-assembly.md`, the images in `docs/images/verticalbuddy/` |
| Parts, quantities, screws | `docs/reference/bom-verticalbuddy.md` | `docs/builds/verticalbuddy-assembly.md`, `cad/verticalbuddy/attach/BOM.pdf`, the 3MF |
| Steps | `docs/builds/verticalbuddy-assembly.md` | `cad/verticalbuddy/attach/Assembly.pdf`, the 3MF, `docs/images/verticalbuddy/` |
| Project tab of the 3MF (title, description, pictures) | `cad/verticalbuddy/src/make3mf.py` and `cad/verticalbuddy/attach/description.html` | the documents it is built from |
| Wiring, pins | `docs/reference/wiring-verticalbuddy.svg`, `docs/builds/verticalbuddy-display-board.md`, `firmware/common/scale-sht31.yaml` | `docs/builds/verticalbuddy-assembly.md` Part A, `cad/verticalbuddy/attach/Wiring.pdf`, the 3MF |
| Print settings | `cad/verticalbuddy/src/make3mf.py` | the print settings table in `docs/builds/verticalbuddy-assembly.md` |

After a change:
1. A CAD change: re-run the install tests, regenerate the STLs, then the images, then the 3MF.
2. A document change: rebuild the attachments with `python3 cad/verticalbuddy/src/build_attachments.py` (needs pandoc and wkhtmltopdf), then the 3MF with `python3 cad/verticalbuddy/src/make3mf.py` (needs trimesh and numpy).
3. A change to the stage images: `bash cad/verticalbuddy/src/steps.sh` (needs trimesh, numpy and manifold3d; run `python3 cad/verticalbuddy/src/check.py` and `harness.py` first, they write `out/wire_paths.npy` and `out/harness_path.npy`), then copy `out/steps/*.png` to `docs/images/verticalbuddy/`. A change to the finished-build render: `cad/verticalbuddy/src/export_scene.py`, `cad/verticalbuddy/src/make_screen_ui.py`, then `cad/verticalbuddy/src/render_scene.py` (needs bpy), and copy `assembled.png` to `docs/images/verticalbuddy/s7_assembled.png`.
4. Record the rebuild with `python3 scripts/vb_sync_check.py write`, then run it without `write` and read every line. A SKIP is not a pass; fix the failure, not the checker.

Generated files go to their folder (STLs to `cad/verticalbuddy/stl/`, the project to `cad/verticalbuddy/3mf/`), never next to the source, and scripts use paths relative to their own folder. A CAD dimension is a design value, and a CAD claim says it was computed, until the owner records a measured or fitted result. The owner has no calipers: never ask for a caliper measurement.

## Writing rules

- Open each section and each paragraph with the point the reader needs, and put supporting detail after it.
- Write full sentences that each carry one complete thought. Avoid runs of very short sentences, and use fragments only in table cells and list items.
- Do not repeat a fact in two files; give it one home and link to that.
- Use US spelling, and use one word for one thing (for example "I2C socket" and "Result screen").
- Name YAML keys, never line numbers. Do not put test counts or commit hashes in any document except the ledger.
- Say how a claim was established ("measured from the mesh", "read from the source", "the owner said") and what was not checked. Do not use first person in repository documents.
- Avoid stock phrases and filler, such as "robust", "seamless" or "note that".
- Do not use an em dash; rewrite the sentence.
- Read the page aloud before you finish, and fix every place you stumble.

## Enforced by the build

`scripts/check.sh` runs these checks and stops on the first failure. A check that cannot run is a failure.
- `scripts/check_standards.py`: a finished open item has a ledger row; every design document is in the overview's document map and opens with `Status: DESIGNED` or `Status: BUILT` with no test claim in it; live documents carry no test counts, commit hashes or line citations; source files stay within the line limit; no secret, private network address or em dash in a text file; no Bambu account id in a `.3mf`.
- `scripts/check_patterns.py` and `scripts/check_layout.py`: screens use the shared colors, fonts, header, button and slot-card parts, and no widget lies off the 480 x 320 screen or overlaps another button partly.
- `scripts/check_docs.py`: no retired name (`retired_terms` in `standards.json`); no sentence of 70 or more characters in two documents; no flowchart in a BUILT design (the screen flow lives in `docs/guides/USING.md`); every file path or code name a document cites in backticks exists in the repository (outside or historical names are listed with a reason under `doc_token_ok`); every document is in the overview map; `CLAUDE.md` stays under its line limit; a check that examines nothing fails.
- `scripts/check_links.py`: every relative link and image resolves.
- A document cites a line number (a search over the guides).
- A `/api/v1/` path, a result message or a `CHANGE ME` key in the firmware is missing from `docs/reference/API.md`, `docs/guides/USING.md` or the setup guides; the host tests of the station logic fail; `firmware/secrets.yaml` is tracked.
- `scripts/vb_sync_check.py`: VerticalBuddy's STLs, attachments and 3MF are out of step with their sources.
- `esphome config` fails for either unit with dummy secrets.

Everything else in this guide is checked in review.
