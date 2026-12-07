# 05: Station UI: environment, weigh, link tag, assign (OI-28)
Status: BUILT 2026-11-29, from the owner's request to redesign the touchscreen so the reader and the VerticalBuddy scale work as one station. Design 06 then split the firmware into two builds: this design's screens with the scale and the shelf are `firmware/verticalbuddy.yaml`, and `firmware/filament-selector.yaml` is the reader without them; both include `firmware/common/station.yaml`, so where this design names `filament-selector.yaml` it means that shared body. Builds on design 04 (scale and SHT31 sensors).

## 1. Write-up

### Goal
One screen flow that does everything at the bench: see the AMS and shelf climate, weigh a spool and save its remaining filament, link a new tag to a spool, and assign a spool to an AMS slot. Today the unit only assigns, and only when a slot is tapped first.

### User stories
Each story lists what must be true when it is done. Error cases are part of the story, not extras.

| ID | Story | Acceptance |
|---|---|---|
| US-1 | As the owner, I want the AMS temperature and humidity on the home screen, so that I can see whether the AMS needs drying without opening Bambuddy. | Header shows AMS temperature and humidity from the 5 s status poll. When the poll fails, the last values stay and turn grey after 30 s. |
| US-2 | As the owner, I want the shelf temperature and humidity from the VerticalBuddy SHT31 on the home screen, so that I can compare the room with the AMS. | Header shows the SHT31 values. With no reading (sensor missing or not yet read), it shows "Shelf --". Both values are still published to Home Assistant. |
| US-3 | (Superseded by design 07: the reading now lives on the Scale screen, opened from Config.) As the owner, I want the live scale weight on the home screen, so that I can see at a glance that the scale works. | Bottom bar shows the gross weight in whole grams once a second, or "Scale not calibrated" until calibration exists. |
| US-4 | As the owner, I want to zero and calibrate the scale from the screen, so that I do not reflash the board to calibrate. | Scale screen: Zero stores the current reading as zero; Calibrate takes an empty reading, then a reading with the known weight, and stores both in flash. Values survive a reboot. A known reading equal to the empty reading is refused with a message. |
| US-5 | As the owner, I want to scan a spool with no slot selected and see that spool, so that the unit reacts to any tag the way SpoolBuddy does. | An idle scan of a known tag opens the Spool screen: name, material, color, gross weight, empty spool weight and its source, net weight, and Spoolman's current remaining weight. The scan is still sent to Home Assistant. |
| US-6 | As the owner, I want to save the measured remaining weight to Spoolman, so that inventory matches the real spool. | Save is enabled only when the scale is calibrated, the reading is stable, an empty spool weight exists on the spool, filament or vendor, and the gross weight is not below that empty weight ("Lighter than the empty spool: zero the scale with nothing on it", added during the build so a scale zeroed with a spool on it cannot save a negative net). The screen shows gross, empty weight and net before Save. One request, no retry. Success shows the new remaining weight; failure shows the HTTP code. |
| US-7 | As the owner, I want to be told why a save is blocked, so that I can fix the record. | No empty spool weight anywhere: "No empty spool weight" with a Set empty weight button (US-12). Reading not stable: Save stays grey with "Settling". Scale not calibrated: "Calibrate the scale first". |
| US-8 | As the owner, I want to write and link an unknown tag to a spool from the screen, the same way the mybambuddy app does, so that I can tag new spools at the bench and the tag itself says what is on the spool. | An unknown tag opens the Link screen with the newest untagged, unarchived spools (up to 20); if the tag already carries an OpenTag3D record, the screen shows what it says. Tapping a spool asks for confirmation; the tag stays in the holder while the screen shows Writing, then Checking. If the check fails, the screen says "First write failed, rewriting" and tries once more. Only a tag that reads back with the same record is linked, with one request. Messages: "Written" then "Tag written and linked to <spool>", "Tag written, but linking failed: <reason>" (for example "Tag already on spool #N"), "Write failed twice; nothing linked" (with "tag too small or locked?" as the hint). |
| US-9 | As the owner, I want to assign the spool I just scanned to a slot, then take it off the scale, load it and tap Loaded, so that the slot is only assigned once the spool is really in the AMS. | The Spool screen has Assign; it opens a slot picker; the next screen names the spool and slot and says "Take the spool off the scale, load it into slot N, then tap Loaded", with the live scale reading. Nothing is sent until Loaded; Loaded sends the existing assignment request once; Cancel sends nothing. |
| US-14 | As the owner, I want to rewrite the tag of a spool that is already linked, for example after correcting its color, with an extra confirmation, so that I do not wipe a good tag by accident. | The Spool screen has Write tag. The first confirmation shows what the tag says now and what will be written. A second confirmation says the tag is erased first and is left blank if the write fails; its Rewrite button sits on the opposite side from the first screen's button, so a double tap cannot pass both. The read-back must show the spool's own tag UID; no link request is sent, because the tag is already linked. |
| US-10 | As the owner, I want the existing tap-a-slot-then-scan flow to keep working, so that nothing I rely on breaks. | Main screen slot tap, scan, Confirm and assign behave as today, including the weight line. |
| US-12 | As the owner, I want to tell the unit that a new spool holds 1 kg and have it work out the empty spool weight, so that a blocked save can be fixed at the bench without weighing an empty spool or opening Spoolman. | A blocked Spool screen shows Set empty weight; tapping the Empty spool line on any Spool screen opens the same editor. The editor opens on New spool: it shows the gross weight, a label weight (prefilled from Spoolman, else 1,000 g, with 500, 750, 1,000 and 2,000 g choices) and the result, empty = gross - label. Save is enabled only when the reading is stable and the result is between 0 and 1,000 g; otherwise it says why. A second tab, Type it, takes the empty weight in whole grams on a number pad for a spool that is not full. Either way it saves to this spool only and sends one request. Success returns to the Spool screen with the new value shown with the source "spool"; failure shows the HTTP code and changes nothing on screen. |
| US-13 | As the owner, I want a spool I add to Spoolman to get its brand's empty spool weight automatically, so that I rarely have to set it by hand. | Each brand's empty weight is stored once on its Spoolman vendor (`empty_spool_weight`); Spoolman then copies it into every new filament and spool of that brand. The New spool tab offers "Also save as the <brand> default" when the brand has none or a different value, which sends one extra request to the vendor. The Type it tab lists Bambuddy's spool catalog entries for the brand (for example Sunlu Plastic 117 g, V2 165 g, V3 179 g) as one-tap choices. |
| US-11 | As the owner, I want every failure to say what failed and what to do, so that I am never stuck on a blank screen. | Every error path ends on the Result screen or an inline message, and every screen has a way back to Main. |

