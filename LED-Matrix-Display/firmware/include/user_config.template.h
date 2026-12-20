#pragma once

#include <stdint.h>

///////////////////////////////////////////////////////////////////////////////////////
// Copy this file to include/user_config.h and update the values for your environment.
///////////////////////////////////////////////////////////////////////////////////////

// Wi-Fi
constexpr const char *WIFI_SSID = "";
constexpr const char *WIFI_PWD = "";

// MQTT Broker
constexpr const char *MQTT_SERVER = "192.168.1.10";
constexpr uint16_t MQTT_PORT = 1883;
constexpr const char *MQTT_USER = "";      // Leave empty for anonymous auth
constexpr const char *MQTT_PASSWORD = "";  // Leave empty for anonymous auth
constexpr const char *MQTT_CLIENT_ID = "led-matrix-solar";
constexpr const char *MQTT_TOPIC = "smarthome/solar/display";

// Over-the-Air (ArduinoOTA) Updates
constexpr const char *OTA_HOSTNAME = "led-matrix-solar";
constexpr const char *OTA_PASSWORD = "";

// Display Settings (Seengreat RGB Matrix P3.0 64x32)
constexpr uint16_t PANEL_RES_X = 64;
constexpr uint16_t PANEL_RES_Y = 32;
constexpr uint16_t PANEL_CHAIN = 1;
// Driver chip (matches Seengreat's official ESP32-S3 demo; use HUB75_I2S_CFG::SHIFTREG if your panel uses plain shift registers)
#define PANEL_DRIVER HUB75_I2S_CFG::FM6126A
constexpr uint8_t DEFAULT_BRIGHTNESS = 80;       // 0..255 (60..120 works well indoors)
constexpr uint32_t STALE_TIMEOUT_MS = 300000UL;  // 5 min before showing stale-data indicator

// Grid fallback calculation when "GridPower" is omitted from MQTT JSON:
//   false -> GridPower = HousePower - PvPower (assumes HousePower includes ServerPower)
//   true  -> GridPower = (HousePower + ServerPower) - PvPower
constexpr bool GRID_FALLBACK_ADD_SERVER = false;

// 2-character row labels shown next to each icon (e.g. EN: PV/HM/SV/GR, DE: PV/HS/SV/NZ)
constexpr const char *LABEL_PV = "PV";
constexpr const char *LABEL_HOUSE = "HM";
constexpr const char *LABEL_SERVER = "SV";
constexpr const char *LABEL_GRID = "GR";

///////////////////////////////////////////////////////////////////////////////////////
// Seengreat RGB Matrix Adapter Board (E) — ESP32-S3-DevKitC-1 Pin Mapping
// Default: Rev 2.x (V2.2 schematic). Uncomment ADAPTER_BOARD_V1 if using V1.x hardware.
///////////////////////////////////////////////////////////////////////////////////////
// #define ADAPTER_BOARD_V1

#ifdef ADAPTER_BOARD_V1
constexpr int8_t PIN_R1 = 37;
constexpr int8_t PIN_G1 = 6;
constexpr int8_t PIN_B1 = 36;
constexpr int8_t PIN_R2 = 35;
constexpr int8_t PIN_G2 = 5;
constexpr int8_t PIN_B2 = 0;
constexpr int8_t PIN_A = 45;
constexpr int8_t PIN_B = 1;
constexpr int8_t PIN_C = 48;
constexpr int8_t PIN_D = 2;
constexpr int8_t PIN_E = 4;
constexpr int8_t PIN_CLK = 47;
constexpr int8_t PIN_LAT = 38;
constexpr int8_t PIN_OE = 21;
#else
// Rev 2.x (current production Seengreat RGB Matrix Adapter Board (E) Rev 2.2)
constexpr int8_t PIN_R1 = 18;
constexpr int8_t PIN_G1 = 8;
constexpr int8_t PIN_B1 = 17;
constexpr int8_t PIN_R2 = 16;
constexpr int8_t PIN_G2 = 1;
constexpr int8_t PIN_B2 = 15;
constexpr int8_t PIN_A = 7;
constexpr int8_t PIN_B = 48;
constexpr int8_t PIN_C = 6;
constexpr int8_t PIN_D = 47;
constexpr int8_t PIN_E = 2;
constexpr int8_t PIN_CLK = 5;
constexpr int8_t PIN_LAT = 21;
constexpr int8_t PIN_OE = 4;
#endif
