# API reference

This page lists every outside call the firmware makes, plus the two calls you make by hand once during setup. All of them use plain HTTP on your local network, and `<bambuddy>` and `<spoolman>` stand for the addresses you set in your build's unit file.

The calls were checked against the public source of [Bambuddy](https://github.com/maziggy/bambuddy) (releases 1.3.0 and 1.3.1), the source of [Spoolman](https://github.com/Donkie/Spoolman) (0.27.1) and the firmware in this repository. They were read from source and not sent to a live server.

## Calls the firmware makes

Every write is sent once after a button press and never retried (design 05, standards amendment). Calls 4 to 9 were added by design 05. Calls 10 and 11 were added by design 08.

| # | When | Request | Auth | Replies the firmware handles |
|---|---|---|---|---|
| 1 | Every 5 s while on the main screen | `GET <bambuddy>/api/v1/printers/{printer_id}/status` | `X-API-Key` header (the firmware always sends it; Bambuddy only checks it when its authentication is on). Needs the printers-read permission. | 200: reads `ams[0]` (humidity, temp) and each `tray` (id, exists, tray_type, tray_sub_brands, tray_color, remain). Anything else is logged and the screen keeps its last data. |
| 2 | After any tag is read, except while a tag is being written | `GET <spoolman>/api/v1/spool` | None sent. | 200 with a JSON array: skips archived spools and takes the first whose `extra.tag` matches. With a slot selected it opens Confirm; otherwise a match opens the Spool screen and no match opens the Link screen, listing up to 20 unarchived spools with no tag, highest id first, taken from the same reply. Other replies show "Lookup failed" messages. |
| 3 | When you tap Loaded into AMS (after Confirm, or after Pick slot) | `POST <bambuddy>/api/v1/spoolman/inventory/slot-assignments` | `X-API-Key` header. Needs the inventory-update permission. | 2xx: "Assigned to slot N". Anything else: "Assign failed: HTTP code". Bambuddy's documentation string says the assignment is stored in its own database and Spoolman's `location` field is not touched. Bambuddy refuses an archived spool with HTTP 400, though the lookup never offers one. |
| 4 | When you tap Save weight | `PATCH <bambuddy>/api/v1/spoolman/inventory/spools/{spool_id}/weight` with `{"weight_grams": gross}` | `X-API-Key` header, inventory-update permission. | 2xx: "Weight saved", with gross minus the empty spool weight shown. Anything else: "Save failed: HTTP code". Bambuddy stores `remaining_weight = gross - empty spool weight` in Spoolman. |
| 5 | When you tap Save in the empty weight editor | `PATCH <spoolman>/api/v1/spool/{spool_id}`: New spool sends `{"spool_weight": empty, "initial_weight": label, "used_weight": 0}`, Type it sends `{"spool_weight": grams}` | None sent. | 2xx: back to the Spool screen with the new value. Anything else: "Empty weight not saved: HTTP code". Spoolman changes only the fields sent, so the tag in `extra` is untouched. |
| 6 | After call 5, only when "Also save as the brand default" is ticked | `PATCH <spoolman>/api/v1/vendor/{vendor_id}` with `{"empty_spool_weight": grams}` | None sent. | 2xx: back to the Spool screen. Anything else: "Empty weight saved; brand default not saved: HTTP code". New filaments and spools of that brand then start with this value. |
| 7 | When the empty weight editor opens (read only) | `GET <bambuddy>/api/v1/inventory/catalog` | `X-API-Key` header, inventory-read permission. | 200: up to three entries whose name starts with the spool's brand become one-tap choices on the Type it tab. Anything else: the tab says "Catalog not loaded" and still works. |
| 8 | When you pick a spool to write a tag for, or tap Write tag (read only) | `GET <bambuddy>/api/v1/spoolman/inventory/spools/{spool_id}` | `X-API-Key` header, inventory-read permission. | 200: `material`, `subtype`, `brand`, `color_name`, `rgba` and `label_weight` become the OpenTag3D record, as the mybambuddy app builds it. Anything else: "Tag data not loaded: HTTP code", and nothing is written. |
| 9 | After a new tag was written and read back with the same record | `PATCH <bambuddy>/api/v1/spoolman/inventory/spools/{spool_id}/tag` with `{"tag_uid": UID}` | `X-API-Key` header, inventory-update permission. | 2xx: "Tag written and linked to #N". 409 with `tag_already_linked`: "Tag written, but linking failed: tag already on spool #N". Anything else: "Tag written, but linking failed: HTTP code". Not sent for a rewrite, because that tag is already linked. |

| 10 | Every 30 s, and after you tap OK on a result | `GET <bambuddy>/api/v1/spoolman/inventory/slot-assignments/all?printer_id={printer_id}` (read only) | `X-API-Key` header, inventory-read permission. | 2xx with a JSON array: for AMS unit 0 and trays 0 to 3 it takes `spoolman_spool_id` (or `spool_id`) from each entry whose `printer_id` matches. Anything else is logged, and the cards keep their last names. |
| 11 | After call 10 shows a slot whose spool has no name yet (read only) | `GET <spoolman>/api/v1/spool/{spool_id}` | None sent. | 2xx: the vendor and filament name become the card's main line (the vendor is not repeated if the name already starts with it). Anything else: the card shows "Spool #N". One request per slot that needs a name, one after another. |

Body of call 3 (JSON):

| Field | Value sent | Meaning |
|---|---|---|
| `spoolman_spool_id` | the spool found in call 2 | Spoolman's id for the spool |
| `printer_id` | `printer_id` from the YAML | Bambuddy's printer id |
| `ams_id` | `0` | AMS unit. Fixed to the first unit. |
| `tray_id` | selected slot minus 1 (0 to 3) | Slot in that unit |
| `move` | `true` | The spool leaves any other slot it was in. Needs Bambuddy 1.3.0 or newer. |

For spools kept in Bambuddy's own inventory, the unit file carries a commented alternative for call 3, `/api/v1/inventory/assignments` with the field `spool_id`; [SETUP.md](../guides/SETUP.md#only-if-your-setup-differs) explains what else that setup needs.

The firmware allows each request 10 s and accepts up to 65536 bytes in the status and spool-list replies, 32768 in call 8, 16384 in calls 4, 5, 7, 9 and 10, 8192 in call 11, and 4096 in calls 3 and 6. It polls the NFC reader every second.

The bodies of calls 4, 5, 6 and 9 come from functions in `firmware/station_core.h`. Their exact output was validated against Bambuddy's `SpoolWeightUpdate` and `SpoolTagLinkRequest` and Spoolman's `SpoolUpdateParameters` and `VendorUpdateParameters` models, taken from source, on 2026-11-29. None was sent to a live server.

## What the unit writes on a tag

One NDEF record, MIME type `application/opentag3d`, with the 102-byte OpenTag3D v1 payload (version 1000), byte for byte what the mybambuddy app and Bambuddy's SpoolBuddy write. Text fields are cut to their length and padded with spaces; diameter is 1.75 mm and the print temperature 0, as in the app.

| Offset | Size | Field | From call 8 |
|---|---|---|---|
| 0x00 | 2 | version, 1000 | |
| 0x02 | 5 | material | `material` |
| 0x07 | 5 | modifiers | `subtype` |
| 0x1B | 16 | manufacturer | `brand` |
| 0x2B | 32 | color name | `color_name` |
| 0x4B | 4 | color, RGBA | `rgba` (`FF` alpha added to a 6-digit value) |
| 0x5C | 2 | diameter in micrometers, 1750 | |
| 0x5E | 2 | weight in grams | `label_weight`, else 1000 |
| 0x60 | 1 | print temperature / 5, 0 | |

With the NDEF framing the record needs 144 bytes on an NTAG, which an NTAG213 holds exactly. How the write is checked and retried is in [USING.md](../guides/USING.md#writing-a-tag).

## Calls you make once, by hand

| Purpose | Request | Notes |
|---|---|---|
| Find your printer id | `GET <bambuddy>/api/v1/printers/` | Lists your printers with their ids. With one printer the id is normally `1`. Add `-H "X-API-Key: <key>"` if Bambuddy authentication is on. |
| Store a tag on a spool without the reader | `PATCH <bambuddy>/api/v1/spoolman/inventory/spools/{spool_id}/tag` with JSON `{"tag_uid": "04A1B2C3D4E5F6"}` | The same request as call 9, which the Link screen sends for you. `{spool_id}` is Spoolman's spool id. The UID is 8 to 30 hex characters and not all zeros. Bambuddy writes it into the spool's `tag` extra field and returns 409 if another spool already holds it. With Spoolman 0.27 or newer it also stores a native tag. |
| Set a brand's empty spool weight | `PATCH <spoolman>/api/v1/vendor/{vendor_id}` with JSON `{"empty_spool_weight": 220}` | The same request as call 6. Do it once for each brand you buy (design 05, decision 9). |

Example request that stores a tag:

```
curl -X PATCH "http://<bambuddy>/api/v1/spoolman/inventory/spools/12/tag" \
  -H "Content-Type: application/json" \
  -d '{"tag_uid": "04A1B2C3D4E5F6"}'
```

Add `-H "X-API-Key: <key>"` if authentication is on. The request writes to your Spoolman data, so run it only for spools you mean to tag.

## Reply edge cases

The behavior these calls cause on the screen is listed in [USING.md](../guides/USING.md#behavior-you-will-notice). Two edge cases come only from reading the code:

- The status reply can contain an AMS tray whose `exists` value is unknown (null). The firmware treats that as not present and shows "Empty". This comes from reading the code and has not been seen on hardware.
- A spool list larger than the 65536-byte buffer is most likely cut off, which would show "Lookup failed: bad reply". This is inferred from the buffer size and has not been reproduced.

## Not verified

- The reply shape of call 10. The field names `printer_id`, `ams_id`, `tray_id` and `spoolman_spool_id` come from a Bambuddy GitHub issue sample of unknown version, and the wiki's API page does not list the endpoint. The firmware ignores entries it cannot read, so a different shape leaves the cards on the AMS's own names. Check it once against your server with `GET <bambuddy>/api/v1/spoolman/inventory/slot-assignments/all?printer_id=1`.
- Any of calls 4 to 11 on the device or against a live server. The request bodies were checked against the services' models only; the ESPHome HTTP plumbing (method, headers, buffer sizes) needs the owner to flash and try each.
- Whether the owner's Bambuddy API key has the inventory-read permission that calls 7 and 8 need.
- The names Bambuddy's settings page shows for API key permissions. Its source calls them `can_read_status` and `can_manage_inventory`.
- Whether Spoolman has any built-in authentication.
- Behavior of a Bambuddy older than 1.3.0 when it receives the `move` field.