### Decisions and why

1. **Idle scans open the Spool screen.** Today an idle scan only goes to Home Assistant. Opening the spool is the station's main use (weigh, link, assign), and VerticalBuddy design 02 (F-01) chose the same. The Home Assistant event is kept.
2. **Weight, tag and assignment writes go through Bambuddy.** Three writes, each after a button press: assign (existing), weight (`PATCH /api/v1/spoolman/inventory/spools/{spool_id}/weight`) and tag link (`PATCH /api/v1/spoolman/inventory/spools/{spool_id}/tag`). Both new routes were read in Bambuddy's source (1.3.2, `backend/app/api/routes/spoolman_inventory.py`): the weight route takes `weight_grams` (gross), resolves the empty spool weight as spool, then filament, then vendor, and writes `remaining_weight = gross - empty`; the tag route writes `extra.tag` and refuses a tag held by another spool with HTTP 409 `tag_already_linked`. One API key, one permission (inventory update) and Bambuddy's screens refresh, because both routes broadcast `inventory_changed`.
3. **The unit checks the empty spool weight itself.** Bambuddy's weight route falls back to 250 g when no empty weight is stored, and Spoolman's own `measure` falls back to 0 (both read from source). Either would save a wrong number silently. The firmware reads the same three fields from the Spoolman spool record it already fetched and blocks Save when all three are missing (US-7).
4. **Scale words.** "Zero" means taring the scale. "Empty spool weight" means the spool core weight in Spoolman. The word "tare" is not used on screen, because it means both.
5. **Calibration moves from substitutions to flash.** The raw empty and raw known readings become globals with `restore_value`, set from the Scale screen. `scale_known_g` stays a substitution, because it is the weight the owner owns. `scale_raw_empty` and `scale_raw_known` stay as first-boot defaults, and `scale_enabled` is removed: the scale counts as calibrated once the stored pair differs.
6. **Stable reading.** Stable means the last 5 smoothed readings span 2 g or less. The scale sensor publishes one smoothed value per second (design 04: a read every 500 ms, sent every second reading), so the window is about 5 s. A proposal adapted from VerticalBuddy design 02, to tune on the device.
7. **Untagged-spool list.** Taken from the same `GET <spoolman>/api/v1/spool` reply as the tag lookup, filtered on the device to spools with no `extra.tag`, highest id first, first 20 kept. Newest first, because a spool being tagged was usually just added. Archived spools are excluded by Spoolman's default. Changed during the build from a separate `?sort=id:desc&limit=60` request: the lookup already holds the whole list, so a second request would add a call and a failure point without adding data.

