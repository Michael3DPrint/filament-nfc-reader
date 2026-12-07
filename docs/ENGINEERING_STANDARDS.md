# Engineering standards

Applies to every change by every contributor, human or AI. **[build]** means `scripts/check.sh` enforces it. **[review]** means a reader checks it.

## 1. Design before code
- A new feature or behavior change starts with `docs/design/NN-name.md`, shown to the owner before any code. Tiny fixes (a few lines, no new behavior) are exempt. A change to a design just reviewed gets an amendment section.
- A design has a `Status:` line, then: goal, decisions and why, alternatives rejected, risks, open questions, test plan.
- A design that adds or changes a screen or interface also has wireframes of every changed screen and a data-flow diagram. A flowchart is allowed while the design is DESIGNED; once BUILT, the flow lives only in `docs/guides/USING.md`. A section that does not apply says "Not applicable" and why.
- `Status:` starts with DESIGNED (written, not fully built) or BUILT and carries no test claim. Results go in the ledger or an open item. **[build]**
- A superseded or duplicate design is deleted in the commit that lands its replacement. **[review]**

## 2. Code
- `esphome config` passes for both units. A warning is fixed or named in the ledger row. **[build]**
- Source files (YAML, Python, shell, headers) stay within 400 lines. The only exception is `firmware/station_core.h`, listed with its reason in `scripts/standards.json`. **[build]**
- Decisions (tag-UID normalization, response parsing, save blocking) go in small testable blocks. Logic that can leave the YAML for `firmware/station_core.h` does, with a host test. **[review]**
- Screens use the shared colors, fonts, header, buttons and slot card, and no widget lies off the 480 x 320 screen or overlaps another button partly. **[build]**
- A value the user must change is marked `CHANGE ME` and is a placeholder. **[review]**

## 3. Safety and operations
- The device makes these writes, each sent once after a button press on a screen that shows what will change: slot assignment (Bambuddy), spool weight and tag link (Bambuddy), spool empty weight and brand default empty weight (Spoolman). Writing an NFC tag is a local write after confirmation, checked by reading the tag back. Design 05 records why each exists.
- Every network call has a timeout. Retry only idempotent reads, bounded, with backoff. Never retry a write to Bambuddy or Spoolman. The tag write is retried once, because the read-back proves whether the first attempt worked.
- On failure keep the last good screen data and show what failed and what to do.
- Log failures with a tag and a reason, never secrets.
- Secrets only in `firmware/secrets.yaml` with `!secret`. A tracked `secrets.yaml`, a private key or a long literal key fails the build. **[build]**
- Owner-specific addresses, WiFi names and serial numbers never appear in the repository. A private network address fails the build (the documented `192.168.1.50` is allowed); WiFi names and serials are caught in review. The owner's own pii-guard hook (`.pii-guard-allow`) is outside this repository and was not checked. **[build, review]**
- Plain HTTP on a trusted LAN only; never expose the services to the internet.
- Never send a write to the owner's systems as a test. Use `esphome config`, host tests or a local mock server, then ask the owner to flash and try.
- A `.3mf` carries no Bambu account id: `DesignerUserId` and user id fields are empty. **[build]**
- A new dependency needs a reason in the ledger. Prefer none.

## 4. Documentation
The guide `docs/DOCUMENTATION_GUIDE.md` has the file map, the change table and the writing rules.
- One home per fact; other files link to it. A repeated sentence of 70 or more characters fails. **[build]**
- Status lives only in `docs/OPEN_ITEMS.md` and `docs/TASK_LEDGER.md`. Other documents carry no test counts, commit hashes or line numbers; name the YAML key instead. **[build]**
- A finished item has a ledger row. Every design is in the overview's document map. **[build]**
- One name per thing. When a name changes, add the old one to `retired_terms` in `scripts/standards.json` in the same change. **[build]**
- A cited file path or code name must exist, or be listed under `doc_token_ok` in `scripts/standards.json` with a reason. **[build]**
- Every API path, result message and `CHANGE ME` key in the firmware appears in the documentation. **[build]**
- A claim that something is untested, unprinted or unverified lives in one "Not verified" list that names the open item that would settle it. When the owner reports a result, update every document that carried the claim in the same commit. **[review]**
- No em dash in any text file. **[build]**

## 5. Testing
- `esphome config` and the host tests in `firmware/tests/` prove syntax and station logic, not device behavior. The owner flashes and tries display, touch, NFC and HTTP; the ledger row says so. **[review]**
- If a mock server is added, use recorded, redacted fixtures.

## 6. Definition of done
1. `scripts/check.sh` is green.
2. The open-items row is updated, and a finished item has a ledger row.
3. Every design the change touches has its status and claims re-read against what was built.
4. The report says what was not verified.

## 7. Commits
- Commit after a completed set of work, not after each small change. One local commit holds one concern, ends with the co-author line and is made only with `scripts/check.sh` green.
- Push to `main` only when the owner says so. There are no feature branches.
- Never `--no-verify`. Never create or push a repository without the owner's say-so. Commit as the owner's GitHub login and no-reply address.
