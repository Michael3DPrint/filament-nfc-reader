# Filament Selector

Filament Selector is a small ESP32-S3 touchscreen unit that shows what is loaded in a Bambu Lab AMS and assigns a spool to a slot when you scan the spool's NFC tag. It looks the spool up in [Spoolman](https://github.com/Donkie/Spoolman) and records the assignment through [Bambuddy](https://github.com/maziggy/bambuddy). The author tested it with a Bambu Lab X2D with one AMS.

The unit is a bench station, and it comes in two builds that run the same firmware body:

| | Reader | VerticalBuddy |
|---|---|---|
| What it is | The display and the NFC reader in a small case | The same, built into a stand that holds one spool upright on a load cell, with a shelf temperature and humidity sensor (SHT31) |
| Firmware file to flash | `firmware/filament-selector.yaml` | `firmware/verticalbuddy.yaml` |
| Build guide (parts, wiring, case) | [docs/builds/reader.md](docs/builds/reader.md) | [docs/builds/verticalbuddy.md](docs/builds/verticalbuddy.md) |
| Spool weight | Read from Spoolman | Weighed on the scale and saved |
| Shelf climate | Not shown | Shown next to the AMS climate |

Both builds can:

- assign a spool to a slot: tap a slot, hold the spool's tag on the reader, check the spool, then tap Confirm;
- open a spool by holding its tag on the reader with no slot selected, then set its empty spool weight, rewrite its tag, or assign it to a slot after you load it, and on VerticalBuddy also save its weight from the scale;
- link a new tag: hold an unknown tag on the reader, pick the spool, and the unit writes the spool's data to the tag and stores the tag's ID on the spool.

## How it works

The unit never talks to the printer. It reads slot data and writes assignments, weights and tag IDs through Bambuddy, and it reads spool records from Spoolman and writes a spool's empty weight, and optionally its brand's default empty weight, there. A scanned tag is matched by its UID against the `tag` extra field of each Spoolman spool.

```mermaid
flowchart LR
  T[NFC tag on spool] --> R[PN532 reader]
  R --> E[ESP32-S3 display board<br/>ESPHome + LVGL]
  W[HX711 scale and SHT31<br/>VerticalBuddy only] --> E
  E -- "GET printer status, spool data, brand weights<br/>POST slot assignment<br/>PATCH weight and tag ID" --> B[Bambuddy]
  E -- "GET spool list (match tag UID) and spool names<br/>PATCH empty spool weight<br/>and brand default" --> S[Spoolman]
  B --- S
  E -. "optional tag_scanned event" .-> H[Home Assistant]
```

## Where to go next

| To | Read |
|---|---|
| Build the reader | [docs/builds/reader.md](docs/builds/reader.md) |
| Build VerticalBuddy | [docs/builds/verticalbuddy.md](docs/builds/verticalbuddy.md) |
| Set up the services, configure, flash, tag spools, troubleshoot | [docs/guides/SETUP.md](docs/guides/SETUP.md) |
| Learn the screens and messages | [docs/guides/USING.md](docs/guides/USING.md) |
| See every call the unit makes | [docs/reference/API.md](docs/reference/API.md) |

## Repository layout

| Folder | Holds |
|---|---|
| `docs/` | everything written down: `guides/` (using a unit), `builds/` (building one), `reference/` (API, parts lists, wiring), `design/` (plans), plus status in `OPEN_ITEMS.md` and `TASK_LEDGER.md` |
| `firmware/` | the ESPHome files for both builds, the shared body and the C++ helpers with their host tests |
| `cad/` | the printable models: `reader-case/` and `verticalbuddy/`, each with its generator scripts in `src/` and the print files beside them |
| `scripts/` | the repository's own checks, run by `scripts/check.sh` |

[docs/PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md) maps every document.

## Limitations

- The unit shows one AMS unit (four slots). Multiple units or an AMS HT need more tiles and a different unit index.
- Every scan downloads Spoolman's whole spool list, and the Link screen reuses that reply. That is fine for a typical collection but grows with the number of spools.
- The unit talks to Bambuddy and Spoolman over plain HTTP, so it belongs on a trusted local network only (see [SECURITY.md](SECURITY.md)).

## License

This project is licensed under the Apache License 2.0. See [LICENSE](LICENSE).

Bambuddy (AGPL-3.0) and Spoolman (MIT) are separate programs that the unit talks to over HTTP, and no code from them is included. [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) has the details, and [SECURITY.md](SECURITY.md) explains how to report a problem and the design limits.
