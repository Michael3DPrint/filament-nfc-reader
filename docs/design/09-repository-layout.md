# 09: Repository layout (OI-32)
Status: BUILT 2026-12-05, approved by the owner the same day. Built in the five steps of section 5, each its own commit with `scripts/check.sh` green. Section 1 describes the layout before the move.

## 1. Write-up

### Goal
Put each kind of thing in one place: all documentation under `docs/` (software and hardware), all 3D models under their own directory, one place for repository tools, and firmware and tests together.

### What is wrong now
Read from `git ls-files` on `main`, 2026-12-05.
- Documentation lives in four places: `docs/` (software, reader hardware, status), `hardware/verticalbuddy/README.md` and `hardware/verticalbuddy/docs/` (VerticalBuddy guide, BOM, build instructions, 14 hardware designs), `hardware/case/README.md`, and `docs/wiring-diagram*.svg` beside prose.
- The reader's parts list is `docs/BOM.md`; VerticalBuddy's is under `hardware/`.
- Two series of design documents both start at 01: `docs/design/` (8 files) and `hardware/verticalbuddy/docs/design/` (14 files).
- 3D models sit inside `hardware/`, mixed with documentation: `hardware/case/` (a 3MF and two scripts) and `hardware/verticalbuddy/cad/` (42 files: 10 STLs, two 3MFs, renders, PDFs, a template and 14 scripts).
- Three places hold scripts: `scripts/`, `hardware/case/scripts/` and the scripts inside `hardware/verticalbuddy/cad/`.
- Host tests are in `tests/`, away from the firmware they test.

### Convention followed
Open-source 3D printer and electronics repositories usually split the top level by kind of work: `docs/`, `firmware/`, a CAD directory with the model source and the print-ready exports side by side, and one tools directory. This layout does the same, with no new tooling.

### Proposed layout
```
filament-nfc-reader/
  README.md  LICENSE  SECURITY.md  THIRD_PARTY_NOTICES.md  CLAUDE.md  standards.json  .gitignore
  docs/
    PROJECT_OVERVIEW.md         start here: the map of everything
    OPEN_ITEMS.md  TASK_LEDGER.md  ENGINEERING_STANDARDS.md  DOCUMENTATION_GUIDE.md
    guides/                     for people using the unit
      SETUP.md  USING.md
    builds/                     for people building a unit, hardware and software together
      reader.md                 (was docs/READER.md)
      verticalbuddy.md          (was hardware/verticalbuddy/README.md)
      verticalbuddy-assembly.md (was hardware/verticalbuddy/docs/build-instructions.md)
      verticalbuddy-display-board.md
      reader-case.md            (was hardware/case/README.md)
    reference/                  looked up, not read through
      API.md
      bom-reader.md  bom-verticalbuddy.md
      wiring-reader.svg  wiring-verticalbuddy.svg
    design/                     one numbered series for the software and UI
      one numbered series; the hardware designs were later condensed into 11-verticalbuddy-hardware.md
    images/                     screens/, plus hardware pictures (was hardware/verticalbuddy/docs/images)
  firmware/                     (was esphome/)
    filament-selector.yaml  verticalbuddy.yaml  station.h  station_core.h  secrets.yaml.example
    common/                     unchanged inside
    tests/                      (was tests/)  host tests and vendor/
  cad/                          all 3D models
    reader-case/
      src/                      build_case.py, make3mf_bbl.py
      3mf/                      the rigid-parts 3MF
    verticalbuddy/
      src/                      the 14 generator and check scripts, steps.sh
      stl/  3mf/  render/  attach/  template/  ref/
  scripts/                      repository tools only
    check.sh  check_standards.py  check_patterns.py  check_layout.py  check_links.py  vb_sync_check.py  mock_screens.py
```

### Decisions and why
1. **`hardware/` is removed.** What it held is either documentation (goes to `docs/builds`, `docs/reference`) or models (goes to `cad/`). The owner asked for documentation in one place and models in their own.
2. **Model scripts stay with their model** (`cad/<model>/src/`), because they are the source the STL and 3MF files are built from and they locate their files by relative path. `scripts/` then holds only tools that check or draw the repository.
3. **Hardware designs kept their own numbering** when the layout moved. They were later condensed into design 11, so there is one series.
4. **`esphome/` becomes `firmware/`.** It holds C++ headers and host tests as well as YAML. Alternative rejected: keep `esphome/` (less churn, but the name hides the headers). The ESPHome Builder copy on the owner's machine is unaffected: those files are copied by hand to `/config/esphome/`.
5. **Status documents stay at `docs/` top level** (`OPEN_ITEMS.md`, `TASK_LEDGER.md`, the standards and the guide), because `CLAUDE.md` and the ledger refer to them by those paths.

