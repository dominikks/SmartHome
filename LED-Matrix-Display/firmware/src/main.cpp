#include <Arduino.h>
#include <ArduinoJson.h>
#include <ArduinoOTA.h>
#include <ESP32-HUB75-MatrixPanel-I2S-DMA.h>
#include <PubSubClient.h>
#include <WiFi.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

#if __has_include("user_config.h")
#include "user_config.h"
#else
#warning "include/user_config.h not found — using include/user_config.template.h defaults"
#include "user_config.template.h"
#endif

#include "icons.h"

// ---------------------------------------------------------------------------
// Data Model
// ---------------------------------------------------------------------------
struct SolarData {
  float pvPowerW = 0.0f;
  float housePowerW = 0.0f;
  float serverPowerW = 0.0f;
  float gridPowerW = 0.0f;  // > 0: importing from grid, < 0: exporting to grid
  bool hasData = false;
  uint32_t lastUpdateMs = 0;
};

// ---------------------------------------------------------------------------
// Globals
// ---------------------------------------------------------------------------
static MatrixPanel_I2S_DMA *dmaDisplay = nullptr;
static WiFiClient wifiClient;
static PubSubClient mqtt(wifiClient);

static SolarData solarData;
static uint8_t currentBrightness = DEFAULT_BRIGHTNESS;
static bool needsRedraw = true;
static bool lastStaleState = false;
static bool otaInProgress = false;

static uint32_t bootStartMs = 0;
static uint32_t lastStatusAnimMs = 0;
static uint8_t statusDotCount = 0;
static int8_t lastStatusPhase = -1;

static uint32_t lastWifiAttemptMs = 0;
static uint32_t lastMqttAttemptMs = 0;
static constexpr uint32_t BOOT_SPLASH_MS = 2000UL;
static constexpr uint32_t STATUS_ANIM_INTERVAL_MS = 400UL;
static constexpr uint32_t WIFI_RETRY_INTERVAL_MS = 5000UL;
static constexpr uint32_t MQTT_RETRY_INTERVAL_MS = 3000UL;

// ---------------------------------------------------------------------------
// Helpers: Power Formatting & Drawing
// ---------------------------------------------------------------------------
static void formatPower(float watts, bool showSign, char *buf, size_t bufLen) {
  const float absW = fabsf(watts);
  const char *sign = "";
  if (showSign) {
    if (watts > 0.5f) {
      sign = "+";
    } else if (watts < -0.5f) {
      sign = "-";
    }
  }

  if (absW < 999.5f) {
    snprintf(buf, bufLen, "%s%dW", sign, (int)lroundf(absW));
  } else if (absW < 9995.0f) {
    const float kw = absW / 1000.0f;
    if (showSign) {
      // e.g. "-2.3kW" / "+1.4kW" (max 6 chars = 36 px)
      snprintf(buf, bufLen, "%s%.1fkW", sign, kw);
    } else {
      // e.g. "3.45kW" (6 chars = 36 px)
      snprintf(buf, bufLen, "%.2fkW", kw);
    }
  } else {
    const float kw = absW / 1000.0f;
    if (showSign) {
      // e.g. "-12kW" (5 chars = 30 px)
      snprintf(buf, bufLen, "%s%dkW", sign, (int)lroundf(kw));
    } else {
      // e.g. "12.4kW" (6 chars = 36 px)
      snprintf(buf, bufLen, "%.1fkW", kw);
    }
  }
}

static void drawIcon7x7(int16_t x, int16_t y, const uint8_t icon[7], uint16_t color) {
  for (int16_t row = 0; row < 7; ++row) {
    const uint8_t bits = icon[row];
    for (int16_t col = 0; col < 7; ++col) {
      if (bits & (0x80 >> col)) {
        dmaDisplay->drawPixel(x + col, y + row, color);
      }
    }
  }
}

static void drawRightAlignedText(int16_t y, const char *text, uint16_t color) {
  const int16_t len = (int16_t)strlen(text);
  // Built-in 5x7 font is 6 px per char, with 1 px trailing space on last glyph
  const int16_t textWidth = len * 6 - 1;
  int16_t x = (int16_t)PANEL_RES_X - textWidth;
  if (x < 24) {
    x = 24;
  }
  dmaDisplay->setTextColor(color);
  dmaDisplay->setCursor(x, y);
  dmaDisplay->print(text);
}

static void drawRow(int16_t y, const uint8_t icon[7], const char *label,
                    const char *value, uint16_t iconColor, uint16_t labelColor,
                    uint16_t valueColor) {
  drawIcon7x7(1, y, icon, iconColor);
  dmaDisplay->setTextColor(labelColor);
  dmaDisplay->setCursor(10, y);
  dmaDisplay->print(label);
  drawRightAlignedText(y, value, valueColor);
}

