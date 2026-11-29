import type { DiodeProps, LedProps } from "@tscircuit/props"

/**
 * Standard 3mm through-hole LED with unambiguous pin mapping:
 *   pin1 (anode / +) = round pad at x = -1.27mm
 *   pin2 (cathode / -) = square pad at x = +1.27mm with flat silkscreen edge
 */
export const PowerLed3mm = (props: Omit<LedProps, "footprint">) => (
  <led
    footprint={
      <footprint>
        <platedhole
          portHints={["pin1", "anode", "pos"]}
          pcbX="-1.27mm"
          pcbY="0mm"
          holeDiameter="0.9mm"
          outerDiameter="1.7mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin2", "cathode", "neg"]}
          pcbX="1.27mm"
          pcbY="0mm"
          holeDiameter="0.9mm"
          rectPadWidth="1.7mm"
          rectPadHeight="1.7mm"
          holeOffsetX={0}
          holeOffsetY={0}
          shape="circular_hole_with_rect_pad"
        />
        <silkscreencircle pcbX="0mm" pcbY="0mm" radius="2.0mm" />
        {/* Flat cathode indicator on +X side */}
        <silkscreenline x1="2.2mm" y1="-1.2mm" x2="2.2mm" y2="1.2mm" strokeWidth="0.2mm" />
        <silkscreentext
          text="+"
          pcbX="-2.7mm"
          pcbY="0mm"
          anchorAlignment="center"
          fontSize="0.9mm"
        />
        <courtyardoutline
          outline={[
            { x: -2.6, y: 2.3 },
            { x: 2.6, y: 2.3 },
            { x: 2.6, y: -2.3 },
            { x: -2.6, y: -2.3 },
            { x: -2.6, y: 2.3 },
          ]}
        />
      </footprint>
    }
    {...props}
  />
)

/**
 * DO-41 axial through-hole Schottky diode (e.g. 1N5819, 40V 1A).
 *   pin1 (anode)   at x = -5.08mm
 *   pin2 (cathode) at x = +5.08mm (marked with cathode band & square pad)
 */
export const SchottkyDo41 = (props: Omit<DiodeProps, "footprint">) => (
  <diode
    variant="schottky"
    footprint={
      <footprint>
        <platedhole
          portHints={["pin1", "anode", "pos"]}
          pcbX="-5.08mm"
          pcbY="0mm"
          holeDiameter="1.0mm"
          outerDiameter="1.8mm"
          shape="circle"
        />
        <platedhole
          portHints={["pin2", "cathode", "neg"]}
          pcbX="5.08mm"
          pcbY="0mm"
          holeDiameter="1.0mm"
          rectPadWidth="1.8mm"
          rectPadHeight="1.8mm"
          holeOffsetX={0}
          holeOffsetY={0}
          shape="circular_hole_with_rect_pad"
        />
        <silkscreenrect
          pcbX="0mm"
          pcbY="0mm"
          width="5.2mm"
          height="2.6mm"
          strokeWidth="0.15mm"
        />
        {/* Cathode band near pin2 (+X) */}
        <silkscreenline x1="1.6mm" y1="-1.3mm" x2="1.6mm" y2="1.3mm" strokeWidth="0.35mm" />
        <silkscreenline x1="-4.1mm" y1="0mm" x2="-2.6mm" y2="0mm" strokeWidth="0.15mm" />
        <silkscreenline x1="2.6mm" y1="0mm" x2="4.1mm" y2="0mm" strokeWidth="0.15mm" />
        <courtyardoutline
          outline={[
            { x: -6.2, y: 1.6 },
            { x: 6.2, y: 1.6 },
            { x: 6.2, y: -1.6 },
            { x: -6.2, y: -1.6 },
            { x: -6.2, y: 1.6 },
          ]}
        />
      </footprint>
    }
    {...props}
  />
)