### Checked against published conventions (2026-12-05)
| Point | Source | Result |
|---|---|---|
| Separate directories for firmware, documentation and mechanical CAD, with BOMs and assembly guides under `docs/` | Mouser, "Using GitHub for hardware development"; the `cookiecutter-kicad` template (hardware, firmware, cad, docs); Digi-Key's maker tutorial (src, docs, media) | The layout matches. Those sources name the CAD directory `models/` or `cad/`; `cad/` is used here |
| Share the source files others would use to modify the design, with exports for people who only print | OSHWA, Best Practices for Open Source Hardware 1.0 | Met: generator scripts sit beside the STL and 3MF files in each `cad/<model>/` |
| `README`, `LICENSE` and `SECURITY.md` in the repository root | GitHub docs, community health files (root, `.github` or `docs` are all recognized; `.github` is checked first, then root, then `docs`) | Met by keeping them in the root. A license must be in the repository itself so clones carry it |
| Files over 50 MiB warn and over 100 MiB are blocked; very large or often-rebuilt binaries belong in Git LFS or releases | GitHub docs, About large files | The two 3MF files are about 5.4 MB each, far under the limits, so LFS is not needed now. Every rebuild stores a full new copy in history, and the repository is about 30 MB; watch this and move the 3MF files to GitHub releases if it grows. Not changed by this design |
| A tracked compiled file | Repository's own `.gitignore` lists `__pycache__/` and `*.pyc` | **Fails today:** one `.pyc` under the case scripts is tracked. Step 1 removes it |
| `.gitattributes` to mark binaries and fix line endings | GitHub docs on Git LFS and gitattributes recommend committing it | **Missing today.** Step 1 adds one marking `*.stl`, `*.3mf`, `*.png`, `*.pdf` as binary and normalizing text |

Not found as a published rule: any single required layout for 3D printer projects. Sources agree on the split (firmware, docs, CAD, tools), not on exact names, so the names here are a choice.

### Documentation that changes with the layout
The count is from `git grep` on 2026-12-05: `esphome/` appears in 30 files, `scripts/` in 24, `hardware/verticalbuddy` in 13, `hardware/case` in 13, and each moved document's old name in 5 to 15. Every one is rewritten in the commit that moves the file it names. The ones that describe the layout itself, and so get new text and not just new paths:

| Document | Change |
|---|---|
| `README.md` | the repository map and the links to the guides |
| `CLAUDE.md` | the "Where things are" list, the check description and the file names in the rules |
| `docs/PROJECT_OVERVIEW.md` | the document map and the reading order |
| `docs/DOCUMENTATION_GUIDE.md` | the "which file holds what" table and the change table, with the new paths |
| `docs/ENGINEERING_STANDARDS.md` | any named path |
| `docs/guides/SETUP.md` | the `esphome/` to `firmware/` paths and the Builder copy steps |
| `.gitignore`, `standards.json`, `.pii-guard-allow` | ignored CAD paths and any allowlisted path |
| the merged-file header comments in the sent YAML | name `firmware/` (generated; not in the repository) |
| `docs/TASK_LEDGER.md` and `docs/OPEN_ITEMS.md` | OI-32 row, and old paths inside older rows are left as history |

Done when: `scripts/check.sh` passes, including the new link check, and a search for each old path (`hardware/`, `esphome/`, `tests/`, the old document names) finds only history rows in the ledger and this design.

### Risks
| Risk | Mitigation |
|---|---|
| A moved file breaks a link, an include or a script path | Move with `git mv` (history is kept). `scripts/check.sh` already checks API paths, result messages and the VerticalBuddy sync (CAD, attachments, 3MF); extend it with a link check over every relative Markdown link and image |
| The CAD scripts find files by relative path | Move each script and its inputs together, then rebuild the STLs, 3MF and PDFs and confirm `vb_sync_check.py` passes without changing the outputs |
| The 3MF and PDF files embed or are checked against paths | The sync manifest records them; rebuild and rewrite the manifest in the same commit as the move |
| Old links from outside the repository | The owner says there are none, so nothing is done for them |
| The firmware headers move and the ESPHome Builder instructions name `esphome/` | Update `docs/guides/SETUP.md` and the merged-file header comments in the same commit |

## 5. Steps (each its own commit, check green between)
1. Hygiene and a safety net: remove the tracked `.pyc`, add `.gitattributes`, and add a check to `scripts/check.sh` that every relative Markdown link and image resolves (it passes on the current layout, so it can prove the later moves).
2. Move `esphome/` and `tests/` to `firmware/`; fix includes, `check.sh`, `check_standards.py`, `standards.json` and every document that names the old paths.
3. Move `hardware/case` and `hardware/verticalbuddy/cad` to `cad/`; fix script paths; rebuild outputs; manifest passes.
4. Move documentation into `docs/guides`, `builds`, `reference`, `design/verticalbuddy`, `archive` and `images` (`design/verticalbuddy` and `archive` were removed when the hardware designs were condensed into design 11); fix every link; update the overview's document map and `DOCUMENTATION_GUIDE.md`.
5. Remove the empty `hardware/` directory; update `CLAUDE.md`, `README.md`, the overview, the documentation guide, the standards documents and `.gitignore`; search for every old path.

Not checked: whether GitHub's rendering of the moved Markdown still resolves relative image paths (checked after step 4 by opening the pages).

## Amendment: print folder, LFS and config (2026-12-06)

The owner asked for three layout changes after a review against common practice for 3D-model repositories. Printable output moved to `cad/<build>/print/` (`stl/`, `3mf/`, `attach/`), apart from `src/`. `*.3mf` files are stored with Git LFS from this change on; earlier commits keep the plain files, because history was not rewritten. The VerticalBuddy finished-build render has one copy, `cad/verticalbuddy/render/assembled.png`, which the 3MF and the assembly guide both use. The check configuration moved from the root to `scripts/standards.json`.
