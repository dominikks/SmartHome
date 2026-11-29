# ESP32-S3 HUB75 / HUB75E Adapter PCB

A 100% top-mounted, through-hole, hand-solderable **`96 mm × 46 mm`** adapter PCB designed in **tscircuit** that connects a **Waveshare HUB75 / HUB75E RGB LED matrix panel** (sized to sit comfortably inside the rear frame of a `P2.5-64×32` `160 × 80 mm` panel) to a budget **44-pin ESP32-S3-DevKitC-1** using the panel's included **16-pin HUB75 ribbon cable**, provides a **single 5V/3A USB-C power input**, and breaks out an I2C header on the left edge for a **BME680 / BME280** temperature/humidity/pressure breakout board.

## Preview

| PCB Layout (`96 × 46 mm`) | 3D Render |
| --- | --- |
| ![PCB Layout](./docs/pcb.png) | ![3D Render](./docs/3d.png) |

![Schematic](./docs/schematic.png)

## Key Features

- **Shrouded HUB75 Male Box Header (`J_HUB75`)**: Top-mounted `2×8` (2.54 mm) shrouded male IDC header (`DC3-2.54-16PAS`, JLCPCB/LCSC `C2977594`) plugs straight into the panel's included 16-pin HUB75 ribbon cable — zero mechanical sensitivity to panel batch differences or center `VH4` plug height.
- **64×32 & 64×64 Support (`JP_E`)**: 3-pin 2.54 mm jumper header selects HUB75 Pin 8:
  - **Shunt on pins 1–2 (`E_IO10`–`P8_E`)**: Connects `GPIO10` for `64×64` (1/32 scan, HUB75E) panels.
  - **Shunt on pins 2–3 (`P8_E`–`GND`)** (or remove shunt): Grounds Pin 8 safely for `64×32` (1/16 scan, HUB75) panels.
