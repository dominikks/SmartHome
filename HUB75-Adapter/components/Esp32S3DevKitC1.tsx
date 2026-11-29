import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  // Left header J1 (fixed at x = -12.70mm)
  pin1: ["V3_3_A"],
  pin2: ["V3_3_B"],
  pin4: ["IO4"],
  pin5: ["IO5"],
  pin6: ["IO6"],
  pin7: ["IO7"],
  pin8: ["IO15"],
  pin9: ["IO16"],
  pin10: ["IO17"],
  pin11: ["IO18"],
  pin12: ["IO8"],
  pin15: ["IO9"],
  pin16: ["IO10"],
  pin17: ["IO11"],
  pin18: ["IO12"],
  pin19: ["IO13"],
  pin21: ["V5"],
  pin22: ["GND_L"],
  // Right header J3 narrow (22.86mm / 0.9" from J1 -> official ESP32-S3-DevKitC-1)
  pin23: ["GND_N1"],
  pin26: ["IO1_N"],
  pin27: ["IO2_N"],
  pin43: ["GND_N2"],
  pin44: ["GND_N3"],
  // Right header J3 wide (25.40mm / 1.0" from J1 -> YD-ESP32-S3 / wide clones)
  pin45: ["GND_W1"],
  pin46: ["IO1_W"],
  pin47: ["IO2_W"],
  pin48: ["GND_W2"],
  pin49: ["GND_W3"],
} as const

/**
 * Dual-width 44-pin (2x22) through-hole socket footprint for ESP32-S3-DevKitC-1.
 * Supports BOTH:
 *  - 22.86mm (0.9") row spacing (official Espressif ESP32-S3-DevKitC-1)
 *  - 25.40mm (1.0") row spacing (common YD-ESP32-S3 / N16R8 clones)
 *
 * Solder one 1x22 female header on the left row (J1) and one 1x22 female header
 * on whichever right row (0.9" inner or 1.0" outer) matches your specific board.
 *
 * Orientation: Wi-Fi PCB antenna at TOP (+Y), dual USB-C ports at BOTTOM (-Y).
 */
