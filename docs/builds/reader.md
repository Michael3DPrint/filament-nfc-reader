# The reader

The reader is the display board and the PN532 in a small printed case, with no scale and no shelf sensor, and its firmware is `firmware/filament-selector.yaml`. The services, configuration, flashing and troubleshooting are in [SETUP.md](../guides/SETUP.md), and the screens in [USING.md](../guides/USING.md).

## Parts and case

You need an ES3C40P 4.0" ESP32-S3 display board, a PN532 NFC module, a 4-pin 1.25 mm cable, NFC tags, a 5 V USB-C supply and a soldering iron. [bom-reader.md](../reference/bom-reader.md) has the full list, and [cad/reader-case](reader-case.md) has a printable case.

## Wiring

Connect four wires from the PN532 to the display board's I2C socket, then set the PN532 to I2C mode.

![Wiring diagram](../reference/wiring-reader.svg)

The I2C socket is 1.25 mm with 4 pins and is called P4 in the vendor's schematic. Its pins are:

| Socket pin | Signal | GPIO |
|---|---|---|
| 1 | 3V3 | |
| 2 | GND | |
| 3 | SCL | 15 |
| 4 | SDA | 16 |

The PN532 runs from pin 1, and the author's build works at 3.3 V. Find pin 1 on your board from the vendor's schematic, which the BOM links, and check it against the markings on the board before you wire. The PN532 header in the diagram runs VCC, SDA, SCL, GND, so the GND and SDA wires cross over the others. SDA goes to SDA and SCL to SCL, and the author's build was detected that way. If the I2C scan finds nothing, swap the two data wires. Go by the labels printed on your module for the power and ground pads. The board also has SPI and UART sockets of the same size, so make sure you plug into the I2C one.

To set the PN532 to I2C mode, put switch 1 ON and switch 2 OFF, then power-cycle the module, because it reads the switches only at power-up.

## On the screen

The reader build has no scale, so its Main screen has no shelf reading and no Config button (Scan spool takes the full width), its Spool screen shows the remaining weight Spoolman holds for the spool, and its Empty weight screen offers only Type it. Everything else works as described in [USING.md](../guides/USING.md).

These pictures are design mocks with sample data, like every screen picture in these guides.

<img src="../images/screens/reader-01-main.png" width="360" alt="Reader Main screen: AMS climate, four slots and the Scan spool button"> <img src="../images/screens/reader-02-spool.png" width="360" alt="Reader Spool screen: remaining weight from Spoolman">

<img src="../images/screens/reader-03-empty-weight-type-it.png" width="360" alt="Reader Empty weight screen: Type it only"> <img src="../images/screens/reader-04-load.png" width="360" alt="Reader Insert into AMS screen">