static void showStatusScreen(const char *line1, const char *line2, uint16_t line1Color,
                             uint16_t line2Color = 0, bool showSunIcon = false) {
  if (!dmaDisplay) return;
  dmaDisplay->clearScreen();
  dmaDisplay->setTextWrap(false);
  dmaDisplay->setTextSize(1);

  int16_t line1X = 2;
  if (showSunIcon) {
    drawIcon7x7(2, 6, ICON_SUN, line1Color);
    line1X = 12;
  }
  dmaDisplay->setTextColor(line1Color);
  dmaDisplay->setCursor(line1X, 6);
  dmaDisplay->print(line1);

  if (line2 && line2[0] != '\0') {
    const uint16_t c2 = (line2Color != 0) ? line2Color : dmaDisplay->color565(180, 180, 180);
    dmaDisplay->setTextColor(c2);
    dmaDisplay->setCursor(2, 18);
    dmaDisplay->print(line2);
  }
  dmaDisplay->flipDMABuffer();
}

static void updateStatusScreen(bool forceRedraw = false) {
  if (!dmaDisplay) return;

  const uint32_t now = millis();
  int8_t phase = 0;
  if ((now - bootStartMs) < BOOT_SPLASH_MS) {
    phase = 0;  // Booting...
  } else if (WiFi.status() != WL_CONNECTED) {
    phase = 1;  // WiFi...
  } else if (!mqtt.connected()) {
    phase = 2;  // MQTT...
  } else {
    phase = 3;  // MQTT OK (waiting for first payload)
  }

  const bool phaseChanged = (phase != lastStatusPhase);
  const bool animTick = (phase < 3) && ((now - lastStatusAnimMs) >= STATUS_ANIM_INTERVAL_MS);

  if (!forceRedraw && !phaseChanged && !animTick) {
    return;
  }

  if (phaseChanged) {
    lastStatusPhase = phase;
    statusDotCount = 0;
    lastStatusAnimMs = now;
  } else if (animTick) {
    statusDotCount = (uint8_t)((statusDotCount + 1) % 4);
    lastStatusAnimMs = now;
  }

  static const char *const DOTS[4] = {"", ".", "..", "..."};
  char line2[16];
  uint16_t line2Color = dmaDisplay->color565(180, 180, 180);

  switch (phase) {
    case 0:
      snprintf(line2, sizeof(line2), "Booting%s", DOTS[statusDotCount]);
      line2Color = dmaDisplay->color565(180, 180, 180);
      break;
    case 1:
      snprintf(line2, sizeof(line2), "WiFi%s", DOTS[statusDotCount]);
      line2Color = dmaDisplay->color565(255, 180, 0);
      break;
    case 2:
      snprintf(line2, sizeof(line2), "MQTT%s", DOTS[statusDotCount]);
      line2Color = dmaDisplay->color565(255, 95, 60);
      break;
    default:
      snprintf(line2, sizeof(line2), "MQTT OK");
      line2Color = dmaDisplay->color565(0, 220, 80);
      break;
  }

  showStatusScreen("Solar", line2, dmaDisplay->color565(255, 200, 0), line2Color, true);
}

