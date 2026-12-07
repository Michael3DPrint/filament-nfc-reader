# Using the unit

This page covers the screens, the result messages and the behavior both builds share. What only one build does is in [reader.md](../builds/reader.md) and in the [VerticalBuddy guide](../builds/verticalbuddy.md). Every call the unit makes, with its address, authentication and body, is in [API.md](../reference/API.md).

## Screens

The unit sends a change only when you tap a button, and each change is one request. Nothing is retried, except a tag write, which is checked and tried once more (see [Writing a tag](#writing-a-tag)). To go back, tap the header bar at the top of the Scale, Spool and Pick slot screens, or the Cancel button on the Scan, Confirm and tag-writing screens. The Scan screen is the one Scan spool opens too, so Cancel there returns to Main.

### From the Main screen

Main shows the four AMS slots with two buttons below them, Scan spool and Config (VerticalBuddy only; the reader has Scan spool across the full width). Tap Scan spool, then hold a spool tag to the reader. What happens next depends on whether you tapped a slot first and whether the tag is known:

```mermaid
%%{init: {"flowchart": {"useMaxWidth": false}}}%%
flowchart TD
  M["Main<br/>four slots, refreshed every 5 s"]
  M -- "tap a slot,<br/>then hold a tag" --> C["Confirm<br/>spool, color, slot"]
  C -- "Confirm" --> IN["Insert into AMS<br/>insert the spool, tap Loaded into AMS"]
  IN -- "Loaded into AMS" --> R["Result"]
  IN -- "Cancel" --> SPX["Spool screen"]
  M -- "Scan spool, or just hold a known tag,<br/>no slot tapped" --> SP["Spool screen<br/>(next diagram)"]
  M -- "hold an unknown tag,<br/>no slot tapped" --> LK["Link<br/>spools without a tag"]
  LK -- "pick a spool, confirm" --> WR["Write the tag"]
  WR --> R
  M -- "Config<br/>(VerticalBuddy)" --> SC["Scale<br/>live weight, zero and calibrate"]
```

Each slot card shows the slot number and the remaining percent on the first line, then the filament's full name, then a small grey `AMS data:` line with what the printer's AMS reports (type and sub-brand, for example `PLA, PLA Basic`). When Bambuddy has a Spoolman spool assigned to the slot, the full name is that spool's vendor and filament name from Spoolman; otherwise the name line shows the AMS sub-brand. Bambuddy and Spoolman are asked every 30 s, so a slot you just loaded shows its name within about 30 s of tapping OK, or at once after the result.

<img src="../images/screens/vb-16-scan.png" width="360" alt="Scan screen: hold a tag on the reader"> <img src="../images/screens/vb-15-confirm.png" width="360" alt="Confirm screen with the Spoolman remaining weight and the scale reading">

The Insert into AMS screen ignores tags, so a spool on the reader cannot replace the one being loaded. The Scan screen reads a tag that is already on the reader at once, so the spool can stay where it is after a tap on a slot. A failed lookup, or an unknown tag after a tapped slot, goes straight to the Result screen. OK on the Result screen returns to Main.

Each build's Main screen is pictured in its own guide, while the Link and Result screens below look the same on both. Every screen picture in these guides is a design mock with invented sample data, drawn to the screen's size and colors, not a photo of the device.

<img src="../images/screens/vb-04-link.png" width="360" alt="Link screen: spools without a tag, newest first"> <img src="../images/screens/vb-05-link-confirm.png" width="360" alt="Link confirmation: write and link the tag">

<img src="../images/screens/vb-08-result.png" width="360" alt="Result screen with OK">

### The Spool screen

The Spool screen shows one spool and offers four actions:

```mermaid
%%{init: {"flowchart": {"useMaxWidth": false}}}%%
flowchart LR
  SP["Spool"]
  SP -- "Save weight<br/>(VerticalBuddy)" --> R["Result"]
  SP -- "Set empty weight,<br/>or tap the Empty spool line" --> EW["Empty weight<br/>type it, or New spool<br/>on VerticalBuddy"]
  EW -. "Save, back to Spool" .-> SP
  SP -- "Assign" --> PS["Pick slot"]
  PS --> LD["Insert into AMS<br/>insert the spool, tap Loaded into AMS"]
  LD -- "Loaded into AMS" --> R
  SP -- "Write tag<br/>(asks twice)" --> WR["Write the tag"]
  WR --> R
```

The Spool, Empty weight and Insert into AMS screens differ between the builds and are shown in each build's guide. Pick slot is the same on both:

<img src="../images/screens/vb-07-pick-slot.png" width="360" alt="Pick slot screen">

## Writing a tag

The unit writes the spool's data to the tag in the OpenTag3D format, the same bytes the mybambuddy app writes. ESPHome reports a write as finished even when it failed, so the unit then reads the tag back where it sits and compares the data and the tag ID. If they do not match, it shows `First write failed, rewriting` and tries once more, so the tag must stay on the reader until the result appears. For a new tag, only a confirmed write is followed by the request that stores the tag's ID on the spool. Rewriting a tag that is already linked asks twice, because the tag is erased before it is written and can be left blank if the write fails.

<img src="../images/screens/vb-13-rewrite-confirm-1.png" width="360" alt="First confirmation: what is on the tag and what will be written"> <img src="../images/screens/vb-14-rewrite-confirm-2.png" width="360" alt="Second confirmation: Rewrite on the other side">

<img src="../images/screens/vb-11-writing.png" width="360" alt="Writing, then Checking: the tag stays in the holder">

```mermaid
%%{init: {"flowchart": {"useMaxWidth": false}}}%%
flowchart TD
  C["Confirm the write<br/>new tag: once, rewrite: twice"] -- "Write" --> W["Writing, then Checking<br/>the tag stays in the holder"]
  W -- "read-back matches" --> OK["Written"]
  W -- "differs or no reply" --> RT["First write failed, rewriting"] --> W2["Write and check once more"]
  W2 -- "matches" --> OK
  W2 -- "differs again" --> F["Result: Write failed twice,<br/>nothing linked"]
  W -- "another tag read" --> F2["Result: A different tag was written,<br/>nothing linked"]
  OK -- "new tag" --> LN["Link the tag ID in Bambuddy<br/>one request"] --> R["Result"]
  OK -- "rewrite" --> R
```

## Result messages

The Result screen shows one of these messages:

Every request counts any 2xx answer as success. Any other answer shows the same wording, `<action>: HTTP <code>`.

| Message | Meaning |
|---|---|
| `Lookup failed: no connection to Spoolman` | Spoolman did not answer. |
| `Lookup failed: HTTP <code>` | Spoolman answered with an error. |
| `Lookup failed: bad reply` | The reply could not be read as a list of spools. |
| `Unknown tag` and the UID | No active spool has this tag (shown after a slot was tapped; with no slot selected an unknown tag opens the Link screen). |
| `Assigned to slot <n>` | Bambuddy accepted the assignment. |
| `Assign failed: HTTP <code>` | Bambuddy refused it. |
| `Assign failed: no connection to Bambuddy` | Bambuddy did not answer. |
| `Weight saved` and the new remaining weight | Bambuddy stored the weight and passed it to Spoolman. |
| `Save failed: HTTP <code>` | Bambuddy refused the weight. |
| `Save failed: no connection to Bambuddy` | Bambuddy did not answer. |
| `Empty weight not saved: HTTP <code>` | Spoolman refused the empty spool weight. |
| `Empty weight not saved: no connection to Spoolman` | Spoolman did not answer. |
| `Empty weight saved; brand default not saved: HTTP <code>` | The spool's empty weight was stored, but Spoolman refused the brand default. |
| `Empty weight saved; brand default not saved: no connection to Spoolman` | The spool's empty weight was stored, but Spoolman did not answer the brand default request. |
| `Tag data not loaded: HTTP <code>` | Bambuddy refused the request for the spool's tag data. Nothing was written. A 401 or 403 means the API key lacks the inventory read permission. |
| `Tag data not loaded: bad reply` | Bambuddy's reply could not be read. Nothing was written. |
| `Tag data not loaded: no connection to Bambuddy` | Bambuddy did not answer. Nothing was written. |
| `This tag's ID cannot be linked` and the UID | Bambuddy accepts 8 to 30 hex digits that are not all zeros, and this ID is not one. Nothing was written. |
| `Written` | The read-back matched after a rewrite of a linked tag. |
| `Tag written and linked to` and the spool | The read-back matched and Bambuddy stored the tag ID on the spool. |
| `Tag written, but linking failed:` and the reason | The tag holds the spool's data, but the ID was not stored: an HTTP code, no connection, or the tag already on another spool. Hold the tag again with no slot selected to retry. |
| `Write failed twice; nothing linked` | Two writes did not read back. The likely causes are a tag too small for the record (the tag row of the [BOM](../reference/bom-reader.md) gives the size) or a locked tag. |
| `A different tag was written (<UID>); nothing linked` | Another tag came near the reader during the write. |

The Writing screen shows `First write failed, rewriting` between the two attempts. It is not a result message.

## Notes under buttons

A button that cannot be used yet says why, in the line below it. These notes come with the weighing buttons, so only VerticalBuddy shows them.

| Note | Where | Meaning |
|---|---|---|
| `Calibrate the scale first` | Spool screen, Empty weight screen | The scale has no calibration, or no reading yet. |
| `No empty spool weight` | Spool screen | Neither the spool, its filament nor its brand has an empty spool weight. Tap Set empty weight. |
| `Settling` | Spool screen, Empty weight screen | The last five readings differ by more than 2 g. |
| `Lighter than the empty spool: zero the scale with nothing on it` | Spool screen | The gross weight is below the empty spool weight, which usually means the scale was zeroed with something on it. |
| `Lighter than the label: not a full spool, or calibrate the scale` | Empty weight screen, New spool | The gross weight is below the label weight you chose. |
| `Empty spool weight would be over 1,000 g` | Empty weight screen, New spool | The difference is out of range; check the label weight. |

## Behavior you will notice

- The empty spool weight is taken from the spool, then its filament, then its brand, and the Spool screen names which one it used. Setting it on the device writes it to the spool only, unless you tick Also save as the brand default, which Spoolman then gives to new spools of that brand.
- Both ways of assigning end on the Insert into AMS screen and send nothing until you tap Loaded into AMS, so you can insert the spool first (on VerticalBuddy, after taking it off the scale). From a tapped slot the order is: scan, Confirm, Insert into AMS, Loaded into AMS.
- Confirming an assignment changes Bambuddy only: nothing is sent to the printer, and Spoolman's location field stays as it was.
- Assigning a spool to a slot removes it from any other slot it was in.
- Archived spools are ignored, and when two spools share a tag the first one in Spoolman's list wins.