8. **Empty spool weight is written to Spoolman directly, on the spool only.** `PATCH <spoolman>/api/v1/spool/{id}`, which applies only the fields sent (`model_dump(exclude_unset=True)`, read from Spoolman 0.27.1 source), so the `extra` fields, including the tag, are untouched.
   - **New spool** sends `{"spool_weight": gross - label, "initial_weight": label, "used_weight": 0}`. One request records the empty weight and marks the spool full at its label weight, which is what a new spool is. `used_weight: 0` is sent instead of `remaining_weight`, because Spoolman computes `remaining_weight` from `initial_weight` and refuses it when that is unset, and the order the two fields are applied in is not something to depend on (read from `spoolman/database/spool.py`, `update`).
   - **Type it** sends `{"spool_weight": grams}` only.
   - Bambuddy's general spool update route (`PATCH /api/v1/spoolman/inventory/spools/{spool_id}`) was rejected: it re-links the filament and recomputes several fields from the current record, far more than the change needs. Saving on the spool, not the filament, means one spool's value cannot change every spool of that filament.
   - The label weight is prefilled from the spool's `initial_weight`, then `filament.weight`, then 1,000 g.
   - Guards: the scale must be calibrated and stable, and the result must be between 0 and 1,000 g. A gross weight below the label weight shows "Lighter than the label: not a full spool, or calibrate the scale".
