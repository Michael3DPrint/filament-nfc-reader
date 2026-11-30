# VerticalBuddy

VerticalBuddy is the option with the spool scale and the shelf temperature and humidity sensor: the same display board and PN532 as the reader, in a printed body that holds one spool upright on a load cell. Flash `esphome/verticalbuddy.yaml` from the repository root. Nothing here has been printed, assembled or flashed (see the VB rows in the repository's `docs/OPEN_ITEMS.md`). The services, the shared configuration, flashing and troubleshooting are in [SETUP.md](../../docs/SETUP.md), and the screens both builds share in [USING.md](../../docs/USING.md).

## Parts, build and wiring

Parts are in [docs/BOM.md](docs/BOM.md) and the build in [docs/build-instructions.md](docs/build-instructions.md), whose Part A is the wiring. The diagram is [wiring-diagram-verticalbuddy.svg](../../docs/wiring-diagram-verticalbuddy.svg): the PN532 on the I2C socket as on the reader, the SHT31 on the same bus (address 0x44), and the HX711 on the Expand socket.

![VerticalBuddy wiring](../../docs/wiring-diagram-verticalbuddy.svg)

## Configuration

The keys every build needs (server addresses, printer, API key) are in [SETUP.md](../../docs/SETUP.md#what-to-change-and-where). The key below is only in `esphome/verticalbuddy.yaml`. The VerticalBuddy firmware reads an HX711 load-cell board (DT on GPIO14, SCK on GPIO21, powered from 3V3) and an SHT31 sensor on the I2C bus (address 0x44). Both publish to Home Assistant.

| Where | What to change |
|---|---|
| `scale_known_g` | The weight in grams of the known object you calibrate with. |

Calibrate on the device: tap Scale on the Main screen, tap Empty with nothing on the scale, put the known weight on, then tap Known. The two readings are kept in flash and survive a reflash. `scale_raw_empty` and `scale_raw_known` are only first-boot defaults; leave them at `"0"`. Tap Zero to zero the scale with nothing on it.

## On the screen

- The Main screen header shows the AMS temperature and humidity from Bambuddy on the left and the shelf temperature and humidity from the SHT31 on the right. The AMS values turn grey when Bambuddy has not answered for 30 s, and the shelf shows `Shelf --` until the SHT31 has a reading.
- The bar under the slot cards shows the scale weight once a second, marked `stable` when the last five readings are within 2 g, or `Scale not calibrated` until the Scale screen has been used.
- Save weight sends the gross weight on the scale. Bambuddy subtracts the spool's empty weight and passes the remaining filament to Spoolman.
- New spool on the Empty weight screen also sets the spool's starting weight to the label weight and marks it unused, because a new spool is full.
- After a tapped slot, the Confirm screen adds a `Weight: <n> g` line below the slot question when the scale has a reading. It is not a result message.


The pictures are design mocks with invented sample data, drawn to the screen's size and colors; they are not photos of the device.

<img src="../../docs/images/screens/vb-01-main.png" width="360" alt="Main screen with shelf climate and scale weight"> <img src="../../docs/images/screens/vb-02-spool.png" width="360" alt="Spool screen with gross, empty and net weight">

<img src="../../docs/images/screens/vb-03-spool-save-blocked.png" width="360" alt="Spool screen with Save blocked: no empty spool weight"> <img src="../../docs/images/screens/vb-06-scale.png" width="360" alt="Scale screen: zero and two-point calibration">

<img src="../../docs/images/screens/vb-09-empty-weight-new-spool.png" width="360" alt="Empty weight screen, New spool"> <img src="../../docs/images/screens/vb-10-empty-weight-type-it.png" width="360" alt="Empty weight screen, Type it">

<img src="../../docs/images/screens/vb-12-load.png" width="360" alt="Load screen: take the spool off the scale, load it, tap Loaded">

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| The SHT31 is not found, or the PN532 stops answering after the SHT31 is added | Check that the SHT31 SDA and SCL are on the same two bus wires as the PN532. If the scan finds the PN532 but not the SHT31, swap the SHT31's SDA and SCL at its pads (the case notes record an unexplained crossing on one board). Not verified on the device. |
| The weight is wrong or does not change | Check the HX711 wiring (DT GPIO14, SCK GPIO21) and calibrate again on the Scale screen (Empty, then Known). |

## Folders

| Folder | Holds |
|---|---|
| `docs/` | BOM, build instructions, display board data. `design/` has VerticalBuddy's design history (01 to 15), `images/` the illustrated steps, `archive/` retired documents |
| `cad/` | CAD scripts (`build_model.py` and the tests), `stl/` printable parts, `3mf/` the Bambu Studio project built by `make3mf.py` (`VerticalBuddy-condensed.3mf` beside it is a two-plate copy saved in Bambu Studio; no script builds or checks it), `attach/` PDFs embedded in the 3MF, `template/` project settings used by `make3mf.py`, `ref/` reference meshes, `render/` renders |

Open items and history live in the repository's `docs/OPEN_ITEMS.md` and `docs/TASK_LEDGER.md` (IDs starting with VB-). The rules for keeping the CAD, documents, attachments and 3MF in step are in the repository's `docs/DOCUMENTATION_GUIDE.md`, and `python3 scripts/vb_sync_check.py` checks them.
