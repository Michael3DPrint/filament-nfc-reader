# 12: Station core structure (tidy-up)
Status: DESIGNED 2026-12-06, from the owner's question whether `firmware/station_core.h` follows good object-oriented design.

## 1. Write-up
**Goal.** Give the data and the rules that belong together one home, and remove the one place where two functions agree only through message text. No behavior change: every screen shows the same text and every request sends the same body.

**Reading of the current code.** Pure functions stay free functions, because the header is built and tested on a PC and the ESPHome lambdas call it with values from ESPHome `globals`. `WriteJob` is already a proper class. Four things were not tidy.

| Finding | Change | Why |
|---|---|---|
| `next_step` chose its text by comparing against the exact strings `save_block_reason` returns, so rewording one message silently broke the other. | A `SaveBlock` enum is returned by `save_block()`. `save_block_text()` and `next_step()` both take the enum. | One source of truth for the reasons. |
| `empty_weight`, `label_default` and `full_name` read only a `Spool`. | They are members of `Spool`. | Data and rules together. |
| Calibration and the scale reading travel as loose floats and bools (`calibrated(raw_empty, raw_known)`, `grams_from_raw` with five floats, the same three-line "Gross ... stable" text built in two screens). | `Calibration { zero, empty, known }` with `ok()` and `grams()`, and `Reading { cal, gross, stable }` with `gross_text()`; `save_block()` and `new_spool_check()` take a `Reading`. The YAML builds both from the existing globals; no new global and no scale sensor is named in the shared body. | Shorter calls and one copy of the gross text. |
| `Screen` was an `enum class` and `Ask` a plain `enum`, because `ask_action` is an int global. | `Ask` is `enum class Ask : int`; the YAML casts at the global. | One enum style. |

**Size.** The header grows by a few lines (the new types carry comments), so it stays on the line-limit allowlist.

**Rejected.** Classes around the stateless text and JSON helpers: no state to protect, and the tests call them directly.

**Risk.** Interface changes touch YAML lambdas that the host tests do not compile. `esphome config` compiles the YAML syntax and `scripts/check.sh` runs the host tests, but neither builds the lambdas as C++. The owner flashes and tries the Spool, Scale, Empty weight, Ask and Link screens.

## 5. Steps
1. Header and host tests: `SaveBlock`, `Spool` members, `Calibration`, `Reading`, `Ask`.
2. YAML callers updated to match.
3. `scripts/check.sh` green; the owner flashes and tries the screens above.

## 6. Risks and tests
| Risk | Mitigation |
|---|---|
| A YAML lambda still calls a removed function and fails only when ESPHome compiles C++ | A search of `firmware/` for every removed name; the owner's flash is the compile |