- **Universal Dual-Width ESP32-S3 Socket (`U1`)**: Accepts **both** `22.86 mm` (0.9" official Espressif `ESP32-S3-DevKitC-1`) and `25.40 mm` (1.0" generic `YD-ESP32-S3` / `N16R8` clones). Solder one `1×22` female header on the bottom row and one on whichever top row fits your board.
- **Single External 5V USB-C Power Input (`J_USBC`)**: Right-angle edge-mount 6-pin through-hole USB-C receptacle (JLCPCB/LCSC `C53446813`) on the **right edge (`+X`)** with `5.1 kΩ` `CC1`/`CC2` pull-downs (`R1`, `R2`) for standard 5V/3A USB-C power supplies.
- **Internal Panel Power Output (`J_PWR_OUT`)**: 2-pin 5.08 mm 18 A screw terminal (JLCPCB/LCSC `C8465`) on the **left edge (`-X`, lower half)** connects directly to the bare/spade leads of the Waveshare panel's included VH4 power cable, buffered by a `470 µF` electrolytic (`C1`) + `100 nF` ceramic (`C2`) capacitor.
- **USB Flash Back-Power Protection (`D1`)**: `1N5819` Schottky diode feeds 5V to the ESP32-S3 while preventing your PC's USB port from trying to power the LED matrix when flashing firmware.
- **BME680 / BME280 I2C Header (`J_BME`)**: 4-pin 2.54 mm header (`3V3`, `GND`, `SCL`, `SDA`) on the cool left edge (`7 mm` clear of the ESP32-S3, clear of `J_PWR_OUT` and the `H1` M3 screw) so a sensor breakout board can plug directly onto the header extending outward past the left edge — or connect via a short 4-wire cable to a vented wall of your enclosure.
- **3D-Printed Enclosure Friendly (fits inside Waveshare `P2.5-64×32` `160 × 80 mm` rear frame):**
  - Board outline: **`96.0 mm × 46.0 mm`** (`17 mm` margin top & bottom and `32 mm` left & right inside a `160 × 80 mm` panel, staying inside the panel's rear plastic frame & M3 screw bosses).
  - Mounting holes: **4× M3 (`3.2 mm` drill)** at `(±43 mm, ±18 mm)` — exact **`86.0 mm × 36.0 mm`** center-to-center hole pattern (`5 mm` inset from every edge).
  - **Side-only cable exits:** `J_USBC` exits out the **right edge** (`x = +48 mm, y = -5 mm`) and `J_PWR_OUT` exits out the **left edge** (`x = -48 mm, y = -7.5 mm`) — nothing exits the top or bottom edges.
  - All components are **top-mounted** (flat underside) and **outside** the ESP32-S3 footprint (standard radial capacitor heights fit freely).

## GPIO Pin Mapping (`ESP32-S3-DevKitC-1`)

All 16 used GPIOs avoid Octal PSRAM (`GPIO35/36/37`), native USB (`GPIO19/20`), UART0 (`GPIO43/44`), strapping pins (`GPIO0/3/45/46`), and the onboard RGB LED (`GPIO48`).

| Signal | ESP32-S3 GPIO | Header / Pin |
| --- | --- | --- |
| `R1` | `GPIO4` | `J_HUB75` Pin 1 |
| `G1` | `GPIO5` | `J_HUB75` Pin 2 |
| `B1` | `GPIO6` | `J_HUB75` Pin 3 |
| `R2` | `GPIO7` | `J_HUB75` Pin 5 |
| `G2` | `GPIO15` | `J_HUB75` Pin 6 |
| `B2` | `GPIO16` | `J_HUB75` Pin 7 |
| `A` | `GPIO17` | `J_HUB75` Pin 9 |
| `B` | `GPIO18` | `J_HUB75` Pin 10 |
| `C` | `GPIO8` | `J_HUB75` Pin 11 |
| `D` | `GPIO9` | `J_HUB75` Pin 12 |
| `E` *(optional)* | `GPIO10` | `JP_E` Pin 1 → `J_HUB75` Pin 8 |
| `CLK` | `GPIO11` | `J_HUB75` Pin 13 |
| `LAT` | `GPIO12` | `J_HUB75` Pin 14 |
| `OE` | `GPIO13` | `J_HUB75` Pin 15 |
| `I2C SDA` (BME680/280) | `GPIO1` | `J_BME` Pin 4 |
| `I2C SCL` (BME680/280) | `GPIO2` | `J_BME` Pin 3 |

## Arduino Pin Config (`ESP32-HUB75-MatrixPanel-DMA` + `Wire`)

```cpp
#include <Wire.h>
#include <ESP32-HUB75-MatrixPanel-I2S-DMA.h>

#define PANEL_RES_X 64
#define PANEL_RES_Y 64 // or 32 for 64x32 (set E_PIN = -1 and shunt JP_E 2-3)
#define PANEL_CHAIN 1

HUB75_I2S_CFG::i2s_pins pins = {
  4,  // R1
  5,  // G1
  6,  // B1
  7,  // R2
  15, // G2
  16, // B2
  17, // A
  18, // B
  8,  // C
  9,  // D
  10, // E (use -1 for 64x32 panels)
  12, // LAT
  13, // OE
  11  // CLK
};

// In setup():
// Wire.begin(1, 2); // SDA = GPIO1, SCL = GPIO2 for BME680/BME280
```

## Through-Hole Bill of Materials (BOM)

| Ref | Qty | Part / Value | Footprint / Package | LCSC / JLCPCB |
| --- | --- | --- | --- | --- |
| `J_USBC` | 1 | LXWCONN `TCB434` 6-pin 5V/3A USB-C right-angle | Through-hole Plugin | `C53446813` |
| `J_PWR_OUT` | 1 | `WJ500V-5.08-2P` 2-pin 5.08 mm 18A screw terminal | Through-hole | `C8465` |
| `J_HUB75` | 1 | `DC3-2.54-16PAS` `2×8` (16-pin) shrouded male IDC box header | Top side (for ribbon cable) | `C2977594` |
| `U1` | 2 | `1×22` 2.54 mm female pin header sockets (for ESP32-S3) | Top side (0.9" or 1.0" row) | Generic |
| `J_BME` | 1 | `1×4` 2.54 mm female (or male) pin header | Top side | Generic |
| `JP_E` | 1 | `1×3` 2.54 mm male pin header + 1 jumper shunt | Top side | Generic |
| `D1` | 1 | `1N5819` Schottky diode (40V 1A) | DO-41 axial (10.16 mm) | Generic |
| `C1` | 1 | `470 µF` 16V electrolytic capacitor | Radial Ø8 mm, 3.5 mm pitch | Generic |
| `C2` | 1 | `100 nF` 50V ceramic capacitor | Radial 2.54 mm pitch | Generic |
| `R1`, `R2` | 2 | `5.1 kΩ` 1/4W resistor (1% or 5%) | Axial 10.16 mm | Generic |
| `R3` | 1 | `1 kΩ` 1/4W resistor | Axial 10.16 mm | Generic |
| `LED1` | 1 | 3 mm green LED | Through-hole 2.54 mm | Generic |

## Build & Export Commands

```bash
tsci build --pcb-png --schematic-png index.circuit.tsx
tsci check netlist index.circuit.tsx
tsci check schematic-placement index.circuit.tsx
tsci check placement index.circuit.tsx
tsci check shorts index.circuit.tsx
tsci check pcb-style index.circuit.tsx
tsci dev # open local UI to download JLCPCB Gerber / BOM / PnP zip
```
