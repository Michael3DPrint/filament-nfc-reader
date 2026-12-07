# VerticalBuddy

VerticalBuddy is the option with the spool scale and the shelf temperature and humidity sensor: the same display board and PN532 as the reader, in a printed body that holds one spool upright on a load cell. Flash `firmware/verticalbuddy.yaml` from the repository root. Nothing here has been printed, assembled or flashed (see the VB rows in the repository's `docs/OPEN_ITEMS.md`). The services, the shared configuration, flashing and troubleshooting are in [SETUP.md](../guides/SETUP.md), and the screens both builds share in [USING.md](../guides/USING.md).

## Parts, build and wiring

Parts are in [docs/reference/bom-verticalbuddy.md](../reference/bom-verticalbuddy.md) and the build in [docs/builds/verticalbuddy-assembly.md](verticalbuddy-assembly.md), whose Part A is the wiring. The diagram is [wiring-verticalbuddy.svg](../reference/wiring-verticalbuddy.svg): the PN532 on the I2C socket as on the reader, the SHT31 on the same bus (address 0x44), and the HX711 on the Expand socket (DT on GPIO14, SCK on GPIO21, powered from 3V3).

![VerticalBuddy wiring](../reference/wiring-verticalbuddy.svg)

## Configuration

The keys every build needs (server addresses, printer, API key) are in [SETUP.md](../guides/SETUP.md#what-to-change-and-where). VerticalBuddy adds one key in `firmware/verticalbuddy.yaml`:

| Where | What to change |
|---|---|
| `scale_known_g` | The weight in grams of the known object you calibrate with. |

Calibrate on the device: tap Scale on the Main screen, tap Empty with nothing on the scale, put the known weight on, then tap Known. The two readings are kept in flash and survive a reflash. `scale_raw_empty` and `scale_raw_known` are only first-boot defaults; leave them at `"0"`. Tap Zero to zero the scale with nothing on it. The weight, temperature and humidity are also published to Home Assistant as sensors.

## On the screen

- The Main screen header shows the AMS temperature and humidity from Bambuddy on the left and the shelf temperature and humidity from the SHT31 on the right. The AMS values turn grey when Bambuddy has not answered for 30 s, and the shelf shows `Shelf --` until the SHT31 has a reading.
- The live scale weight is on the Scale screen (tap Config), once a second, marked `stable` when the last five readings are within 2 g, or `Not calibrated` until the Scale screen has been used.
- Save weight sends the gross weight on the scale. Bambuddy subtracts the spool's empty weight and passes the remaining filament to Spoolman.
- New spool on the Empty weight screen also sets the spool's starting weight to the label weight and marks it unused, because a new spool is full.
- After a tapped slot, the Confirm screen adds a `Spoolman: <n> g left` line below the slot question, and `On scale: <n> g` when a spool is on the scale. Confirm leads to the Insert into AMS screen.

These pictures are design mocks with sample data, like every screen picture in these guides.

<img src="../images/screens/vb-01-main.png" width="360" alt="Main screen with shelf climate, four slots, and the Scan spool and Config buttons"> <img src="../images/screens/vb-02-spool.png" width="360" alt="Spool screen with gross, empty and net weight">

<img src="../images/screens/vb-03-spool-save-blocked.png" width="360" alt="Spool screen with Save blocked: no empty spool weight"> <img src="../images/screens/vb-06-scale.png" width="360" alt="Scale screen: zero and two-point calibration">

<img src="../images/screens/vb-09-empty-weight-new-spool.png" width="360" alt="Empty weight screen, New spool"> <img src="../images/screens/vb-10-empty-weight-type-it.png" width="360" alt="Empty weight screen, Type it">

<img src="../images/screens/vb-12-load.png" width="360" alt="Insert into AMS screen: take the spool off the scale, insert it, tap Loaded into AMS">

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| The SHT31 is not found, or the PN532 stops answering after the SHT31 is added | Check that the SHT31 SDA and SCL are on the same two bus wires as the PN532. If the scan finds the PN532 but not the SHT31, swap the SHT31's SDA and SCL at its pads (the case notes record an unexplained crossing on one board). Not verified on the device. |
| The weight is wrong or does not change | Check the HX711 wiring against the diagram and calibrate again on the Scale screen (Empty, then Known). |

## Folders

| Folder | Holds |
|---|---|
| `docs/` | This guide and the assembly guide and display board data in `builds/`, the BOM and wiring diagram in `reference/`, the design record in `design/11-verticalbuddy-hardware.md` and the illustrated steps in `images/verticalbuddy/` |
| `cad/verticalbuddy/` | `src/` the CAD scripts (`build_model.py` and the tests) and `src/ref/` reference meshes, `stl/` printable parts, `3mf/` the Bambu Studio project built by `src/make3mf.py` (`VerticalBuddy-condensed.3mf` beside it is the owner's two-plate copy, saved in Bambu Studio to cut the number of plates to print; no script builds it, and it is not re-derived when the model changes), `attach/` PDFs embedded in the 3MF, `template/` project settings used by `src/make3mf.py`, `render/` renders |

Open items and history live in the repository's `docs/OPEN_ITEMS.md` and `docs/TASK_LEDGER.md` (IDs starting with VB-). The rules for keeping the CAD, documents, attachments and 3MF in step are in the repository's `docs/DOCUMENTATION_GUIDE.md`, and `python3 scripts/vb_sync_check.py` checks them.
