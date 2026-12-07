# Documentation guide

One home per fact, in the form that suits it. This guide says which form and file to use, what to update when something changes, and how to write.

## Which form for which content

| Content | Form | Example here |
|---|---|---|
| A flow with branches, or a physical layout | Diagram (Mermaid for flows, SVG for wiring) | Screen flow, wiring diagram |
| What a screen looks like | One picture per screen, placed next to the text about that screen, at `width="360"` | `docs/images/screens/` |
| Facts a reader looks up: values, parts, calls, messages, symptoms | Table | BOM, API calls, troubleshooting |
| Short parallel facts, or steps in a fixed order | Bullet list, or numbered list for steps | Setup steps, "behavior you will notice" |
| Reasoning: why, trade-offs, caveats | Narrative paragraph, with the point first | "How it works" introduction, design documents |
| Open work and finished work | The open-items list and the ledger, nowhere else | `docs/OPEN_ITEMS.md`, `docs/TASK_LEDGER.md` |

- One subject per diagram or picture: one flow, one screen, one build.
- Split a diagram when its labels overlap at GitHub's page width.
- Start a Mermaid flowchart with `%%{init: {"flowchart": {"useMaxWidth": false}}}%%` unless it is much wider than tall, or GitHub cuts off its bottom.
- A diagram, a table and a list that describe the same thing must agree (the screen-flow diagram and the result-message table, for example).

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
| Rules for working here | `CLAUDE.md` (short rules), `docs/ENGINEERING_STANDARDS.md` (full rules) |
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
| Part list, dimensions | `cad/verticalbuddy/src/build_model.py` and `cad/verticalbuddy/print/stl/` | `cad/verticalbuddy/print/3mf/`, `docs/reference/bom-verticalbuddy.md`, `docs/builds/verticalbuddy-assembly.md`, the images in `docs/images/verticalbuddy/` |
| Parts, quantities, screws | `docs/reference/bom-verticalbuddy.md` | `docs/builds/verticalbuddy-assembly.md`, `cad/verticalbuddy/print/attach/BOM.pdf`, the 3MF |
| Steps | `docs/builds/verticalbuddy-assembly.md` | `cad/verticalbuddy/print/attach/Assembly.pdf`, the 3MF, `docs/images/verticalbuddy/` |
| Project tab of the 3MF (title, description, pictures) | `cad/verticalbuddy/src/make3mf.py` and `cad/verticalbuddy/print/attach/description.html` | the documents it is built from |
| Wiring, pins | `docs/reference/wiring-verticalbuddy.svg`, `docs/builds/verticalbuddy-display-board.md`, `firmware/common/scale-sht31.yaml` | `docs/builds/verticalbuddy-assembly.md` Part A, `cad/verticalbuddy/print/attach/Wiring.pdf`, the 3MF |
| Print settings | `cad/verticalbuddy/src/make3mf.py` | the print settings table in `docs/builds/verticalbuddy-assembly.md` |

After a change:
1. A CAD change: re-run the install tests, regenerate the STLs, then the images, then the 3MF.
2. A document change: rebuild the attachments with `python3 cad/verticalbuddy/src/build_attachments.py` (needs pandoc and wkhtmltopdf), then the 3MF with `python3 cad/verticalbuddy/src/make3mf.py` (needs trimesh and numpy).
3. A change to the stage images: `bash cad/verticalbuddy/src/steps.sh` (needs trimesh, numpy and manifold3d; run `python3 cad/verticalbuddy/src/check.py` and `harness.py` first, they write `out/wire_paths.npy` and `out/harness_path.npy`), then copy `out/steps/*.png` to `docs/images/verticalbuddy/`. A change to the finished-build render: `cad/verticalbuddy/src/export_scene.py`, `cad/verticalbuddy/src/make_screen_ui.py`, then `cad/verticalbuddy/src/render_scene.py` (needs bpy),. `render/assembled.png` is the one copy, used by the 3MF and by the assembly guide.
4. Record the rebuild with `python3 scripts/vb_sync_check.py write`, then run it without `write` and read every line. A SKIP is not a pass; fix the failure, not the checker.

Printable output (STLs, the 3MF, the embedded documents) lives under `cad/<build>/print/`, apart from the generators in `src/`. `*.3mf` files are stored with Git LFS (`.gitattributes`): run `git lfs install` once after cloning, and note that GitHub's "Download ZIP" holds pointer files for them, so download a 3MF from its file page. Generated files go to their folder (STLs to `cad/verticalbuddy/print/stl/`, the project to `cad/verticalbuddy/print/3mf/`), never next to the source, and scripts use paths relative to their own folder. A CAD dimension is a design value, and a CAD claim says it was computed, until the owner records a measured or fitted result. The owner has no calipers: never ask for a caliper measurement.

## Writing rules
- Open each section and paragraph with the point the reader needs; support follows.
- Write full sentences with one complete thought each. Use fragments only in table cells and list items.
- Give each fact one home and link to it. Use one word for one thing ("I2C socket", "Result screen").
- US spelling. No first person. No em dash. No filler ("robust", "seamless", "note that").
- Name YAML keys, never line numbers. Test counts and commit hashes appear only in the ledger.
- Say how a claim was established ("measured from the mesh", "read from the source", "the owner said") and what was not checked.
- Read the page aloud before finishing and fix every place you stumble.

## Enforced by the build

`scripts/check.sh` runs these and stops on the first failure. A check that cannot run is a failure.
- `scripts/check_standards.py`: ledger row for a finished item; designs in the overview map with a valid `Status:` line; no test counts, hashes or line citations in live documents; 400-line limit; no secret, private network address or em dash; no Bambu account id in a `.3mf`.
- `scripts/check_docs.py`: no retired name (`retired_terms`); no repeated sentence of 70 or more characters; no flowchart in a BUILT design; every cited file path or code name exists (`doc_token_ok` lists outside or historical names with a reason); every document in the overview map; `CLAUDE.md` under its line limit; a check that examines nothing fails.
- `scripts/check_patterns.py`, `scripts/check_layout.py`: shared screen parts used; no widget off the screen or partly overlapping a button.
- `scripts/check_links.py`: every relative link and image resolves.
- Search over the guides: no line-number citations. Every `/api/v1/` path, result message and `CHANGE ME` key in the firmware is in `docs/reference/API.md`, `docs/guides/USING.md` or the setup guides. `firmware/secrets.yaml` is not tracked.
- Host tests of the station logic.
- `scripts/vb_sync_check.py`: VerticalBuddy STLs, attachments and 3MF match their sources.
- `esphome config` for both units with dummy secrets.

Everything else here is checked in review.
