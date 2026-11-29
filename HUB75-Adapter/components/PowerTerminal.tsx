import type { ConnectorProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["V5"],
  pin2: ["GND"],
} as const

/**
 * WJ500V-5.08-2P (JLCPCB/LCSC C8465)
 * 2-pin 5.08mm pitch 18A through-hole screw terminal for the panel's 5V power cable.
 * Wire entry is from +Y (top in local footprint frame).
 */
export const PowerTerminal = (
  props: Omit<ConnectorProps, "pinLabels" | "footprint">,
) => (
  <connector
    pinLabels={pinLabels}
    supplierPartNumbers={{ jlcpcb: ["C8465"] }}
    manufacturerPartNumber="WJ500V-5.08-2P"
    schPinArrangement={{
      topSide: { pins: ["V5"], direction: "left-to-right" },
      bottomSide: { pins: ["GND"], direction: "left-to-right" },
    }}
    schWidth={1.0}
    schHeight={1.2}
    footprint={
      <footprint insertionDirection="from_top">
        <platedhole
          portHints={["pin1"]}
          pcbX="-2.54mm"
          pcbY="0mm"
          rectPadWidth="2.2mm"
          rectPadHeight="2.2mm"
          holeOffsetX={0}
          holeOffsetY={0}
          holeDiameter="1.3mm"
          shape="circular_hole_with_rect_pad"
        />
        <platedhole
          portHints={["pin2"]}
          pcbX="2.54mm"
          pcbY="0mm"
          outerDiameter="2.2mm"
          holeDiameter="1.3mm"
          shape="circle"
        />
        <silkscreenrect
          pcbX="0mm"
          pcbY="0.56mm"
          width="10.16mm"
          height="10.16mm"
          strokeWidth="0.15mm"
        />
        <silkscreentext
          text="+5V"
          pcbX="-2.54mm"
          pcbY="-2.6mm"
          anchorAlignment="center"
          fontSize="0.9mm"
        />
        <silkscreentext
          text="GND"
          pcbX="2.54mm"
          pcbY="-2.6mm"
          anchorAlignment="center"
          fontSize="0.9mm"
        />
        <silkscreentext
          text="PANEL 5V"
          pcbX="0mm"
          pcbY="-5.8mm"
          anchorAlignment="center"
          fontSize="0.9mm"
        />
        <courtyardoutline
          outline={[
            { x: -5.5, y: 5.8 },
            { x: 5.5, y: 5.8 },
            { x: 5.5, y: -4.8 },
            { x: -5.5, y: -4.8 },
            { x: -5.5, y: 5.8 },
          ]}
        />
      </footprint>
    }
    cadModel={{
      objUrl:
        "https://modelcdn.tscircuit.com/easyeda_models/assets/C8465.obj?uuid=d60ef5d423934d3393dc75fa0a07b6bd",
      stepUrl:
        "https://modelcdn.tscircuit.com/easyeda_models/assets/C8465.step?uuid=d60ef5d423934d3393dc75fa0a07b6bd",
      pcbRotationOffset: 0,
      modelOriginPosition: { x: -2.54, y: 0, z: 0 },
    }}
    {...props}
  />
)
