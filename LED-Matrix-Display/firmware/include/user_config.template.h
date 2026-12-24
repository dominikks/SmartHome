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

// Display Settings
constexpr uint8_t DEFAULT_BRIGHTNESS = 80;       // 0..255 (60..120 works well indoors)
constexpr uint32_t STALE_TIMEOUT_MS = 300000UL;  // 5 min before showing stale-data indicator

// 2-character row labels shown next to each icon (e.g. EN: PV/HM/SV/GR, DE: PV/HS/SV/NZ)
constexpr const char *LABEL_PV = "PV";
constexpr const char *LABEL_HOUSE = "HM";
constexpr const char *LABEL_SERVER = "SV";
constexpr const char *LABEL_GRID = "GR";
