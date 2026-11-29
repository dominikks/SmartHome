import type { ConnectorProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["R1"],
  pin2: ["G1"],
  pin3: ["B1"],
  pin4: ["GND1"],
  pin5: ["R2"],
  pin6: ["G2"],
  pin7: ["B2"],
  pin8: ["P8_E"],
  pin9: ["A"],
  pin10: ["B"],
  pin11: ["C"],
  pin12: ["D"],
  pin13: ["CLK"],
  pin14: ["LAT"],
  pin15: ["OE"],
  pin16: ["GND2"],
} as const

/**
 * Standard top-mounted 2x8 (16-pin, 2.54mm pitch) shrouded male IDC box header
 * (DC3-2.54-16PAS, JLCPCB/LCSC C2977594) for the included 16-pin HUB75 ribbon cable.
 *
 * Orientation (pcbRotation = 0):
 * - Odd pins (1..15: R1, B1, R2, B2, A, C, CLK, OE) on bottom row (-1.27mm, notch side).
 * - Even pins (2..16: G1, GND1, G2, P8_E, B, D, LAT, GND2) on top row (+1.27mm).
 * - Matches standard 1:1 HUB75 ribbon cables plugged straight into Waveshare HUB75 IN.
 */
export const Hub75Header = (
  props: Omit<ConnectorProps, "pinLabels" | "footprint">,
) => (
  <connector
    pinLabels={pinLabels}
    supplierPartNumbers={{ jlcpcb: ["C2977594"] }}
    manufacturerPartNumber="DC3-2.54-16PAS"
    schPinArrangement={{
      leftSide: {
        pins: [
          "R1",
          "G1",
          "B1",
          "R2",
          "G2",
          "B2",
          "A",
          "B",
          "C",
          "D",
          "P8_E",
          "CLK",
          "LAT",
          "OE",
        ],
        direction: "top-to-bottom",
      },
      bottomSide: {
        pins: ["GND1", "GND2"],
        direction: "left-to-right",
      },
    }}
    schWidth={1.152}
    schHeight={3.8}
    footprint={
      <footprint insertionDirection="from_above">
        <platedhole
          portHints={["pin1"]}
          pcbX="-8.89mm"
          pcbY="-1.27mm"
          rectPadWidth="1.6mm"
          rectPadHeight="1.6mm"
          holeDiameter="1.1mm"
          holeOffsetX={0}
          holeOffsetY={0}
          shape="circular_hole_with_rect_pad"
        />
        <platedhole
          portHints={["pin2"]}
          pcbX="-8.89mm"
          pcbY="1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin3"]}
          pcbX="-6.35mm"
          pcbY="-1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin4"]}
          pcbX="-6.35mm"
          pcbY="1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin5"]}
          pcbX="-3.81mm"
          pcbY="-1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin6"]}
          pcbX="-3.81mm"
          pcbY="1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin7"]}
          pcbX="-1.27mm"
          pcbY="-1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin8"]}
          pcbX="-1.27mm"
          pcbY="1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin9"]}
          pcbX="1.27mm"
          pcbY="-1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin10"]}
          pcbX="1.27mm"
          pcbY="1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin11"]}
          pcbX="3.81mm"
          pcbY="-1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin12"]}
          pcbX="3.81mm"
          pcbY="1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin13"]}
          pcbX="6.35mm"
          pcbY="-1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin14"]}
          pcbX="6.35mm"
          pcbY="1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin15"]}
          pcbX="8.89mm"
          pcbY="-1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin16"]}
          pcbX="8.89mm"
          pcbY="1.27mm"
          outerDiameter="1.55mm"
          holeDiameter="1.1mm"
          shape="circle"
        />
        {/* Outer shroud outline (28.5mm x 9.0mm) with polarization notch on -Y */}
        <silkscreenpath
          route={[
            { x: -14.25, y: 4.5 },
            { x: 14.25, y: 4.5 },
            { x: 14.25, y: -4.5 },
            { x: 2.6, y: -4.5 },
            { x: 2.6, y: -2.3 },
            { x: -2.6, y: -2.3 },
            { x: -2.6, y: -4.5 },
            { x: -14.25, y: -4.5 },
            { x: -14.25, y: 4.5 },
          ]}
        />
        <silkscreentext
          text="HUB75 OUT"
          pcbX="0mm"
          pcbY="5.6mm"
          anchorAlignment="center"
          fontSize="0.9mm"
        />
        <silkscreentext
          text="1"
          pcbX="-11.5mm"
          pcbY="-2.2mm"
          anchorAlignment="center"
          fontSize="0.9mm"
        />
        <courtyardoutline
          outline={[
            { x: -14.3, y: 4.8 },
            { x: 14.3, y: 4.8 },
            { x: 14.3, y: -4.6 },
            { x: -14.3, y: -4.6 },
            { x: -14.3, y: 4.8 },
          ]}
        />
      </footprint>
    }
    cadModel={{
      objUrl:
        "https://modelcdn.tscircuit.com/easyeda_models/assets/C2977594.obj?uuid=20dc7cf4168b42d3ab78a2412575e9e9",
      stepUrl:
        "https://modelcdn.tscircuit.com/easyeda_models/assets/C2977594.step?uuid=20dc7cf4168b42d3ab78a2412575e9e9",
      pcbRotationOffset: 0,
      modelOriginPosition: {
        x: 11.420000500000015,
        y: 4.400012899999993,
        z: -0.20000660000000048,
      },
    }}
    {...props}
  />
)