export const Esp32S3DevKitC1 = (props: ChipProps<typeof pinLabels>) => {
  const rowY = (pin1to22: number) => (10.5 - (pin1to22 - 1)) * 2.54

  const j1Connected: Record<number, string> = {
    1: "pin1",
    2: "pin2",
    4: "pin4",
    5: "pin5",
    6: "pin6",
    7: "pin7",
    8: "pin8",
    9: "pin9",
    10: "pin10",
    11: "pin11",
    12: "pin12",
    15: "pin15",
    16: "pin16",
    17: "pin17",
    18: "pin18",
    19: "pin19",
    21: "pin21",
    22: "pin22",
  }

  const j3NarrowConnected: Record<number, string> = {
    1: "pin23",
    4: "pin26",
    5: "pin27",
    21: "pin43",
    22: "pin44",
  }

  const j3WideConnected: Record<number, string> = {
    1: "pin45",
    4: "pin46",
    5: "pin47",
    21: "pin48",
    22: "pin49",
  }

  const rows = Array.from({ length: 22 }, (_, i) => i + 1)

  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={{
        V5: { requiresPower: true },
        V3_3_A: { providesPower: true },
        V3_3_B: { providesPower: true },
        GND_L: { requiresGround: true },
      }}
      schPinArrangement={{
        topSide: {
          pins: ["V5", "V3_3_A", "V3_3_B"],
          direction: "left-to-right",
        },
        leftSide: {
          pins: [
            "IO4",
            "IO5",
            "IO6",
            "IO7",
            "IO15",
            "IO16",
            "IO17",
            "IO18",
            "IO8",
            "IO9",
            "IO10",
            "IO11",
            "IO12",
            "IO13",
          ],
          direction: "top-to-bottom",
        },
        rightSide: {
          pins: ["IO1_N", "IO1_W", "IO2_N", "IO2_W"],
          direction: "top-to-bottom",
        },
        bottomSide: {
          pins: [
            "GND_L",
            "GND_N1",
            "GND_N2",
            "GND_N3",
            "GND_W1",
            "GND_W2",
            "GND_W3",
          ],
          direction: "left-to-right",
        },
      }}
      schWidth={2.11}
      schHeight={4.2}
      footprint={
        <footprint>
          {/* Left 22-pin row J1 at x = -12.70mm */}
          {rows.map((n) => {
            const y = rowY(n)
            const hint = j1Connected[n]
            return n === 1 ? (
              <platedhole
                portHints={hint ? [hint] : undefined}
                pcbX="-12.70mm"
                pcbY={`${y.toFixed(2)}mm`}
                holeDiameter="1.0mm"
                rectPadWidth="1.5mm"
                rectPadHeight="1.5mm"
                holeOffsetX={0}
                holeOffsetY={0}
                shape="circular_hole_with_rect_pad"
              />
            ) : (
              <platedhole
                portHints={hint ? [hint] : undefined}
                pcbX="-12.70mm"
                pcbY={`${y.toFixed(2)}mm`}
                holeDiameter="1.0mm"
                outerDiameter="1.5mm"
                shape="circle"
              />
            )
          })}

          {/* Right 22-pin row J3 NARROW (22.86mm spacing) at x = +10.16mm */}
          {rows.map((n) => {
            const y = rowY(n)
            const hint = j3NarrowConnected[n]
            return n === 1 ? (
              <platedhole
                portHints={hint ? [hint] : undefined}
                pcbX="10.16mm"
                pcbY={`${y.toFixed(2)}mm`}
                holeDiameter="1.0mm"
                rectPadWidth="1.5mm"
                rectPadHeight="1.5mm"
                holeOffsetX={0}
                holeOffsetY={0}
                shape="circular_hole_with_rect_pad"
              />
            ) : (
              <platedhole
                portHints={hint ? [hint] : undefined}
                pcbX="10.16mm"
                pcbY={`${y.toFixed(2)}mm`}
                holeDiameter="1.0mm"
                outerDiameter="1.5mm"
                shape="circle"
              />
            )
          })}

          {/* Right 22-pin row J3 WIDE (25.40mm spacing) at x = +12.70mm */}
          {rows.map((n) => {
            const y = rowY(n)
            const hint = j3WideConnected[n]
            return n === 1 ? (
              <platedhole
                portHints={hint ? [hint] : undefined}
                pcbX="12.70mm"
                pcbY={`${y.toFixed(2)}mm`}
                holeDiameter="1.0mm"
                rectPadWidth="1.5mm"
                rectPadHeight="1.5mm"
                holeOffsetX={0}
                holeOffsetY={0}
                shape="circular_hole_with_rect_pad"
              />
            ) : (
              <platedhole
                portHints={hint ? [hint] : undefined}
                pcbX="12.70mm"
                pcbY={`${y.toFixed(2)}mm`}
                holeDiameter="1.0mm"
                outerDiameter="1.5mm"
                shape="circle"
              />
            )
          })}

          {/* Board outline silkscreen for ESP32-S3-DevKitC-1 */}
          <silkscreenrect
            pcbX="0mm"
            pcbY="0mm"
            width="28.0mm"
            height="62.0mm"
            strokeWidth="0.15mm"
          />
          {/* Wi-Fi antenna zone marker at top */}
          <silkscreenrect
            pcbX="0mm"
            pcbY="26.0mm"
            width="18.0mm"
            height="7.0mm"
            strokeWidth="0.15mm"
          />
          <silkscreentext
            text="ANTENNA TOP"
            pcbX="0mm"
            pcbY="26.0mm"
            anchorAlignment="center"
            fontSize="1.0mm"
          />
          <silkscreentext
            text="ESP32-S3-DevKitC-1"
            pcbX="0mm"
            pcbY="3.0mm"
            anchorAlignment="center"
            fontSize="1.2mm"
          />
          <silkscreentext
            text="0.9in / 1.0in SOCKET"
            pcbX="0mm"
            pcbY="0.0mm"
            anchorAlignment="center"
            fontSize="0.9mm"
          />
          <silkscreentext
            text="USB-C END"
            pcbX="0mm"
            pcbY="-27.5mm"
            anchorAlignment="center"
            fontSize="1.0mm"
          />
          <silkscreentext
            text="3V3"
            pcbX="-10.3mm"
            pcbY="26.67mm"
            anchorAlignment="center"
            fontSize="0.8mm"
          />
          <silkscreentext
            text="5V"
            pcbX="-10.3mm"
            pcbY="-24.13mm"
            anchorAlignment="center"
            fontSize="0.8mm"
          />
          <silkscreentext
            text="GND"
            pcbX="-10.3mm"
            pcbY="-26.67mm"
            anchorAlignment="center"
            fontSize="0.8mm"
          />

          <courtyardoutline
            outline={[
              { x: -14.2, y: 31.2 },
              { x: 14.2, y: 31.2 },
              { x: 14.2, y: -31.2 },
              { x: -14.2, y: -31.2 },
              { x: -14.2, y: 31.2 },
            ]}
          />
        </footprint>
      }
      {...props}
    />
  )
}
