# Filament NFC Reader: read this first

ESP32-S3 touchscreen with a PN532 NFC reader. It shows the Bambu AMS slots and assigns a scanned spool to a slot through Bambuddy and Spoolman. Two builds share one firmware body in `firmware/common/`: the reader (`firmware/filament-selector.yaml`) and VerticalBuddy (`firmware/verticalbuddy.yaml`, adds the spool scale and the SHT31).

## Orient
- `docs/PROJECT_OVERVIEW.md`: what is where, and the reading order.
- `docs/OPEN_ITEMS.md`: live status. `docs/TASK_LEDGER.md`: finished work. Status lives nowhere else.
- `docs/ENGINEERING_STANDARDS.md`: the rules and the definition of done.
- `docs/DOCUMENTATION_GUIDE.md`: which file holds what, what to update when something changes, how to write. Read it before editing any document.
- `docs/design/NN-name.md`: one design per feature.

## Never (the owner's rules, highest priority first)
1. Act on the owner's hardware, accounts or servers without being asked. Reads are fine. Never flash the device, never send a POST, PATCH or DELETE to Bambuddy or Spoolman (not even "as a test"), never touch the printer, never print or fit anything. Verify with `esphome config`, host tests or a local mock, then ask the owner to try it.
2. Ask the owner for a caliper measurement. The owner has none.
3. Put a secret in code, logs, URLs or docs. Secrets live only in git-ignored `firmware/secrets.yaml`. Server addresses in YAML stay `YOUR-...-HOST` placeholders.
4. Write new behavior before its design (`docs/design/NN-name.md`, NN = highest number + 1).
5. Claim more than was checked. "Every X" needs a scan of every X. `esphome config` proves syntax only: display, touch, NFC and HTTP calls are untested until the owner flashes and tries them.
6. Use `--no-verify`, or create or push a repository, without the owner's say-so.

## Always
- When something changes, update every place it appears (change table in `docs/DOCUMENTATION_GUIDE.md`). One home per fact; link to it.
- Run `scripts/check.sh` before saying a task is done (`ESPHOME_BIN=/path/to/esphome` if `esphome` is not on PATH).
- Finish a set of work, then make one local commit with the co-author line. Push only when the owner says so. Commit as the owner's GitHub login and no-reply address.
- Put new scripts in the `firmware/common/` file for their concern and a new screen in `firmware/common/pages/` with an `!include` line in `common/screens.yaml`. Shared lambdas never name a scale or SHT31 sensor; they read `sc_gross`, `sc_raw`, `shelf_t`, `shelf_h`.
- After any VerticalBuddy document or CAD change, follow the VerticalBuddy section of the documentation guide. Check every 3MF for a Bambu account id (the repository is public).
- Writing: point first, full sentences, US spelling, no first person, no em dash. Every factual claim says how it was established and what was not checked.