9. **A brand's empty weight lives on the Spoolman vendor.** Read from Spoolman 0.27.1 source: creating a filament copies `vendor.empty_spool_weight` into the filament's `spool_weight` when none is given (`database/filament.py`, `create`), and creating a spool copies the filament's `spool_weight` (`database/spool.py`, `create`). When neither is set, the tare chain in decision 3 still reaches the vendor value at read time. So once each brand's vendor carries a value, a spool added in Spoolman or Bambuddy gets it with no step on the device.
   - **Copies are taken at creation.** A filament created before its vendor got a value keeps no value of its own, but still resolves to the vendor value through the chain. A filament with its own value keeps it, which is right when one brand ships different spools.
   - **Learning from the scale.** The New spool tab can also save the computed weight to the vendor: `PATCH <spoolman>/api/v1/vendor/{vendor_id}` with `{"empty_spool_weight": grams}`. It is offered as a toggle, off by default when the vendor already has a different value, because brands such as Polymaker (cardboard 137 g, plastic 220 g in Bambuddy's catalog) ship more than one spool type. Spoolman applies only the field sent (`model_dump(exclude_unset=True)` in `api/v1/vendor.py`).
   - **Bambuddy's catalog as a hint.** Bambuddy keeps a spool weight catalog (`GET <bambuddy>/api/v1/inventory/catalog`, entries such as `Sunlu - Plastic V2`, 165 g; defaults in `backend/app/core/catalog_defaults.py`). The Type it tab shows the entries whose name starts with the spool's vendor name. Read only. Giantarm has no default entry, so it gets none until one is added in Bambuddy.
   - **One-time setup (owner, outside the device).** Set `empty_spool_weight` on the six vendors in Spoolman: Bambu Lab, Polymaker, Sunlu, Giantarm, Flashforge, Creality. Values come from weighing one empty spool per brand, from the New spool tab with the toggle on, or from Bambuddy's catalog where it lists the brand's spool type. Which vendors already carry a value in the owner's Spoolman was not checked.
10. **Tag writing follows the mybambuddy app.** Read from `Michael3DPrint/mybambuddy` (`ui/filament/NfcTagViewModel.kt`, `domain/nfc/OpenTag3d.kt`, `data/repo/SpoolRepositoryImpl.kt`, `data/repo/FilamentMappers.kt`):
   - **Order:** write the tag first, then link its UID. The link is sent only after a good write; a failed link after a good write says so, as the app does.
   - **Record:** one NDEF record, TNF MIME, type `application/opentag3d`, the 102-byte OpenTag3D v1 core payload (version 1000), byte for byte the app's encoder, which matches Bambuddy's SpoolBuddy encoder (`backend/app/services/opentag3d.py`). Fields: material (5), modifiers (5), manufacturer (16), color name (32), RGBA, diameter 1.75 mm, label weight, print temperature 0. Text is stripped of control characters, trimmed and cut on bytes, as `TagText.sanitize` does.
   - **Field source:** `GET <bambuddy>/api/v1/spoolman/inventory/spools/{spool_id}`, the same flat spool shape the app reads (`material`, `subtype`, `brand`, `color_name`, `rgba`, `label_weight`, with 1,000 g when the label weight is missing). Using Bambuddy's mapping, not Spoolman's raw record, keeps the bytes identical to what the app would write.
   - **Link:** `PATCH <bambuddy>/api/v1/spoolman/inventory/spools/{spool_id}/tag` with `{"tag_uid": UID}`, UID upper-case hex with separators removed, as `SpoolRepositoryImpl.linkTag` does in Spoolman mode. The app's inventory-mode route (`/api/v1/inventory/spools/{id}/link-tag`) is not used, because this unit works in Spoolman mode.
   - **Reading:** every scan checks the tag for an OpenTag3D record and decodes it with the same bounds checks (102 to 1024 bytes, text sanitized). The Link screen shows it as a hint; the spool lookup still goes by UID, as in the app.
   - **ESPHome writing, read in the installed ESPHome 2026.11.1 source (`components/pn532/pn532.cpp`, `pn532_mifare_ultralight.cpp`, `nfc/nfc.cpp`):**
     - `write_mode` arms one write for the next tag that arrives with a new UID. It does not know which tag was picked, so any other tag presented next is the one written.
     - A tag still on the reader is not written or read again; the reader keeps the last UID it saw in a protected field (`current_uid_`) and skips that UID until the tag is lifted. ESPHome has no public call to clear it; `powerdown()` stops polling for good and does not clear it.
     - The write first formats the tag. On NTAG (Type 2) formatting blanks every user page; on Mifare Classic it sets up the NDEF sectors. Then the record is written.
     - `on_finished_write` takes no arguments and fires after the write attempt whether or not it succeeded: a failed write logs "Failed to write message to tag" and then still calls it. It does not fire at all when formatting fails.
     - After either, the reader returns to read mode.
     - So success is decided by a read-back, with the tag left in the holder (the owner said on 2026-11-29 that the tag sits in the holder anyway). A small header, `firmware/station.h`, clears `current_uid_` through a pointer to member taken in a derived class, which standard C++ allows; ESPHome's own files are not copied or changed. The sequence:
       1. Arm the write with `write_mode`, then clear the UID, so the tag already on the reader counts as new on the next poll (the reader polls every second).
       2. When `on_finished_write` fires, clear the UID again, so the next poll reads the same tag back and `on_tag` fires with its NDEF record.
       3. If `on_finished_write` has not fired after 10 seconds, put the reader back in read mode, clear the UID and read anyway. ESPHome stays silent only when the formatting step fails, which happens when: a Mifare Classic tag does not open with the default key B (`FFFFFFFFFFFF`), as with Bambu factory tags or tags set up with other keys; the tag moves during the several seconds a Mifare Classic format takes; an NTAG has locked or password-protected pages; or the tag is neither Mifare Classic nor Type 2 (ESPHome treats every non-Classic tag as Type 2, so its page writes fail). Read in `pn532.cpp` and `pn532_mifare_classic.cpp`.
       4. While a write is in progress, a global write state routes `on_tag` to the comparison instead of opening the Spool screen.
       5. The station compares the UID and the record with what it meant to write. A match shows "Written". A mismatch shows "First write failed, rewriting" and repeats steps 1 to 5 once; a second mismatch ends with "Write failed twice; nothing linked". This replaces the app's `TagWriteOutcome`, which Android reports directly. The owner chose this write, read back, retry once order on 2026-11-29.
     - A tag ESPHome has already written can be written again: its sector trailers keep key B as `FFFFFFFFFFFF` with access bits `7F 07 88`, which decode to trailer condition 011 (key B not readable, so it can authenticate) and data condition 000. Decoded from the trailer bytes in `pn532_mifare_classic.cpp`; not tried on a tag.
     - The technique was compiled with `g++ -std=c++20 -Wall -Wextra -pedantic` against a stand-in class and behaved as expected (skip, clear, read again). Inside the firmware it passes a host syntax compile against ESPHome's real `pn532.h` (section 7); not tried on the device. If a future ESPHome renames `current_uid_`, the build fails rather than the device misbehaving.
     - A failed write on NTAG leaves the tag blank, because the blanking happens first. That matters only for a rewrite (US-14), and the second confirmation says so.
   - **Size:** the record is 126 bytes (3 header, 21 type, 102 payload). ESPHome adds the NDEF wrapper (2 bytes) and terminator (1 byte) and rounds to 16 bytes, giving 144 (calculated from `get_mifare_ultralight_buffer_size`), exactly the user memory of an NTAG213, so NTAG213 fits with nothing to spare; NTAG215 and Mifare Classic 1K fit easily. A tag that is too small is refused after it has been blanked, and shows up as a failed read-back.
   - **Formatting changes Mifare Classic tags:** writing re-keys their sectors to the NDEF keys. That is what the Android format call does too. Bambu factory RFID tags use their own keys and should never be offered: the Link screen is reached only from a tag no spool knows.
11. **Assigning waits for Loaded.** Spool screen, Assign, Pick slot, then one Load screen that also serves as the confirmation: it names the spool and the slot, shows the live scale reading, and has Loaded and Cancel. Only Loaded sends the assignment (`POST .../slot-assignments`, unchanged). The owner asked for this order on 2026-11-29: take the spool off the scale, put it in the AMS, then tap Loaded. The Main screen's tap-a-slot flow (US-10) is unchanged.
12. **Rewriting a linked tag takes two confirmations (US-14).** A wrong rewrite can blank a good tag, so the bar is higher than for a blank tag. The second confirmation's button is placed away from the first's, and the read-back must show the spool's own UID.

### Alternatives rejected
- Spoolman `PUT /api/v1/spool/{id}/measure` for the weight: it computes usage from the last measurement and resets the initial weight when the spool is heavier, so a saved number is not simply gross minus empty, and Bambuddy would not see the change at once.
- Linking the UID without writing the tag: rejected once the owner asked for the mybambuddy method (decision 10). The earlier "Authentication failed - Block 0x04" log line on 2026-11-14 came from a Mifare Classic tag that had never been NDEF-formatted; writing formats it.
- A separate "Weigh" button on Main: the scan already says which spool is on the scale, so a button adds a step.

### Standards amendment
`docs/ENGINEERING_STANDARDS.md` section 2 says the device makes exactly one write. This design adds four more (weight, empty spool weight, brand default, tag link). Section 2 and section 3 are amended to: five writes to Bambuddy and Spoolman, each sent once after a button press, never retried, each shown for confirmation first; the NFC tag write is local and is retried once, because the read-back shows whether the first attempt worked. The owner asked for these writes on 2026-11-29.

### Risks
See section 6.

### Settled questions
Read from the firmware as built (`nfc.yaml`, `scripts-requests.yaml`, `scripts-saves.yaml`); no separate owner answers were recorded for Q1, Q2, Q3 and Q5, so these stand until the owner changes them.
- Q1: a scan while the Spool screen is open replaces the spool on screen and drops the unsaved weight (the `on_tag` handler looks the tag up on Main, Scan, Spool, Result and Link).
- Q2: the Link list shows the 20 newest untagged spools (`untagged(arr, 20)`); a longer list would need paging.
- Q3: the empty weight editor saves to the spool, with an optional second save to the brand's default on the vendor (decision 9); there is no save to the filament.
- Q4: yes, with an extra confirmation (US-14, decision 12), answered on 2026-11-29.
- Q5: no. The Main screen's tap-a-slot flow does not wait for Loaded; US-10 keeps it as it was.
- Q6: a screen that waits for a tag clears the reader's remembered UID when it opens, so a tag already on the reader is read at once (decision 10 does the same around a write). Only the Scan screen waits for a tag, so it is the one place; the owner reported 2026-12-06 that a spool left on the reader was not read after tapping a slot. Main does not clear it, so a tag left on the reader does not re-trigger the idle Home Assistant tag event.

## 2. Wireframes (480 x 320, landscape)
The rendered mocks in the review are drawn from these.

```
Main
+------------------------------------------------------------------+
| AMS 24C 18%            | Shelf 22C 41%                    (wifi) |  header 40
+--------------------------------+---------------------------------+
| (o) SLOT 1        72%          | (o) SLOT 2        40%           |
| PLA Basic                      | PETG HF                         |  cards 226 x 104
| [=========      ]              | [=====           ]              |
+--------------------------------+---------------------------------+
| (o) SLOT 3        Empty        | (o) SLOT 4        15%           |
+--------------------------------+---------------------------------+
| Scale 1,012 g    stable                    [ Scale ]            |  bar 44
+------------------------------------------------------------------+

Spool (after an idle scan)
+------------------------------------------------------------------+
| <  Spool #12   Polymaker                                         |
+------------------------------------------------------------------+
| ( big )  PolyLite PLA  Galaxy Black                              |
| (swatch) Gross 1,012 g   stable                                  |
|          Empty spool 212 g (filament)                            |
|          Net 800 g      Spoolman now 845 g                       |
| [ Zero ]   [ Save weight ]   [ Write tag ]   [ Assign ]          |
+------------------------------------------------------------------+

Load (after Assign and Pick slot; nothing is sent yet)
+------------------------------------------------------------------+
|  Spool #12 PolyLite PLA Galaxy Black  ->  AMS slot 3             |
|  Take the spool off the scale, load it into slot 3,              |
|  then tap Loaded.                Scale  0 g                      |
|  [ Cancel ]                                   [ Loaded ]         |
+------------------------------------------------------------------+

Rewrite, second confirmation (button on the opposite side)
+------------------------------------------------------------------+
|  The tag is erased before it is written.                         |
|  If the write fails, the tag is left blank.                      |
|  [ Rewrite ]                                  [ Cancel ]         |
+------------------------------------------------------------------+

Spool, Save blocked (no empty spool weight)
+------------------------------------------------------------------+
| <  Spool #41   Sunlu                                             |
+------------------------------------------------------------------+
| ( big )  PLA+ White                                              |
| (swatch) Gross 1,236 g   stable                                  |
|          Empty spool  unknown                                    |
|          No empty spool weight     [ Set empty weight ]          |
| [ Zero ]          [ Save weight (grey) ]    [ Assign ]           |
+------------------------------------------------------------------+

Empty weight editor
+------------------------------------------------------------------+
| <  Empty spool weight, spool #41 only                            |
+------------------------------------------------------------------+
|  [ New spool ]  [ Type it ]                                      |
|  Gross on scale        1,236 g   stable                          |
|  Filament on the label [500] [750] [1,000] [2,000]               |
|  Empty spool weight    236 g  (1,236 - 1,000)                    |
|  [x] Also save 236 g as the Sunlu default                         |
|  [ Save: empty 236 g, spool full at 1,000 g ]                    |
+------------------------------------------------------------------+
  Type it tab: the value box, a 3 x 4 number pad, and one-tap catalog choices for the brand
+------------------------------------------------------------------+

Link (unknown tag)
+------------------------------------------------------------------+
| <  New tag 04A1B2C3D4E5F6: pick its spool                        |
+------------------------------------------------------------------+
| (o) #41  Sunlu PLA+ White                                        |
| (o) #40  Bambu PETG HF Blue                                      |  scroll
| (o) #37  Giantarm PLA Grey                                       |
+------------------------------------------------------------------+

Scale
+------------------------------------------------------------------+
| <  Scale                                                         |
+------------------------------------------------------------------+
|  Now 1,012 g   raw 523,881                                       |
|  [ Zero ]                                                        |
|  Calibrate: 1 empty the scale, tap Empty                         |
|             2 put the 1,000 g weight on, tap Known               |
|  [ Empty ]  [ Known ]                                            |
+------------------------------------------------------------------+
```

Pick slot, Scan, Confirm and Result keep their current layout. Pick slot is four buttons in the card positions.

## 3. Screen map and flowchart (including error and empty paths)

```mermaid
flowchart TD
  M["Main<br/>AMS + shelf climate, 4 slots, scale bar"]
  M -- "tap slot" --> S["Scan<br/>Assigning to slot N"]
  M -- "Scale" --> SC["Scale<br/>Zero, calibrate"]
  M -- "idle scan" --> L{"Spoolman lookup"}
  S -- "tag read" --> L2{"Spoolman lookup"}
  L -- "known tag" --> SP["Spool<br/>weights, Save, Assign"]
  L -- "unknown tag" --> LK["Link<br/>untagged spools"]
  L -- "lookup failed" --> R["Result"]
  L2 -- "known tag" --> C["Confirm<br/>slot assignment"]
  L2 -- "unknown tag or failed" --> R
  SP -- "Save weight" --> W{"Empty weight known<br/>and reading stable?"}
  W -- "no empty weight" --> EW["Empty weight editor<br/>New spool: gross - label<br/>or Type it; this spool only"]
  W -- "not stable" --> SP
  SP -- "tap Empty spool line" --> EW
  EW -- "Save, one request" --> SP
  EW -- "failed" --> R
  W -- "yes, one request" --> R
  SP -- "Assign" --> PS["Pick slot"] --> LD["Load<br/>off the scale, into slot N"]
  LD -- "Loaded, one request" --> R
  LD -- "Cancel, nothing sent" --> SP
  SP -- "Write tag" --> RW1["Rewrite? now vs new"] --> RW2["Erased first, may be left blank"]
  RW2 -- "Rewrite" --> WR2["Writing, then Checking<br/>tag stays in the holder"]
  WR2 -- "matches, same UID: Written" --> R
  WR2 -- "differs or no reply:<br/>First write failed, rewriting" --> WR2R["Write and check once more"]
  WR2R -- "matches" --> R
  WR2R -- "differs again: Write failed twice" --> R
  LK -- "tap spool" --> LC["Confirm write and link"]
  LC -- "Write" --> WR["Writing, then Checking<br/>tag stays in the holder"]
  WR -- "matches: Written" --> LN{"Link UID in Bambuddy<br/>one request"}
  WR -- "differs or no reply:<br/>First write failed, rewriting" --> WRR["Write and check once more"]
  WRR -- "matches" --> LN
  WRR -- "differs again: Write failed twice" --> R
  LN --> R
  C -- "OK, one request" --> R
  R -- "OK" --> M
  SC -- "back" --> M
  SP -- "back" --> M
  LK -- "back" --> M
```

## 4. Data flow

```
PN532 -> UID -> GET <spoolman>/api/v1/spool -> match extra.tag -> spool record (name, color, spool_weight, filament.spool_weight, vendor.empty_spool_weight, remaining_weight)
HX711 -> raw -> calibration globals -> grams -> zero offset -> gross (Main bar, Spool screen)
SHT31 -> I2C 0x44 -> Main header, Home Assistant
GET <bambuddy>/api/v1/printers/{id}/status -> ams[0].temp, humidity, trays -> Main
Save    -> PATCH <bambuddy>/api/v1/spoolman/inventory/spools/{id}/weight {"weight_grams": gross} -> Bambuddy -> Spoolman remaining_weight
Empty   -> PATCH <spoolman>/api/v1/spool/{id}
             New spool: {"spool_weight": gross - label, "initial_weight": label, "used_weight": 0}
             Type it:   {"spool_weight": grams}
          -> only the fields sent change in Spoolman
          + optional PATCH <spoolman>/api/v1/vendor/{vendor_id} {"empty_spool_weight": grams} -> inherited by new filaments and spools of that brand
Hints   -> GET <bambuddy>/api/v1/inventory/catalog -> entries for the spool's vendor, shown in Type it
Link    -> the lookup's GET <spoolman>/api/v1/spool reply -> untagged list (no second request)
        -> GET <bambuddy>/api/v1/spoolman/inventory/spools/{id} -> material, subtype, brand, color_name, rgba, label_weight
        -> OpenTag3D v1 payload -> clear last UID -> PN532 format + write -> clear last UID -> read back and compare
        -> PATCH <bambuddy>/api/v1/spoolman/inventory/spools/{id}/tag {"tag_uid": UID} -> Spoolman extra.tag
Rewrite -> same payload and read-back as Link, UID must equal the spool's extra.tag; no PATCH
Assign  -> Pick slot -> Load screen -> Loaded -> POST <bambuddy>/api/v1/spoolman/inventory/slot-assignments (unchanged)
```

## 5. Steps (each its own commit, check green between, each flashable on its own)
1. **Main redesign, read only.** Header with AMS and shelf climate, smaller slot cards, scale bar. No new calls.
2. **Scale screen.** Zero, two-point calibration in flash, `scale_enabled` removed. No outside calls.
3. **Spool screen, read only.** Idle scan opens it with weights and the empty spool weight source. Unknown tags go to Result until step 5.
4. **Save weight and empty weight.** The weight PATCH with the blocks in US-6 and US-7, the empty weight editor with its Spoolman PATCH (US-12), the vendor default toggle and the catalog hints (US-13).
5. **Write and link tag.** The untagged list, the OpenTag3D encoder and read-back check (the encoder as a small C++ header so its bytes can be compared with the app's test vectors), and the tag PATCH. Also Write tag on the Spool screen with its two confirmations (US-14).
6. **Assign from Spool.** Pick slot, then the Load screen; Loaded sends the assignment.
7. **Documents.** README flow, message table, `CHANGE ME` table, `docs/reference/API.md`, the standards amendment, open items and ledger. Each step also updates the documents it touches so `scripts/check.sh` stays green.

## 6. Risks and tests
| Risk | Mitigation |
|---|---|
| The firmware YAML grows past what is comfortable in one file | Already allowlisted. Repeated slot-card widgets move to an `!include` with `vars` only if the owner agrees (the single-file decision is his). |
| Spool list over 64 KB (VerticalBuddy G-23) | The lookup is unchanged, and the Link list reuses its reply. If the main lookup hits the cap, raise the buffer into PSRAM in a later design. |
| HTTP calls block the UI loop | ESPHome runs them in the loop; each call is user-triggered except the 5 s status poll, which is paused while any screen other than Main is shown. |
| A weight saved against the wrong spool | Save uses the spool id of the scanned tag and the screen shows its name next to the button; a new scan replaces the screen (Q1). |
| Bambuddy 250 g fallback | Blocked on the device (decision 3). |
| Three I2C devices at 80 kHz | Untested; the I2C scan in the log shows all three addresses (0x24, 0x38, 0x44). |
| Touch targets too small | Buttons are at least 44 px tall, as today. |
| The wrong tag gets written | ESPHome writes whichever new tag comes next. The write screen names the target, and the read-back compares the UID: a different UID gives "A different tag was written (UID); nothing linked". Nothing is linked or assigned on a mismatch. |
| A future ESPHome renames the reader's last-UID field | `firmware/station.h` stops compiling; the build fails loudly and the owner keeps the previous firmware. |
| A write that never reports back | Formatting failure gives no callback; after 10 seconds the station reads the tag anyway; a blank or unchanged tag leads to one more attempt, then "Write failed twice; nothing linked". |

Tests:
- `scripts/check.sh` and `esphome config` after each step (checked here).
- Mocks rendered at 480 x 320 and reviewed by the owner before step 1.
- Every write is checked against a local mock server only. Behavior on the device (layout, touch, scale, every HTTP call) needs the owner to flash and try each step.

## 7. Validation of this plan (done before any code)

| Check | Result | How |
|---|---|---|
| Every story has a screen and a step | US-1 to US-3 step 1; US-4 step 2; US-5 step 3; US-6, US-7, US-12, US-13 step 4 (plus the owner's one-time vendor setup); US-8 and US-14 step 5; US-9 step 6; US-10 unchanged; US-11 every step | Cross-read sections 1, 3 and 5 |
| Every screen has a way back to Main | Yes: back arrows, Cancel or OK | Section 3 |
| API fields exist | `weight_grams` (0 to 100000), `tag_uid` (8 to 30 hex, not all zeros), 409 `tag_already_linked`; Spoolman `sort`, `limit`, `allow_archived` (default false), spool `spool_weight`, `filament.spool_weight`, `filament.vendor.empty_spool_weight`, `remaining_weight` | Read in Bambuddy 1.3.2 and Spoolman 0.27.1 source on 2026-11-29; not sent to a live server |
| Pins | No new pins; GPIO14 and GPIO21 (HX711) and I2C 0x44 (SHT31) come from design 04 | Firmware and design 04 |
| I2C addresses | 0x24 PN532, 0x38 touch, 0x44 SHT31: no clash | Firmware |
| Permission | Both new Bambuddy routes need inventory update; the Spoolman PATCH sends no key, like the existing Spoolman read, which the existing key already has for assignments | Bambuddy source |
| Gap found and fixed | The first draft let Bambuddy resolve the empty spool weight; its 250 g fallback would save a wrong number silently. Decision 3 now blocks it on the device. | Source read |
| Gap found and fixed | The first review mock left a blocked save with no way forward on the device; the owner asked for a way to set the empty weight there, by saying how much filament a new spool holds (US-12, decision 8). | Owner review, 2026-11-29 |
| Gap found and fixed | Reading ESPHome's PN532 source showed the write goes to whichever new tag comes next, that a tag left on the reader is not written, that NTAG is blanked before writing, and that a failed format gives no callback. Decision 10 now clears the reader's last UID so the tag can stay in the holder, checks the UID on read-back, reads anyway after 10 seconds, and warns about blanking on a rewrite. | ESPHome 2026.11.1 source, 2026-11-29 |
| Gap found and fixed | The owner asked for the mybambuddy tag method. ESPHome's write callback does not report failure, so a read-back check was added before the link (decision 10). | mybambuddy and ESPHome 2026.11.1 source, 2026-11-29 |
| Gap found and fixed | The owner asked that a spool added to Spoolman get its brand's empty weight. Spoolman already does this through the vendor value, so the design stores brand weights there and lets the scale fill them in (US-13, decision 9). | Owner review and Spoolman source, 2026-11-29 |
| Gap found and fixed | The first draft used Spoolman `measure`; its incremental logic does not give gross minus empty. Replaced by the Bambuddy weight route. | Source read |
| Settled during the build | `http_request.send` with `method: PATCH` validates (`esphome config`). The number pad is twelve LVGL buttons rather than the `keyboard` widget. Every request body the firmware sends was accepted by the request models extracted from Bambuddy 1.3.2 and Spoolman 0.27.1 source, and deliberately wrong bodies were refused. The OpenTag3D encoder reproduces mybambuddy's test vectors byte for byte, and the write, check and retry sequence passes host tests, including a `millis()` wraparound. | Host tests in `firmware/tests/station_core_test.cpp`; body check run outside the repository |
| Gap found and fixed | A host syntax compile of the generated firmware C++ (against ESPHome 2026.11.1's real headers, including PN532, and the LVGL 9.6.0 headers) showed that ESPHome emits `includes:` after the generated globals, so a global cannot use a type from `station_core.h`. The current spool, Link rows, write job and brand hints now live in `station::st()` in `firmware/station.h`. After the fix the generated `main.cpp` compiles with no errors. | g++ `-fsyntax-only` on ESPHome's host-platform output, 2026-11-29 |
| Not established | A full ESP32 compile and link: ESP-IDF and the PlatformIO registry could not be downloaded in the build environment, so ESP32-only code paths and the link step are unchecked. Whether the owner's Bambuddy key may read `/api/v1/inventory/catalog` (it needs inventory read; the key was made with status read and inventory manage); which vendors in the owner's Spoolman already carry an empty weight; whether a Mifare Classic tag reads back cleanly straight after a write while it stays on the reader; LVGL list scrolling speed with 20 rows; the real size of the owner's spool list; every behavior on the device. | Needs the owner to compile, flash and try each flow |
