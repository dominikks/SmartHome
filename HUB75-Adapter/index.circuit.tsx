import { Esp32S3DevKitC1 } from "./components/Esp32S3DevKitC1"
import { Hub75Header } from "./components/Hub75Header"
import { PowerTerminal } from "./components/PowerTerminal"
import { PowerLed3mm, SchottkyDo41 } from "./components/ThroughHoleParts"
import { UsbCPowerJack } from "./components/UsbCPowerJack"

/**
 * Waveshare HUB75 / HUB75E Ribbon-Cable Adapter for ESP32-S3-DevKitC-1
 *
 * Features:
 * - 100% top-mounted, through-hole hand-solderable design (no SMD assembly required)
 * - Slim 96mm x 46mm horizontal profile fits comfortably inside the 160x80mm
 *   Waveshare P2.5-64x32 rear frame & M3 screw boundary (17mm margin top & bottom)
 * - Side-only cable exits: 5V USB-C power on right edge (+X), 5V panel terminal on left edge (-X);
 *   zero wires exiting the top or bottom edges
 * - Shrouded 2x8 male IDC box header (JLCPCB C2977594) for the panel's 16-pin ribbon cable
 * - Dual-width 44-pin ESP32-S3-DevKitC-1 socket (0.9" official + 1.0" YD-ESP32-S3 clones)
 * - Zero components underneath the ESP32-S3 (standard radial capacitor heights fit freely)
 * - Single external 5V/3A power entry via right-angle through-hole USB-C (JLCPCB C53446813)
 * - 5.08mm 2-pin screw terminal (JLCPCB C8465) for the panel's internal VH4 power cable
 * - 1N5819 Schottky diode prevents back-powering the LED matrix when flashing ESP32 via USB
 * - 3-pin jumper (JP_E) selects HUB75 Pin 8: 1-2 = GPIO10 (64x64 E-line), 2-3 = GND (64x32)
 * - 4-pin 2.54mm header (J_BME) on the cool left edge (7mm clear of ESP32-S3, breakout extends left)
 * - 4x M3 (3.2mm) corner mounting holes on an exact 86mm x 36mm grid for 3D-printed enclosures
 */
