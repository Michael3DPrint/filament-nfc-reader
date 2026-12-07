# Engineering standards (Filament NFC Reader)
Applies to every change, by every contributor (human or AI). Checks marked **[build]** are enforced by `scripts/check.sh`; the rest are enforced in review.

## 0. Process rule: design before code
For any new feature or behavior change, write `docs/design/NN-name.md` FIRST and show it. Every design has a `Status:` line and a **write-up**: goal, decisions and why, alternatives rejected, risks, open questions, test plan. A design that adds or changes a screen or an interface also has:
1. **Wireframe(s)** (ASCII is fine) of every new or changed screen or interface.
2. **Flowchart** of the flow, including error and empty paths.
3. **Data-flow diagram**: which part calls which, and what flows back.
A section that does not apply (a hardware or repository design has no screen) says "Not applicable" and why, or is left out. Code comes after the write-up. Tiny fixes (a few lines, no new behavior) are exempt. A change to something just reviewed gets an amendment section.

## 1. Language and style (ESPHome YAML with C++ lambdas)
- The firmware passes `esphome config` with no errors. **[build]** A warning is read and either fixed or named in the ledger row. **[review]**
- Every value a user must change is marked `CHANGE ME` and is a placeholder, never a real address. **[review]**
- Source files (YAML, Python, shell, headers) stay within 400 lines. An exception is listed in `standards.json` with its reason; today that is `firmware/station_core.h` only. **[build]**
- Lambdas: keep decisions (tag-UID normalization, response parsing) in small, separately readable blocks. Pure logic that can move out of the YAML into a testable header should. **[review]**

## 2. Architecture
One device, three outside services (Bambuddy, Spoolman, optional Home Assistant). The device makes five writes to them, each sent once after a button press on a screen that shows what will change: the slot assignment (Confirm or Loaded into AMS), the spool weight and the tag link (Bambuddy), and the spool's empty weight and the brand's default empty weight (Spoolman). Writing an NFC tag is a sixth, local write, made only after a confirmation (two for a tag that is already linked) and checked by reading the tag back. Design 05 records why each was added; the owner asked for them on 2026-11-29.

## 3. Resilience and operations
- Every network call has a timeout. Retry only idempotent reads, bounded, with backoff. **Never retry a write to Bambuddy or Spoolman.** The tag write is the one exception: it is retried once, because the read-back proves whether the first attempt worked and a second write to the same tag repeats the same bytes.
- On failure keep the last good screen data and show what failed and what to do.
- The slot assignment shows spool and color for confirmation first, is a single attempt, and refuses with a reason (unknown tag, no slot selected).
- Log failures with a tag and a reason, never secrets.

## 4. Security and privacy
- Secrets only in `firmware/secrets.yaml` (git-ignored), referenced with `!secret`. **[build: check_standards.py, check.sh]**
- Server addresses, WiFi names and serial numbers of the owner's setup never appear in the repository; use `YOUR-...-HOST` placeholders. A private network address in a text file fails the build (the documented example `192.168.1.50` is allowed); WiFi names and serial numbers are caught in review. The owner's own pii-guard commit hook (allowlist `.pii-guard-allow`) is not part of this repository and was not checked here. **[build, review]**
- Plain HTTP on a trusted LAN only; do not expose the services to the internet. **[review]**
- Writes to the owner's systems are never sent as a "test": use `esphome config` or a local mock server and ask the owner to flash and try.
- Print-project files (`.3mf`) carry no Bambu account id; the build fails on a non-empty `DesignerUserId` or user id field. **[build]**
- New dependencies need a reason in the ledger; prefer none.

## 5. Documentation
- Follow `docs/DOCUMENTATION_GUIDE.md` for where each kind of content goes, what to update when something changes, and how to write. **[review]**
- Status lives in `docs/OPEN_ITEMS.md` (live) and `docs/TASK_LEDGER.md` (history) only. Other documents carry no test counts, commit hashes or line numbers; refer to a YAML key instead. **[build]**
- A finished item has a ledger row. **[build]** Every design doc is listed in the overview's document map. **[build]**
- A design doc has a lifecycle. Its first `Status:` word is DESIGNED (written, not fully built) or BUILT, and the line carries no test claim such as "not printed" or "not flashed": results go in the ledger or an open item. **[build]** A superseded or duplicate design is deleted in the commit that lands its replacement, and history keeps it. **[review]**
- A claim that something is untested, unprinted or unverified lives in one "Not verified" list that names the open item which would settle it, so closing the item forces the edit. When the owner reports a result, every document that carried the claim is updated in the same commit. **[review]**
- Every API path, result message and `CHANGE ME` key in the firmware is in the documentation. **[build]**
- One name for each thing, one home for each fact. A name the firmware retired is listed under `retired_terms` in `standards.json` and fails the build if a document uses it; a sentence of 70 or more characters repeated in two documents fails; a BUILT design carries no flowchart (the flow lives in `docs/guides/USING.md`); a file path or code name a document cites must exist, or be listed under `doc_token_ok` with a reason. When a name changes, add the old one to `retired_terms` in the same change. **[build: check_docs.py]**
- No em dash in any text file (the owner's writing preference). **[build]**

## 6. Testing
- `esphome config` proves the file is valid, not that it works. Behavior on the device (display, touch, NFC read, HTTP calls) is verified by the owner flashing and trying it; say so in the ledger row. **[review]**
- Use recorded, redacted fixtures for contracts with outside services if a mock server is ever added.

## 7. Definition of done
`scripts/check.sh` is green; the open-items row is updated; a ledger row is added when an item is finished; every design the change touches has its status and its claims re-read and matches what was built; and the report says what was not verified.

## 8. Commits
When a task is done, commit it and push to `main` (the owner's standing instruction; there are no feature branches). A commit holds one concern, ends with the co-author line, and is made only with `scripts/check.sh` green. Never `--no-verify`. Never create or push a new repository without the owner's say-so. Commits use the owner's GitHub login and its no-reply address.
