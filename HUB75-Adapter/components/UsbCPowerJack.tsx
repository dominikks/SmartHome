import type { ConnectorProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["SHELL1"],
  pin2: ["SHELL2"],
  pin3: ["CC1", "A5"],
  pin4: ["VBUS1", "A9"],
  pin5: ["GND1", "A12"],
  pin6: ["CC2", "B5"],
  pin7: ["VBUS2", "B9"],
  pin8: ["GND2", "B12"],
} as const

/**
 * LXWCONN TCB434 (JLCPCB/LCSC C53446813)
 * 6-pin power-only, 5V/3A, right-angle through-hole USB Type-C receptacle.
 * Cable enters from -Y (bottom edge in local footprint frame).
 */
export const UsbCPowerJack = (
  props: Omit<ConnectorProps, "pinLabels" | "footprint">,
) => (
  <connector
    pinLabels={pinLabels}
    supplierPartNumbers={{ jlcpcb: ["C53446813"] }}
    manufacturerPartNumber="TCB434"
    schPinArrangement={{
      topSide: { pins: ["VBUS1", "VBUS2"], direction: "left-to-right" },
      bottomSide: {
        pins: ["GND1", "GND2", "SHELL1", "SHELL2"],
        direction: "left-to-right",
      },
      rightSide: { pins: ["CC1", "CC2"], direction: "top-to-bottom" },
    }}
    schWidth={2.0}
    schHeight={1.6}
    footprint={
      <footprint insertionDirection="from_bottom">
        <platedhole
          portHints={["pin3"]}
          pcbX="0mm"
          pcbY="-0.5mm"
          outerDiameter="0.85mm"
          holeDiameter="0.6mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin4"]}
          pcbX="0mm"
          pcbY="1.5mm"
          outerDiameter="0.85mm"
          holeDiameter="0.6mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin5"]}
          pcbX="0mm"
          pcbY="2.5mm"
          outerDiameter="0.85mm"
          holeDiameter="0.6mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin6"]}
          pcbX="0mm"
          pcbY="0.5mm"
          outerDiameter="0.85mm"
          holeDiameter="0.6mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin7"]}
          pcbX="0mm"
          pcbY="-1.5mm"
          outerDiameter="0.85mm"
          holeDiameter="0.6mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin8"]}
          pcbX="0mm"
          pcbY="-2.5mm"
          outerDiameter="0.85mm"
          holeDiameter="0.6mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin1"]}
          pcbX="-1.43mm"
          pcbY="2.1mm"
          holeWidth="0.6mm"
          holeHeight="1.7mm"
          outerWidth="1.0mm"
          outerHeight="2.2mm"
          pcbRotation="180deg"
          shape="pill"
        />
        <platedhole
          portHints={["pin2"]}
          pcbX="1.43mm"
          pcbY="2.1mm"
          holeWidth="0.6mm"
          holeHeight="1.7mm"
          outerWidth="1.0mm"
          outerHeight="2.2mm"
          pcbRotation="180deg"
          shape="pill"
        />
        <platedhole
          portHints={["pin1"]}
          pcbX="-1.43mm"
          pcbY="-2.0mm"
          holeWidth="0.6mm"
          holeHeight="1.7mm"
          outerWidth="1.0mm"
          outerHeight="2.2mm"
          pcbRotation="180deg"
          shape="pill"
        />
        <platedhole
          portHints={["pin2"]}
          pcbX="1.43mm"
          pcbY="-2.0mm"
          holeWidth="0.6mm"
          holeHeight="1.7mm"
          outerWidth="1.0mm"
          outerHeight="2.2mm"
          pcbRotation="180deg"
          shape="pill"
        />
        <silkscreenpath
          route={[
            { x: -1.8, y: 3.33 },
            { x: -1.8, y: 4.0 },
            { x: 1.8, y: 4.0 },
            { x: 1.8, y: 3.33 },
          ]}
        />
        <silkscreenpath
          route={[
            { x: -1.8, y: -3.23 },
            { x: -1.8, y: -9.65 },
            { x: 1.8, y: -9.65 },
            { x: 1.8, y: -3.23 },
          ]}
        />
        <silkscreentext
          text="5V USB-C"
          pcbX="0mm"
          pcbY="5.2mm"
          anchorAlignment="center"
          fontSize="0.9mm"
        />
        <courtyardoutline
          outline={[
            { x: -2.2, y: 4.1 },
            { x: 2.2, y: 4.1 },
            { x: 2.2, y: -9.7 },
            { x: -2.2, y: -9.7 },
            { x: -2.2, y: 4.1 },
          ]}
        />
      </footprint>
    }
    cadModel={{
      objUrl:
        "https://modelcdn.tscircuit.com/easyeda_models/assets/C53446813.obj?uuid=543b738085724a3e8f127b9b5a3670d3",
      stepUrl:
        "https://modelcdn.tscircuit.com/easyeda_models/assets/C53446813.step?uuid=543b738085724a3e8f127b9b5a3670d3",
      pcbRotationOffset: 0,
      modelOriginPosition: { x: -0.1, y: 2.15, z: -3.07 },
    }}
    {...props}
  />
)
