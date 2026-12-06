# Setup and configuration

This page covers what both builds need: the services, the configuration, tagging, flashing and troubleshooting. Parts and wiring are in the guide for your build: [reader.md](../builds/reader.md) or the [VerticalBuddy guide](../builds/verticalbuddy.md).

## Software and services

Bambuddy and Spoolman must be running, ESPHome must be installed on the machine you flash from, and the unit must be able to reach Bambuddy and Spoolman on your network.

| What | Why | Notes |
|---|---|---|
| ESPHome | Builds and flashes the firmware | Needs the `mipi_spi` display, `ft63x6` touchscreen and LVGL (with `rotation`) components, which a current release provides. |
| Bambuddy 1.3.0 or newer | Reports the AMS slots and assigns spools to them | Version 1.3.0 added the `move` option that the firmware sends when you tap Loaded into AMS. Your printer must already be added to Bambuddy, and Spoolman must be connected in Bambuddy's settings. |
| Spoolman | Holds your spool records and tags | Needs a `tag` extra field (see [Tagging a spool](#tagging-a-spool)). Spoolman 0.27 and newer also keep tags as native tags. Bambuddy writes both kinds, and the firmware reads the `tag` extra field. |
| Home Assistant (optional) | Receives a `tag_scanned` event | Used only for scans made outside the assign flow. See [Without Home Assistant](#without-home-assistant). |

The author tested the latest releases as of 2026-11-14: ESPHome 2026.10.2, Bambuddy 1.3.1 and Spoolman 0.27.1. The Bambuddy minimum comes from reading its source history, not from testing an older version.

The unit talks to Bambuddy and Spoolman over plain HTTP, so keep all of them on a trusted local network and do not expose them to the internet.

## Setup

1. **Build and wire it** from the guide for your build, [reader.md](../builds/reader.md) or the [VerticalBuddy guide](../builds/verticalbuddy.md), and power it from a 5 V USB-C supply.
2. **Create `firmware/secrets.yaml`** from [`secrets.yaml.example`](../../firmware/secrets.yaml.example) and fill it in.
3. **Edit the config values** listed in [What to change and where](#what-to-change-and-where).
4. **Flash** the file for your build, `firmware/filament-selector.yaml` (reader) or `firmware/verticalbuddy.yaml`, as described in [Flashing](#flashing).
5. **Check the log.** The I2C scan should list `0x24` (PN532) and `0x38` (touch), and on VerticalBuddy also `0x44` (SHT31).
6. **Tag your spools.** Each spool needs its tag's UID stored in its Spoolman record, and the unit can store it for you, as [Tagging a spool](#tagging-a-spool) explains.
7. **Use it.** Tap a slot, scan a tagged spool, check the Confirm screen and tap Confirm, insert the spool into the AMS and tap Loaded into AMS. Then open Bambuddy to see the spool in the slot.

## What to change and where

The first two tables name values in `firmware/secrets.yaml` or in your build's unit file, `firmware/filament-selector.yaml` or `firmware/verticalbuddy.yaml`, where searching for "CHANGE ME" finds them. The third table names the file for each key. Most of those are in the shared body under `firmware/common/`, so a change there applies to both builds.

### Required

| Where | What to change |
|---|---|
| `firmware/secrets.yaml` (new file) | Set `wifi_ssid`, `wifi_password`, `api_encryption_key` (generate one with `openssl rand -base64 32`) and `ap_password`. The WiFi must be 2.4 GHz. |
| `bambuddy_url` | Your Bambuddy address, for example `http://192.168.1.50:8000`. |
| `spoolman_url` | Your Spoolman address, for example `http://192.168.1.50:7912`. |
| `printer_id` | Your printer's id in Bambuddy. With one printer it is `1`, which is the default in the file. With several printers, list them with `GET /api/v1/printers/` (see [API.md](../reference/API.md)). |

### Only if Bambuddy authentication is on

| Where | What to change |
|---|---|
| `secrets.yaml`, `bambuddy_api_key` | Create an API key in Bambuddy under Settings, API Keys, with only the Read and Inventory permissions, and paste it here. The firmware sends it as the `X-API-Key` header on every Bambuddy call (status, assignment, weight, tag data, brand weights and tag link). If authentication is off, any value works. |

### Only if your setup differs

| Key | File | What to change |
|---|---|---|
| `assign_path` and `assign_id_field` | unit file | The defaults assign a Spoolman spool. If your spools live in Bambuddy's own inventory, use `/api/v1/inventory/assignments` and `spool_id`, and change the tag lookup too, because it searches Spoolman. |
| `ams[0]` in the status parser | `common/scripts-requests.yaml` | The parser reads the first AMS unit. Change the index to read a different unit. |
| `root["ams_id"] = 0` in the assignment request | `common/scripts-requests.yaml` | Must match the unit chosen in the `ams[0]` row. Slots are `tray_id` 0 to 3. |
| `rotation: 90` | `common/screens.yaml` | Use `270` if the screen is upside down. |
| `invert_colors: true` | `common/hardware.yaml` | Remove it if black and white are swapped on your panel. |
| `max_response_buffer_size` (status and spool lookup) | `common/scripts-requests.yaml` | 65536 bytes fits roughly 80 spools by the author's estimate. Raise it if you have more. |
| `sda` and `scl` | `common/hardware.yaml` | The I2C pins. The display board fixes them, so leave them unless you rewire. |
| `name` | unit file | The device name in Home Assistant and ESPHome. |
| `touchscreen:` | `common/hardware.yaml` | If taps land in the wrong place, uncomment the `on_touch` and `transform` hints in the file. |

## Tagging a spool

The firmware finds a spool by matching the scanned tag's UID, as uppercase hex without separators, against the `tag` extra field on each Spoolman spool. Each spool therefore needs its tag's UID stored there.

The easy way is on the device: with no slot selected, hold the new tag on the reader, and the Link screen lists up to 20 spools that have no tag, newest first. Tap the spool, then confirm. The unit writes the spool's data to the tag, checks it, and stores the UID on the spool through Bambuddy, which refuses a tag that another active spool already carries. The tag data comes from Bambuddy, so the API key must be allowed to read the inventory; whether a key made with Read and Inventory allows this has not been checked (see [API.md](../reference/API.md)).

By hand:

1. Scan the tag with the unit idle and read its UID from the ESPHome log, for example `Tag UID: 04-A1-B2-C3-D4-E5-F6`.
2. Store the UID on the spool without separators, for example `04A1B2C3D4E5F6`. You can edit the `tag` field in Spoolman yourself, or use Bambuddy's tag endpoint (request and example in [API.md](../reference/API.md#calls-you-make-once-by-hand)).
3. If Spoolman has no `tag` field, add a text extra field named `tag` for spools in Spoolman's settings.

Spoolman stores the value with quotes around it, and the firmware keeps only the hex characters, so both forms match.

Bambu Lab spools with their own RFID store a long UUID in the same field. A PN532 scan will not match those, but the AMS already tracks them.

## Flashing

The first flash must go over USB. After that, updates work over WiFi.

1. Install ESPHome as [esphome.io](https://esphome.io) describes. ESPHome 2026.10.2 installed with Python 3.12 but failed to build on Python 3.15, so use a Python version your ESPHome release supports.
2. Make sure `firmware/secrets.yaml` exists and the CHANGE ME values are filled in.
3. Check the file with `esphome config firmware/filament-selector.yaml` (or `firmware/verticalbuddy.yaml`). It should end with "Configuration is valid".
4. Put the board in download mode, using the vendor's procedure: hold the BOOT key while connecting the USB-C cable, then release it. Alternatively, hold BOOT, press and release RESET, then release BOOT.
5. Flash with `esphome run firmware/filament-selector.yaml` (or `firmware/verticalbuddy.yaml`) and pick the board's serial port when asked. ESPHome needs the `common/` folder and the two `.h` files next to the unit file, so copy the whole `firmware/` folder, not one file.

If you run ESPHome in Docker on macOS, USB cannot be passed into the container. In that case flash and read the serial log from Chrome or Edge, using the ESPHome dashboard at `http://localhost:6052` or web.esphome.io. Serial access needs `localhost` or HTTPS.

### Flashing from the ESPHome Builder (Home Assistant add-on)

The Builder web page lists and edits YAML files only. It cannot upload the two C++ helper files, `station.h` and `station_core.h`, so a compile that lacks them stops with "Could not find file '/config/esphome/station_core.h'". Put all of the firmware in the add-on's `esphome` folder first, using the File editor add-on:

1. In Home Assistant, open **Settings, Add-ons, Add-on store**, install **File editor**, start it and turn on **Show in sidebar**.
2. Open File editor, click the folder icon at the top left, and open `/config/esphome/`. Click the **+** in the file list to create `station.h`, paste in the contents of `firmware/station.h` from this repository, and save. Do the same for `station_core.h`.
3. If you use the split firmware, create the `common/` and `pages/` folders the same way and copy the files under `firmware/common/` into them, keeping the names. A single merged YAML file needs only the two `.h` files.
4. Create `secrets.yaml` in `/config/esphome/` from `firmware/secrets.yaml.example`, then open the Builder, choose the unit file and press **Install**.

The File editor can create and edit files in `/config` but cannot upload binary files; these are all text. If you use the Samba share add-on instead, copy the same files into the `config` share's `esphome` folder from Finder or Explorer. The names must match exactly because the YAML lists them under `includes:`. This procedure was not run end to end; the add-on menus are described from the add-on's documented behavior.

## Without Home Assistant

The assign flow does not need Home Assistant. Delete the `homeassistant.tag_scanned` line in `firmware/common/nfc.yaml`, and either keep the `api:` block in `firmware/common/core.yaml` or remove it if you do not use ESPHome's native API.

## Troubleshooting

This table covers both builds. Problems with VerticalBuddy's scale and shelf sensor are in the [VerticalBuddy guide](../builds/verticalbuddy.md#troubleshooting).

| Symptom | Likely cause and fix |
|---|---|
| "Found no devices" on the I2C scan, or the PN532 is marked FAILED | Poor solder joints (the module's power LED can be on while the data lines are broken), PN532 not in I2C mode, or SDA and SCL wired the wrong way round. The author's PN532 worked only with them crossed, as the wiring diagram draws. Check the switches, reflow the joints, then swap SDA and SCL at the connector. |
| `0x38` missing from the scan | The touch controller did not answer. Confirm `sda: GPIO16` and `scl: GPIO15`, then disconnect the PN532. If `0x38` returns, recheck the PN532 wiring. |
| Screen colors are inverted | Add or remove `invert_colors: true`. |
| Taps land in the wrong place | See the `touchscreen:` row in [What to change and where](#what-to-change-and-where). Log raw taps with `on_touch` and compare them with the screen size (480 x 320 in landscape). |
| `Unknown tag` after a scan | The tag's UID is not in any active spool's `tag` field. Compare the UID on the screen with the field, and check that the spool is not archived. |
| `Lookup failed: bad reply` | Spoolman answered, but the reply could not be read as a list of spools. The likely cause is a reply larger than the 65536-byte buffer (many spools), so raise `max_response_buffer_size` for the lookup. This cause is inferred from the buffer size and has not been reproduced. |
| `Lookup failed: HTTP` followed by a code | The Spoolman address in `spoolman_url` is wrong or unreachable. |
| `Assign failed: HTTP 401` or `403` | Bambuddy authentication is on. Create an API key with Read and Inventory and put it in `bambuddy_api_key`. |
| `Assign failed: HTTP 404` | Bambuddy could not find the printer or the Spoolman spool. Check `printer_id` and that Spoolman is connected in Bambuddy. |
| Slot tiles stay empty | The status call failed. Check `bambuddy_url` and `printer_id`, and look for "no ams array in status" in the log. |
| Bambu Studio shows the printer offline in LAN-only mode, although `ping` works | A stale Bambu Studio network-plugin file, not this firmware. See [Printer offline in LAN-only mode](#printer-offline-in-lan-only-mode). |
| Build stops with `Could not find file '/config/esphome/station_core.h'` (or `station.h`) | The two helper files are not next to the unit file. See [Flashing from the ESPHome Builder](#flashing-from-the-esphome-builder-home-assistant-add-on). |
| WiFi will not connect | Use a 2.4 GHz network, spell the SSID exactly as broadcast, and use WPA2 on channels 1 to 11. |

### Printer offline in LAN-only mode

If Bambu Studio shows the printer as offline while `ping` works and the printer's ports answer, the cause may be a stale or corrupted `BambuNetworkEngine.conf`, the configuration file of Bambu Studio's closed-source network plugin. Restarting Bambu Studio fixes it for a few days, and deleting or moving that file fixes it for longer. Close Bambu Studio, remove the file as below, and start it again. Bambu Studio recreates the file, and you may need to reconnect the printer.

On macOS, move the file aside so you keep a backup:

```
mv ~/Library/Application\ Support/BambuStudio/BambuNetworkEngine.conf ~/Library/Application\ Support/BambuStudio/BambuNetworkEngine.conf-BACKUP
```

On Windows, run these in a command prompt:

```
del "%APPDATA%\BambuStudio\BambuNetworkEngine.conf"
del "%APPDATA%\BambuStudio\BambuNetworkEngine.conf.bak"
rmdir /s /q "%LOCALAPPDATA%\BambuStudio\WebView2Cache"
```

This comes from a [third-party blog post](https://robig.net/blog/posts/connect-to-bambulab-x2d-on-lan-only-mode/) written for a Bambu Lab X2D, and its author reports no connection problems since. The repository owner tried it and found the connection more stable. It affects only Bambu Studio's own connection. The NFC unit talks to Bambuddy, which does not use this file.