static void renderDashboard() {
  if (!dmaDisplay) return;

  if (currentBrightness == 0) {
    dmaDisplay->clearScreen();
    dmaDisplay->flipDMABuffer();
    return;
  }

  dmaDisplay->clearScreen();
  dmaDisplay->setTextWrap(false);
  dmaDisplay->setTextSize(1);

  // Colors
  const bool pvActive = solarData.pvPowerW >= 10.0f;
  const uint16_t colPvIcon = pvActive ? dmaDisplay->color565(255, 200, 0)
                                      : dmaDisplay->color565(110, 90, 25);
  const uint16_t colPvVal = pvActive ? dmaDisplay->color565(255, 215, 40)
                                     : dmaDisplay->color565(130, 130, 130);
  const uint16_t colPvLbl = dmaDisplay->color565(140, 120, 40);

  const uint16_t colHouseIcon = dmaDisplay->color565(40, 180, 255);
  const uint16_t colHouseVal = dmaDisplay->color565(130, 215, 255);
  const uint16_t colHouseLbl = dmaDisplay->color565(50, 115, 150);

  const uint16_t colServerIcon = dmaDisplay->color565(190, 95, 255);
  const uint16_t colServerVal = dmaDisplay->color565(215, 160, 255);
  const uint16_t colServerLbl = dmaDisplay->color565(120, 70, 155);

  const uint8_t *gridIcon = ICON_GRID;
  uint16_t colGridIcon = dmaDisplay->color565(170, 170, 170);
  uint16_t colGridVal = dmaDisplay->color565(210, 210, 210);
  uint16_t colGridLbl = dmaDisplay->color565(115, 115, 115);

  if (solarData.gridPowerW < -10.0f) {
    // Exporting to grid (feeding in)
    gridIcon = ICON_GRID_EXPORT;
    colGridIcon = dmaDisplay->color565(0, 230, 80);
    colGridVal = dmaDisplay->color565(40, 245, 100);
    colGridLbl = dmaDisplay->color565(25, 135, 60);
  } else if (solarData.gridPowerW > 10.0f) {
    // Importing from grid
    gridIcon = ICON_GRID_IMPORT;
    colGridIcon = dmaDisplay->color565(255, 65, 50);
    colGridVal = dmaDisplay->color565(255, 95, 80);
    colGridLbl = dmaDisplay->color565(155, 50, 45);
  }

  char buf[16];

  // Row 0: PV production
  formatPower(solarData.pvPowerW, false, buf, sizeof(buf));
  drawRow(0, ICON_SUN, LABEL_PV, buf, colPvIcon, colPvLbl, colPvVal);

  // Row 1: House consumption
  formatPower(solarData.housePowerW, false, buf, sizeof(buf));
  drawRow(8, ICON_HOUSE, LABEL_HOUSE, buf, colHouseIcon, colHouseLbl, colHouseVal);

  // Row 2: Server consumption
  formatPower(solarData.serverPowerW, false, buf, sizeof(buf));
  drawRow(16, ICON_SERVER, LABEL_SERVER, buf, colServerIcon, colServerLbl, colServerVal);

  // Row 3: Grid import (+) / export (-)
  formatPower(solarData.gridPowerW, true, buf, sizeof(buf));
  drawRow(24, gridIcon, LABEL_GRID, buf, colGridIcon, colGridLbl, colGridVal);

  // Subtle amber pixel indicator in top-right corner if data is stale
  const bool isStale = (millis() - solarData.lastUpdateMs) > STALE_TIMEOUT_MS;
  if (isStale) {
    dmaDisplay->drawPixel(PANEL_RES_X - 1, 0, dmaDisplay->color565(255, 120, 0));
  }

  dmaDisplay->flipDMABuffer();
}

// ---------------------------------------------------------------------------
// Hardware Init: HUB75 LED Matrix
// ---------------------------------------------------------------------------
static void setupDisplay() {
  HUB75_I2S_CFG::i2s_pins pins = {
      PIN_R1, PIN_G1, PIN_B1, PIN_R2, PIN_G2, PIN_B2,
      PIN_A,  PIN_B,  PIN_C,  PIN_D,  PIN_E,
      PIN_LAT, PIN_OE, PIN_CLK,
  };

  HUB75_I2S_CFG mxconfig(PANEL_RES_X, PANEL_RES_Y, PANEL_CHAIN, pins, PANEL_DRIVER);
  mxconfig.double_buff = true;
  mxconfig.i2sspeed = HUB75_I2S_CFG::HZ_10M;

  dmaDisplay = new MatrixPanel_I2S_DMA(mxconfig);
  if (!dmaDisplay->begin()) {
    Serial.println("ERROR: Failed to initialize HUB75 DMA display");
    return;
  }

  dmaDisplay->setBrightness8(currentBrightness);
  dmaDisplay->clearScreen();
  dmaDisplay->flipDMABuffer();
}

// ---------------------------------------------------------------------------
// MQTT Callback
// ---------------------------------------------------------------------------
static void onMqttMessage(char *topic, byte *payload, unsigned int length) {
  Serial.printf("MQTT [%s] (%u bytes)\n", topic, length);

  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, payload, length);
  if (err) {
    Serial.printf("JSON parse error: %s\n", err.c_str());
    return;
  }

  bool gotPowerField = false;

  if (doc["PvPower"].is<float>()) {
    solarData.pvPowerW = doc["PvPower"].as<float>();
    gotPowerField = true;
  }
  if (doc["HousePower"].is<float>()) {
    solarData.housePowerW = doc["HousePower"].as<float>();
    gotPowerField = true;
  }
  if (doc["ServerPower"].is<float>()) {
    solarData.serverPowerW = doc["ServerPower"].as<float>();
    gotPowerField = true;
  }

  if (doc["GridPower"].is<float>()) {
    solarData.gridPowerW = doc["GridPower"].as<float>();
    gotPowerField = true;
  } else if (gotPowerField) {
    const float totalLoad =
        solarData.housePowerW + (GRID_FALLBACK_ADD_SERVER ? solarData.serverPowerW : 0.0f);
    solarData.gridPowerW = totalLoad - solarData.pvPowerW;
  }

  if (doc["Brightness"].is<int>()) {
    int b = doc["Brightness"].as<int>();
    if (b < 0) b = 0;
    if (b > 255) b = 255;
    currentBrightness = (uint8_t)b;
    if (dmaDisplay) {
      dmaDisplay->setBrightness8(currentBrightness);
    }
    needsRedraw = true;
  }

  if (gotPowerField) {
    solarData.hasData = true;
    solarData.lastUpdateMs = millis();
    lastStaleState = false;
    needsRedraw = true;
  }
}

