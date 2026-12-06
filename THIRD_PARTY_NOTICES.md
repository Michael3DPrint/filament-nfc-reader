# Third-party notices

This project is licensed under the Apache License 2.0 (`LICENSE`). Apart from ArduinoJson, it contains no code from the programs below, which it only talks to or builds with. This was not verified by a code comparison, and this page is a summary, not legal advice.

| Program | How this project uses it | License |
|---|---|---|
| [Bambuddy](https://github.com/maziggy/bambuddy) | A separate program the unit talks to over HTTP | AGPL-3.0, as reported by GitHub |
| [Spoolman](https://github.com/Donkie/Spoolman) | A separate program the unit talks to over HTTP | MIT, as reported by GitHub |
| [ESPHome](https://github.com/esphome/esphome) | The tool that builds and flashes the firmware | Its own license file, which GitHub does not classify as one standard license. See its repository for the terms. |
| [ArduinoJson](https://github.com/bblanchon/ArduinoJson) 7.4.3 | Copied unchanged into `firmware/tests/vendor/ArduinoJson.h` so the host tests can build `firmware/station_core.h` without ESPHome; the firmware uses the copy ESPHome supplies | MIT, as stated in the file's header |
| OpenTag3D | The tag data format the unit writes. The encoder was written for this project and checked against test vectors from the owner's mybambuddy app; no code was copied | Format specification, not a program |

Home Assistant is optional and is not bundled or required.

The case files are Bambu Studio projects made for this project. They are covered by the same Apache License 2.0 unless a file says otherwise.
