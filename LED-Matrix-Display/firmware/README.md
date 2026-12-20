# LED Matrix Solar Display Firmware (PlatformIO / ESP32-S3)

PlatformIO firmware for displaying live **PV solar production**, **house consumption**, **server consumption**, and **grid import/export** on a **64×32 HUB75 RGB LED matrix** over MQTT.

## Display Preview

![64x32 RGB LED Matrix Solar Dashboard Preview](./images/display_preview.png)

All four live metrics are shown simultaneously on four color-coded rows:

| Row | Icon | Label | Metric | Color |
| --- | --- | --- | --- | --- |
| 1 | Sun | `PV` | Live solar production (`W` / `kW`) | Yellow (dimmed at `0 W`) |
| 2 | House | `HM` | House consumption (`W` / `kW`) | Sky blue / cyan |
| 3 | Server rack | `SV` | Server / homelab consumption (`W` / `kW`) | Violet / purple |
| 4 | Arrow / Pylon | `GR` | Grid import (`+`) / export (`-`) | **Green** exporting · **Red** importing |

A subtle amber dot appears in the top-right pixel if no MQTT update has arrived for more than `STALE_TIMEOUT_MS` (default: 5 minutes).

## Hardware

- **Controller**: 44-pin `ESP32-S3-DevKitC-1` (dual USB-C)
- **Adapter Board**: Seengreat `RGB Matrix Adapter Board (E)` Rev 2.2 *(V1.x pinout also supported via `#define ADAPTER_BOARD_V1` in `user_config.h`)*
- **LED Matrix**: Seengreat `RGB Matrix P3.0 64×32` (`192 × 96 mm`, HUB75, 1/16 scan)

### Pin Mapping (Seengreat Adapter Board (E) Rev 2.2 → ESP32-S3-DevKitC-1)

| HUB75 Signal | GPIO | HUB75 Signal | GPIO |
| --- | --- | --- | --- |
| `R1` | `18` | `A` | `7` |
| `G1` | `8` | `B` | `48` |
| `B1` | `17` | `C` | `6` |
| `R2` | `16` | `D` | `47` |
| `G2` | `1` | `E` | `2` |
| `B2` | `15` | `CLK` | `5` |
| `LAT` | `21` | `OE` | `4` |

## MQTT JSON Payload

Publish a JSON object (all power values in **Watts**) to the configured `MQTT_TOPIC` (default: `smarthome/solar/display`):

```json
{
  "PvPower": 3450,
  "HousePower": 1120,
  "ServerPower": 185,
  "GridPower": -2330,
  "Brightness": 80
}
```

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `PvPower` | number (W) | Yes | Live solar / PV generation |
| `HousePower` | number (W) | Yes | Live house consumption |
| `ServerPower` | number (W) | Yes | Live separate server / homelab consumption |
| `GridPower` | number (W) | Optional | Positive (`+`) = importing from grid (red), negative (`-`) = exporting to grid (green). If omitted, calculated as `HousePower - PvPower` *(or `(HousePower + ServerPower) - PvPower` when `GRID_FALLBACK_ADD_SERVER = true`)* |
| `Brightness` | integer (`0–255`) | Optional | Adjusts matrix brightness live (`0` turns display off at night while keeping Wi-Fi/MQTT/OTA active) |

Quick test with `mosquitto_pub`:

```bash
mosquitto_pub -h 192.168.1.10 -t smarthome/solar/display \
  -m '{"PvPower":3450,"HousePower":1120,"ServerPower":185,"GridPower":-2330,"Brightness":80}'
```

## Setup & Flashing (PlatformIO)

1. Install **VS Code** with the **PlatformIO IDE** extension (or the `pio` CLI).
2. Copy `include/user_config.template.h` to `include/user_config.h` (gitignored) and fill in your Wi-Fi, MQTT broker, and OTA credentials.
   - You can also customize the 2-letter row labels (`LABEL_PV`, `LABEL_HOUSE`, `LABEL_SERVER`, `LABEL_GRID`, e.g. `PV`/`HS`/`SV`/`NZ` for German) in `include/user_config.h`.
3. Connect the ESP32-S3's **`ESP FLASH`** USB-C port to your computer, open `LED-Matrix-Display/firmware` in PlatformIO, and run **Upload** (`pio run -t upload`).
   - All library dependencies (`ESP32-HUB75-MatrixPanel-I2S-DMA`, `Adafruit GFX`, `ArduinoJson`, `PubSubClient`) are pinned in [`platformio.ini`](./platformio.ini) and downloaded automatically.
4. For subsequent wireless updates, uncomment `[env:esp32-s3-ota]` in [`platformio.ini`](./platformio.ini) with the IP address shown on boot and run `pio run -e esp32-s3-ota -t upload`. *(HUB75 DMA output is automatically paused during OTA flash writes.)*