// ---------------------------------------------------------------------------
// Network & OTA
// ---------------------------------------------------------------------------
static void setupOta() {
  ArduinoOTA.setHostname(OTA_HOSTNAME);
  if (OTA_PASSWORD[0] != '\0') {
    ArduinoOTA.setPassword(OTA_PASSWORD);
  }

  ArduinoOTA
      .onStart([]() {
        otaInProgress = true;
        Serial.println("OTA update starting...");
        if (dmaDisplay) {
          showStatusScreen("OTA...", "Updating", dmaDisplay->color565(0, 180, 255));
          delay(100);
          // Pause HUB75 DMA during flash writes to avoid watchdog/glitch issues on ESP32-S3
          dmaDisplay->stopDMAoutput();
        }
      })
      .onEnd([]() {
        Serial.println("\nOTA update complete");
      })
      .onProgress([](unsigned int progress, unsigned int total) {
        if (total > 0) {
          Serial.printf("OTA progress: %u%%\r", (progress * 100U) / total);
        }
      })
      .onError([](ota_error_t error) {
        Serial.printf("OTA error [%u], restarting to restore display...\n", error);
        otaInProgress = false;
        delay(200);
        ESP.restart();
      });

  ArduinoOTA.begin();
}

static void maintainWifi() {
  if (WiFi.status() == WL_CONNECTED) {
    return;
  }
  const uint32_t now = millis();
  if (lastWifiAttemptMs == 0 || (now - lastWifiAttemptMs) >= WIFI_RETRY_INTERVAL_MS) {
    lastWifiAttemptMs = now;
    if (WIFI_SSID[0] == '\0') {
      Serial.println("WiFi SSID is empty — configure include/user_config.h");
      return;
    }
    Serial.printf("Connecting to WiFi '%s'...\n", WIFI_SSID);
    WiFi.mode(WIFI_STA);
    WiFi.setHostname(OTA_HOSTNAME);
    WiFi.begin(WIFI_SSID, WIFI_PWD);
  }
}

static void maintainMqtt() {
  if (WiFi.status() != WL_CONNECTED || mqtt.connected()) {
    return;
  }
  const uint32_t now = millis();
  if (lastMqttAttemptMs == 0 || (now - lastMqttAttemptMs) >= MQTT_RETRY_INTERVAL_MS) {
    lastMqttAttemptMs = now;
    Serial.printf("Connecting to MQTT %s:%u (IP %s)...\n",
                  MQTT_SERVER, MQTT_PORT, WiFi.localIP().toString().c_str());

    bool ok = false;
    if (MQTT_USER[0] != '\0') {
      ok = mqtt.connect(MQTT_CLIENT_ID, MQTT_USER, MQTT_PASSWORD);
    } else {
      ok = mqtt.connect(MQTT_CLIENT_ID);
    }

    if (ok) {
      Serial.printf("MQTT connected, subscribing to '%s'\n", MQTT_TOPIC);
      mqtt.subscribe(MQTT_TOPIC);
    } else {
      Serial.printf("MQTT connect failed (rc=%d)\n", mqtt.state());
    }
  }
}

// ---------------------------------------------------------------------------
// Arduino Entry Points
// ---------------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("LED Matrix Solar Display booting...");

  setupDisplay();
  bootStartMs = millis();
  updateStatusScreen(true);

  mqtt.setServer(MQTT_SERVER, MQTT_PORT);
  mqtt.setBufferSize(1024);
  mqtt.setCallback(onMqttMessage);

  maintainWifi();
  setupOta();
}

void loop() {
  ArduinoOTA.handle();
  if (otaInProgress) {
    return;
  }

  maintainWifi();
  maintainMqtt();
  mqtt.loop();

  const bool inBootSplash = (millis() - bootStartMs) < BOOT_SPLASH_MS;
  if (inBootSplash || !solarData.hasData) {
    updateStatusScreen();
    return;
  }

  const bool isStale = (millis() - solarData.lastUpdateMs) > STALE_TIMEOUT_MS;
  if (isStale != lastStaleState) {
    lastStaleState = isStale;
    needsRedraw = true;
  }
  if (needsRedraw) {
    needsRedraw = false;
    renderDashboard();
  }
}
