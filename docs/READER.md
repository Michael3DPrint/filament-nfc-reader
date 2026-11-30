# The reader

The reader is the display board and the PN532 in a small printed case, with no scale and no shelf sensor. Flash `esphome/filament-selector.yaml`. The services, configuration, flashing and troubleshooting are in [SETUP.md](SETUP.md), and the screens in [USING.md](USING.md).

## Parts and case

You need an ES3C40P 4.0" ESP32-S3 display board, a PN532 NFC module, a 4-pin 1.25 mm cable, NFC tags and a soldering iron. [BOM.md](BOM.md) has the full list, and [hardware/case](../hardware/case/README.md) has a printable case.

## Wiring

Connect four wires from the PN532 to the display board's I2C socket, then set the PN532 to I2C mode.

![Wiring diagram](wiring-diagram.svg)

The I2C socket is 1.25 mm with 4 pins and is called P4 in the vendor's schematic. Its pins are:

| Socket pin | Signal | Note |
|---|---|---|
| 1 | 3V3 | |
| 2 | GND | |
| 3 | SCL | GPIO15 |
| 4 | SDA | GPIO16 |

Find pin 1 on your board from the vendor's schematic, which the BOM links, and check it against the markings on the board before you wire. The PN532 header in the diagram runs VCC, SDA, SCL, GND, so the GND and SDA wires cross over the others. That header order comes from the author's wiring drawing and has not been checked on the module, so go by the labels printed on your module. The board also has SPI and UART sockets of the same size, so make sure you plug into the I2C one.

The PN532 runs from the board's 3V3 pin, and the author's build works at 3.3 V.

To set the PN532 to I2C mode, put switch 1 ON and switch 2 OFF, then power-cycle the module, because it reads the switches only at power-up.

## On the screen

The reader build has no scale, so its Main screen has taller slot cards and no weight bar, its Spool screen shows the remaining weight Spoolman holds for the spool, and its Empty weight screen offers only Type it. Everything else works as described in [USING.md](USING.md).

The pictures are design mocks with invented sample data, drawn to the screen's size and colors; they are not photos of the device.

<img src="images/screens/reader-01-main.png" width="360" alt="Reader Main screen: AMS climate and four slots"> <img src="images/screens/reader-02-spool.png" width="360" alt="Reader Spool screen: remaining weight from Spoolman">

<img src="images/screens/reader-03-empty-weight-type-it.png" width="360" alt="Reader Empty weight screen: Type it only"> <img src="images/screens/reader-04-load.png" width="360" alt="Reader Load screen">