export default () => (
  <board width="96mm" height="46mm" layers={2} minTraceWidth="0.25mm">
    {/* === Schematic Sheet & Functional Sections === */}
    <schematicsheet
      name="Main"
      displayName="ESP32-S3 HUB75 Adapter"
      sheetIndex={0}
    />
    <schematicsection name="Power" displayName="5V USB-C Power & Protection" />
    <schematicsection
      name="MCU"
      displayName="ESP32-S3-DevKitC-1 (0.9in / 1.0in)"
    />
    <schematicsection name="Display" displayName="HUB75 / HUB75E Matrix Header" />
    <schematicsection name="Sensor" displayName="BME680 / BME280 I2C Header" />

    {/* === Power & Ground Nets === */}
    <net name="VBUS_5V" isPowerNet />
    <net name="ESP_5V" isPowerNet />
    <net name="V3_3" isPowerNet />
    <net name="GND" isGroundNet />

    {/* === 4x M3 Corner Mounting Holes (86mm x 36mm exact grid, 5mm inset) === */}
    <hole name="H1" diameter="3.2mm" pcbX={-43} pcbY={18} />
    <hole name="H2" diameter="3.2mm" pcbX={43} pcbY={18} />
    <hole name="H3" diameter="3.2mm" pcbX={-43} pcbY={-18} />
    <hole name="H4" diameter="3.2mm" pcbX={43} pcbY={-18} />

    {/* === Silkscreen Board Info & Enclosure / Jumper Legend === */}
    <silkscreentext
      text="HUB75 ADAPTER v1.6"
      pcbX={-34}
      pcbY={-19.5}
      fontSize="0.8mm"
      anchorAlignment="center"
    />
    <silkscreentext
      text="M3: 86x36mm"
      pcbX={-34}
      pcbY={-21.1}
      fontSize="0.7mm"
      anchorAlignment="center"
    />
    <silkscreentext
      text="1-2=64x64 2-3=64x32"
      pcbX={-28}
      pcbY={-21.6}
      fontSize="0.68mm"
      anchorAlignment="center"
    />
    <silkscreentext
      text="BME680/280"
      pcbX={-37.5}
      pcbY={18.5}
      fontSize="0.75mm"
      anchorAlignment="center"
    />

    {/* === Bottom Ground Plane === */}
    <copperpour connectsTo="net.GND" layer="bottom" clearance="0.25mm" />

    {/* ===================================================================== */}
    {/* SECTION 1: 5V USB-C POWER ENTRY, BULK FILTERING & PANEL OUTPUT        */}
    {/* ===================================================================== */}

    {/* Right-angle through-hole 6-pin USB-C power jack on RIGHT edge (+X) */}
    <UsbCPowerJack
      name="J_USBC"
      pcbX={38.2}
      pcbY={-5.0}
      pcbRotation={90}
      schSheetName="Main"
      schSectionName="Power"
      schX={-11}
      schY={2}
    />

    {/* USB-C 5.1k CC1 / CC2 pull-down resistors (request 5V/3A from USB-C PSU) */}
    <resistor
      name="R1"
      resistance="5.1k"
      footprint="axial_p0.4in"
      pcbX={38.5}
      pcbY={0.0}
      pcbRotation={0}
      schSheetName="Main"
      schSectionName="Power"
      schX={-8.2}
      schY={2.5}
      schRotation={270}
    />
    <resistor
      name="R2"
      resistance="5.1k"
      footprint="axial_p0.4in"
      pcbX={38.5}
      pcbY={-10.0}
      pcbRotation={0}
      schSheetName="Main"
      schSectionName="Power"
      schX={-6.8}
      schY={2.5}
      schRotation={270}
    />

    {/* 2-pin 5.08mm screw terminal for panel's VH4 5V power cable (faces LEFT edge -X) */}
    <PowerTerminal
      name="J_PWR_OUT"
      pcbX={-41.5}
      pcbY={-7.5}
      pcbRotation={90}
      schSheetName="Main"
      schSectionName="Power"
      schX={-11}
      schY={-3.5}
    />

    {/* Bulk 470uF 16V electrolytic + 100nF ceramic bypass caps on 5V rail (clear of ESP32) */}
    <capacitor
      name="C1"
      capacitance="470uF"
      maxVoltageRating="16V"
      polarized
      footprint="electrolytic_d8mm_p3.5mm"
      pcbX={27.5}
      pcbY={-17.2}
      pcbRotation={0}
      schSheetName="Main"
      schSectionName="Power"
      schX={-8.5}
      schY={-3.5}
      schRotation={270}
    />
    <capacitor
      name="C2"
      capacitance="100nF"
      maxVoltageRating="50V"
      footprint="radial_p2.54mm"
      pcbX={18.5}
      pcbY={-17.2}
      pcbRotation={0}
      schSheetName="Main"
      schSectionName="Power"
      schX={-6.8}
      schY={-3.5}
      schRotation={270}
    />

    {/* 1N5819 Schottky diode: feeds ESP32 5V while blocking USB back-power to matrix */}
    <SchottkyDo41
      name="D1"
      manufacturerPartNumber="1N5819"
      pcbX={19.5}
      pcbY={-10.5}
      pcbRotation={0}
      schSheetName="Main"
      schSectionName="Power"
      schX={-4.8}
      schY={0.2}
      schRotation={90}
    />

    {/* 5V Power indicator LED + 1k current-limiting resistor */}
    <resistor
      name="R3"
      resistance="1k"
      footprint="axial_p0.4in"
      pcbX={33.0}
      pcbY={11.5}
      pcbRotation={90}
      schSheetName="Main"
      schSectionName="Power"
      schX={-4.8}
      schY={-2.0}
      schRotation={270}
    />
    <PowerLed3mm
      name="LED1"
      color="green"
      pcbX={39.5}
      pcbY={9.0}
      pcbRotation={0}
      schSheetName="Main"
      schSectionName="Power"
      schX={-4.8}
      schY={-4.2}
      schRotation={270}
    />

    {/* ===================================================================== */}
    {/* SECTION 2: ESP32-S3-DevKitC-1 DUAL-WIDTH SOCKET (HORIZONTAL)          */}
    {/* ===================================================================== */}
    <Esp32S3DevKitC1
      name="U1"
      pcbX={-2.5}
      pcbY={7.6}
      pcbRotation={90}
      schSheetName="Main"
      schSectionName="MCU"
      schX={1.5}
      schY={0}
    />

    {/* ===================================================================== */}
    {/* SECTION 3: HUB75 / HUB75E SHROUDED RIBBON HEADER & E-LINE JUMPER      */}
    {/* ===================================================================== */}
    <Hub75Header
      name="J_HUB75"
      pcbX={-7.5}
      pcbY={-16.8}
      pcbRotation={0}
      schSheetName="Main"
      schSectionName="Display"
      schX={9.5}
      schY={2.0}
    />

    {/* 3-pin 2.54mm jumper header: 1-2 = GPIO10 (64x64 E-line), 2-3 = GND (64x32) */}
    <pinheader
      name="JP_E"
      pinCount={3}
      gender="male"
      pitch="2.54mm"
      footprint="pinrow3_p2.54mm"
      showSilkscreenPinLabels={true}
      pinLabels={["E_IO10", "P8_E", "GND"]}
      pcbX={-28.0}
      pcbY={-16.5}
      pcbRotation={90}
      schSheetName="Main"
      schSectionName="Display"
      schX={9.5}
      schY={-2.5}
      schWidth={0.95}
    />

    {/* ===================================================================== */}
    {/* SECTION 4: BME680 / BME280 I2C SENSOR BREAKOUT HEADER (LEFT EDGE)     */}
    {/* ===================================================================== */}
    <pinheader
      name="J_BME"
      pinCount={4}
      gender="female"
      pitch="2.54mm"
      footprint="pinrow4_p2.54mm"
      showSilkscreenPinLabels={true}
      pinLabels={["3V3", "GND", "SCL", "SDA"]}
      pcbX={-42.0}
      pcbY={6.8}
      pcbRotation={90}
      schSheetName="Main"
      schSectionName="Sensor"
      schX={9.5}
      schY={-6.0}
      schWidth={0.485}
    />

    {/* ===================================================================== */}
    {/* ELECTRICAL CONNECTIONS                                                */}
    {/* ===================================================================== */}

    {/* USB-C 5V Power & CC1/CC2 */}
    <trace from="J_USBC.VBUS1" to="net.VBUS_5V" thickness="0.35mm" />
    <trace from="J_USBC.VBUS2" to="net.VBUS_5V" thickness="0.35mm" />
    <trace from="J_USBC.GND1" to="net.GND" />
    <trace from="J_USBC.GND2" to="net.GND" />
    <trace from="J_USBC.SHELL1" to="net.GND" />
    <trace from="J_USBC.SHELL2" to="net.GND" />

    <trace from="J_USBC.CC1" to="R1.pin1" />
    <trace from="R1.pin2" to="net.GND" />
    <trace from="J_USBC.CC2" to="R2.pin1" />
    <trace from="R2.pin2" to="net.GND" />

    {/* 5V Panel Output & Bulk Filtering */}
    <trace from="J_PWR_OUT.V5" to="net.VBUS_5V" thickness="1.0mm" />
    <trace from="J_PWR_OUT.GND" to="net.GND" />
    <trace from="C1.pin1" to="net.VBUS_5V" thickness="0.8mm" />
    <trace from="C1.pin2" to="net.GND" />
    <trace from="C2.pin1" to="net.VBUS_5V" />
    <trace from="C2.pin2" to="net.GND" />

    {/* Schottky diode back-power protection to ESP32-S3 5V pin */}
    <trace from="D1.anode" to="net.VBUS_5V" thickness="0.6mm" />
    <trace from="D1.cathode" to="net.ESP_5V" thickness="0.6mm" />
    <trace from="U1.V5" to="net.ESP_5V" thickness="0.6mm" />

    {/* Power LED */}
    <trace from="R3.pin1" to="net.VBUS_5V" />
    <trace from="R3.pin2" to="LED1.anode" />
    <trace from="LED1.cathode" to="net.GND" />

    {/* ESP32-S3 Power & Ground (both 0.9" narrow and 1.0" wide right rows) */}
    <trace from="U1.V3_3_A" to="net.V3_3" />
    <trace from="U1.V3_3_B" to="net.V3_3" />
    <trace from="U1.GND_L" to="net.GND" />
    <trace from="U1.GND_N1" to="net.GND" />
    <trace from="U1.GND_N2" to="net.GND" />
    <trace from="U1.GND_N3" to="net.GND" />
    <trace from="U1.GND_W1" to="net.GND" />
    <trace from="U1.GND_W2" to="net.GND" />
    <trace from="U1.GND_W3" to="net.GND" />

    {/* HUB75 / HUB75E Data, Address & Control Signals (all on clean J1 GPIOs) */}
    <trace from="U1.IO4" to="net.HUB75_R1" />
    <trace from="J_HUB75.R1" to="net.HUB75_R1" />

    <trace from="U1.IO5" to="net.HUB75_G1" />
    <trace from="J_HUB75.G1" to="net.HUB75_G1" />

    <trace from="U1.IO6" to="net.HUB75_B1" />
    <trace from="J_HUB75.B1" to="net.HUB75_B1" />

    <trace from="U1.IO7" to="net.HUB75_R2" />
    <trace from="J_HUB75.R2" to="net.HUB75_R2" />

    <trace from="U1.IO15" to="net.HUB75_G2" />
    <trace from="J_HUB75.G2" to="net.HUB75_G2" />

    <trace from="U1.IO16" to="net.HUB75_B2" />
    <trace from="J_HUB75.B2" to="net.HUB75_B2" />

    <trace from="U1.IO17" to="net.HUB75_A" />
    <trace from="J_HUB75.A" to="net.HUB75_A" />

    <trace from="U1.IO18" to="net.HUB75_B" />
    <trace from="J_HUB75.B" to="net.HUB75_B" />

    <trace from="U1.IO8" to="net.HUB75_C" />
    <trace from="J_HUB75.C" to="net.HUB75_C" />

    <trace from="U1.IO9" to="net.HUB75_D" />
    <trace from="J_HUB75.D" to="net.HUB75_D" />

    {/* Pin 8 (E / GND) via 3-pin jumper JP_E */}
    <trace from="U1.IO10" to="net.HUB75_E_GPIO" />
    <trace from="JP_E.E_IO10" to="net.HUB75_E_GPIO" />
    <trace from="JP_E.P8_E" to="net.HUB75_P8" />
    <trace from="J_HUB75.P8_E" to="net.HUB75_P8" />
    <trace from="JP_E.GND" to="net.GND" />

    <trace from="U1.IO11" to="net.HUB75_CLK" />
    <trace from="J_HUB75.CLK" to="net.HUB75_CLK" />

    <trace from="U1.IO12" to="net.HUB75_LAT" />
    <trace from="J_HUB75.LAT" to="net.HUB75_LAT" />

    <trace from="U1.IO13" to="net.HUB75_OE" />
    <trace from="J_HUB75.OE" to="net.HUB75_OE" />

    <trace from="J_HUB75.GND1" to="net.GND" />
    <trace from="J_HUB75.GND2" to="net.GND" />

    {/* BME680 / BME280 I2C Breakout Header (bridged to both 0.9" & 1.0" J3 rows) */}
    <trace from="J_BME.3V3" to="net.V3_3" />
    <trace from="J_BME.GND" to="net.GND" />
    <trace from="U1.IO1_N" to="net.I2C_SDA" />
    <trace from="U1.IO1_W" to="net.I2C_SDA" />
    <trace from="J_BME.SDA" to="net.I2C_SDA" />
    <trace from="U1.IO2_N" to="net.I2C_SCL" />
    <trace from="U1.IO2_W" to="net.I2C_SCL" />
    <trace from="J_BME.SCL" to="net.I2C_SCL" />
  </board>
)
