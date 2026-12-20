"""Parametric 15-degree triangular desk enclosure for:
  - Seengreat RGB Matrix P3.0 64x32 (192 x 96 x 15 mm, rear-mounted, flush edges)
  - Seengreat RGB Matrix Adapter Board (E) Rev 2.2 (70 x 60 mm, M2.5 mounting)
  - ESP32-S3-DevKitC-1 (44-pin, dual USB-C)

Usage with AgentCAD:
  agentcad run enclosure.py --label assembly_v1                  # Full colored assembly
  ENCLOSURE_PART=body agentcad run enclosure.py --label body_v1  # Main body (upright, support-free)
  ENCLOSURE_PART=lid  agentcad run enclosure.py --label lid_v1   # Rear lid (flat on bed, support-free)
  ENCLOSURE_PART=fit_test agentcad run enclosure.py --label fit  # 2 mm rear-hole fit-test plate

All dimensions are in millimeters (mm) and degrees.
"""

import os
from math import cos, radians, sin, sqrt

# ---------------------------------------------------------------------------
# 1. LED Matrix Panel (Seengreat RGB Matrix P3.0 64x32, P3-6432-2121-16S-D1.0)
# ---------------------------------------------------------------------------
PANEL_W = 192.0        # Width along X
PANEL_H = 96.0         # Height along 15-deg tilted front face
PANEL_D = 15.0         # Thickness of LED matrix module (for reference mockup)
TILT_DEG = 15.0        # Backward tilt angle from vertical (degrees)
TILT_RAD = radians(TILT_DEG)

# Rear brass insert coordinates measured from Seengreat's orthographic rear photo.
# Coordinates are (u, v) on the panel's back face:
#   u: distance from panel CENTER along +X (front-view right; -96..+96)
#   v: distance from panel BOTTOM edge upward along the tilted face (0..96)
# Edit these if your physical panel batch differs slightly!
PANEL_CORNER_X = 87.0      # 192/2 - 9.0 mm inset from left/right edges (174 mm pitch)
PANEL_CORNER_V_BOT = 18.0
PANEL_CORNER_V_TOP = 78.0  # 96 - 18 mm (60 mm vertical pitch)
PANEL_CENTER_BOT = (+12.0, 13.0)  # Staggered bottom-center insert
PANEL_CENTER_TOP = (-12.0, 86.0)  # Staggered top-center insert

PANEL_HOLES = [
    (-PANEL_CORNER_X, PANEL_CORNER_V_BOT),
    (+PANEL_CORNER_X, PANEL_CORNER_V_BOT),
    (-PANEL_CORNER_X, PANEL_CORNER_V_TOP),
    (+PANEL_CORNER_X, PANEL_CORNER_V_TOP),
    PANEL_CENTER_BOT,
    PANEL_CENTER_TOP,
]

# Screw clearance for LED panel rear brass inserts (M3 default; set 4.4 for M4)
PANEL_SCREW_DIA = 3.5      # Clearance diameter for M3 screws
PANEL_SLOT_EXTRA = 3.0     # Horizontal slot elongation (+/-1.5 mm) for batch tolerance

# ---------------------------------------------------------------------------
# 2. Enclosure Shell Profile (Triangular Wedge, Flush to Panel Back)
# ---------------------------------------------------------------------------
WALL = 3.0                 # Side, floor, ceiling, and rear wall thickness
FRONT_WALL = 3.0           # Front panel-mating plate thickness
TOP_FLAT = 8.0             # Flat top crest depth behind panel top edge
BASE_DEPTH = 98.0          # Total desk footprint depth (Y: 0..BASE_DEPTH)
REAR_VERT_H = 34.0         # Height of lower vertical rear port panel

# Derived outer profile vertices in Y-Z plane (Y=0 at panel back-bottom, Z=0 on desk)
P0 = (0.0, 0.0)
P1 = (PANEL_H * sin(TILT_RAD), PANEL_H * cos(TILT_RAD))  # ~(24.85, 92.73)
P2 = (P1[0] + TOP_FLAT, P1[1])                           # ~(32.85, 92.73)
P3 = (BASE_DEPTH, REAR_VERT_H)                           # (98.00, 34.00)
P4 = (BASE_DEPTH, 0.0)                                   # (98.00,  0.00)

# Sloped rear face geometry (P2 -> P3)
SLOPE_DY = P3[0] - P2[0]
SLOPE_DZ = P3[1] - P2[1]
SLOPE_LEN = sqrt(SLOPE_DY**2 + SLOPE_DZ**2)
SLOPE_TX = SLOPE_DY / SLOPE_LEN
SLOPE_TZ = SLOPE_DZ / SLOPE_LEN
SLOPE_NY = -SLOPE_TZ       # Outward normal Y (>0, back)
SLOPE_NZ = SLOPE_TX        # Outward normal Z (>0, up)

# ---------------------------------------------------------------------------
# 3. Seengreat RGB Matrix Adapter Board (E) Rev 2.2 + ESP32-S3-DevKitC-1
# ---------------------------------------------------------------------------
PCB_W = 60.0               # Short side along X
PCB_L = 70.0               # Long side along Y (USB-C / DC-044 edge at +Y)
PCB_T = 1.6                # PCB thickness

# Rev 2.2 symmetric M2.5 corner hole insets (~3.2 mm from each edge -> 53.6 x 63.6 mm)
PCB_HOLE_INSET_X = 3.2
PCB_HOLE_INSET_Y = 3.2
PCB_STANDOFF_H = 5.0       # Height above inner floor (PCB bottom at Z = WALL + 5.0)
PCB_STANDOFF_OD = 6.4      # Outer diameter of M2.5 mounting standoff
PCB_STANDOFF_ID = 2.2      # Pilot bore for self-tapping M2.5 screw (or 3.5 for insert)

# PCB placement inside enclosure:
# - Back PCB edge at Y = 93.5 mm (1.5 mm gap to inner rear wall for DC jack overhang)
# - Shift PCB_X_CENTER = +9.0 mm so adapter USB-C (at x_rel = -9.0) sits dead-center at X = 0
PCB_REAR_GAP = 1.5
PCB_Y_BACK = BASE_DEPTH - WALL - PCB_REAR_GAP            # 93.5 mm
PCB_Y_CENTER = PCB_Y_BACK - PCB_L / 2.0                  # 58.5 mm
PCB_X_CENTER = 9.0                                       # Centers 5V PWR USB-C at X = 0

PCB_Z_BOT = WALL + PCB_STANDOFF_H                        # 8.0 mm
PCB_Z_TOP = PCB_Z_BOT + PCB_T                            # 9.6 mm

# USB-C Port Cutouts on Rear Vertical Wall (Y = BASE_DEPTH)
# 1) Adapter Board USB-C (5V Power Input ONLY)
PWR_USB_X = PCB_X_CENTER - 9.0                           # 0.0 mm (dead center)
PWR_USB_Z = PCB_Z_TOP + 1.6                              # 11.2 mm
PWR_USB_CUT_W = 13.5                                     # Clears standard USB-C plug boot
PWR_USB_CUT_H = 8.0

# 2) ESP32-S3-DevKitC-1 Dual USB-C Ports (UART + Native USB for flashing/serial)
ESP_USB_X = PCB_X_CENTER - 8.0                           # +1.0 mm (stacked right above PWR)
ESP_USB_Z = PCB_Z_TOP + 14.2                             # 23.8 mm
ESP_USB_CUT_W = 28.0                                     # Generous slot for both S3 USB-C ports
ESP_USB_CUT_H = 8.5

# Rear Port Labels (debossed into outer vertical rear wall)
LABEL_DEPTH = 0.8
LABEL_FONT_SIZE = 5.6

# ---------------------------------------------------------------------------
# 4. Removable Sloped Rear Lid
# ---------------------------------------------------------------------------
LID_T = 3.0                # Lid plate thickness
LID_CLEARANCE = 0.35       # Perimeter clearance around flush recessed lid
LID_MARGIN_X = 4.0         # Side wall rim outside lid
LID_MARGIN_TOP = 3.5       # Top rim above lid along slope
LID_MARGIN_BOT = 3.5       # Bottom rim below lid along slope
LID_SHELF_U = 4.5          # Left/right lid support ledge width
LID_SHELF_V = 8.0          # Top/bottom lid support ledge width (houses M3 screws)
LID_SHELF_DEPTH = 5.0      # Solid backing thickness behind flush lid recess
LID_SCREW_DIA = 3.4        # M3 clearance hole in lid
LID_CSK_DIA = 6.4          # M3 countersunk flat-head diameter
LID_BOSS_ID = 2.7          # M3 self-tapping pilot bore in body (or 4.0 for M3 heat-set)
LID_SCREW_X = 72.0         # Horizontal screw position (15 mm clear of panel +/-87 mm holes!)


# ---------------------------------------------------------------------------
# Planes & Helpers
# ---------------------------------------------------------------------------
def get_front_plane():
    """Plane flush with the back face of the LED panel (+z outward toward panel)."""
    return Plane(
        origin=(0.0, 0.0, 0.0),
        x_dir=(1.0, 0.0, 0.0),
        z_dir=(0.0, -cos(TILT_RAD), sin(TILT_RAD)),
    )


def get_slope_plane():
    """Plane flush with outer sloped rear face (+x viewer-right from rear, +y up slope, +z out)."""
    mid_y = (P2[0] + P3[0]) / 2.0
    mid_z = (P2[1] + P3[1]) / 2.0
    return Plane(
        origin=(0.0, mid_y, mid_z),
        x_dir=(-1.0, 0.0, 0.0),
        z_dir=(0.0, SLOPE_NY, SLOPE_NZ),
    )


def get_rear_vert_plane():
    """Plane flush with outer vertical lower rear port wall (+x viewer-right from rear, +y up, +z out)."""
    return Plane(
        origin=(0.0, BASE_DEPTH, 0.0),
        x_dir=(-1.0, 0.0, 0.0),
        z_dir=(0.0, 1.0, 0.0),
    )


def lid_cutout_dims():
    """Return (width, height, center_v_offset, screw_coords) in slope_plane coordinates."""
    w = PANEL_W - 2.0 * LID_MARGIN_X
    h = SLOPE_LEN - LID_MARGIN_TOP - LID_MARGIN_BOT
    v_off = (LID_MARGIN_BOT - LID_MARGIN_TOP) / 2.0
    sy_top = v_off + h / 2.0 - LID_SHELF_V / 2.0
    sy_bot = v_off - h / 2.0 + LID_SHELF_V / 2.0
    screws = [(-LID_SCREW_X, sy_bot), (+LID_SCREW_X, sy_bot), (-LID_SCREW_X, sy_top), (+LID_SCREW_X, sy_top)]
    return w, h, v_off, screws


def _chamfered_window_pts(cx, v_bot, v_top, w, roof_h):
    """6-point support-free window polygon with 45-degree chamfered top roof."""
    hw = w / 2.0
    roof_h = min(roof_h, hw * 0.85, (v_top - v_bot) * 0.45)
    return [
        (cx - hw, v_bot),
        (cx + hw, v_bot),
        (cx + hw, v_top - roof_h),
        (cx + hw - roof_h, v_top),
        (cx - hw + roof_h, v_top),
        (cx - hw, v_top - roof_h),
    ]


# ---------------------------------------------------------------------------
# Part Builders
# ---------------------------------------------------------------------------
def build_enclosure_body():
    """Build the main triangular enclosure body (prints upright on Z=0, support-free)."""
    outer_pts = [P0, P1, P2, P3, P4]

    def front_inner_y(z):
        return (FRONT_WALL + z * sin(TILT_RAD)) / cos(TILT_RAD)

    def slope_inner_y(z, d):
        return P2[0] + (-d - SLOPE_NZ * (z - P2[1])) / SLOPE_NY

    def slope_inner_z(y, d):
        return P2[1] + (-d - SLOPE_NY * (y - P2[0])) / SLOPE_NZ

    z_floor = WALL
    z_ceil = P1[1] - WALL
    y_rear_in = BASE_DEPTH - WALL
    d_in = LID_T + LID_SHELF_DEPTH  # Solid backing behind flush lid recess for M3 lid screws

    z_back_top = slope_inner_z(y_rear_in, d_in)
    y_ceil_back = slope_inner_y(z_ceil, d_in)
    inner_pts = [
        (front_inner_y(z_floor), z_floor),
        (front_inner_y(z_ceil), z_ceil),
        (max(front_inner_y(z_ceil) + 2.0, y_ceil_back), z_ceil),
        (y_rear_in, max(z_floor + 5.0, z_back_top)),
        (y_rear_in, z_floor),
    ]

    front_pl = get_front_plane()
    slope_pl = get_slope_plane()
    rear_pl = get_rear_vert_plane()

    lid_w, lid_h, lid_v_off, lid_screws = lid_cutout_dims()
    open_w = lid_w - 2.0 * LID_SHELF_U
    open_h = lid_h - 2.0 * LID_SHELF_V

    with BuildPart() as body:
        # 1. Outer triangular-wedge prism (centered in X: -96..+96)
        with BuildSketch(Plane.YZ):
            Polygon(*outer_pts, align=None)
        extrude(amount=PANEL_W / 2.0, both=True)

        # Subtle external fillets on the two rear horizontal shoulder edges (P2 and P3)
        # Keep front panel-mating perimeter sharp so it meets the LED matrix flush.
        shoulder_edges = [
            e
            for e in body.edges()
            if abs(e.length - PANEL_W) < 1.0
            and (
                (abs(e.center().Y - P2[0]) < 0.5 and abs(e.center().Z - P2[1]) < 0.5)
                or (abs(e.center().Y - P3[0]) < 0.5 and abs(e.center().Z - P3[1]) < 0.5)
            )
        ]
        if shoulder_edges:
            fillet(shoulder_edges, radius=1.5)

        # 2. Hollow interior cavity
        with BuildSketch(Plane.YZ):
            Polygon(*inner_pts, align=None)
        extrude(amount=(PANEL_W - 2.0 * WALL) / 2.0, both=True, mode=Mode.SUBTRACT)

        # 3. Flush Sloped Rear Lid Recess
        with BuildSketch(slope_pl):
            with Locations((0.0, lid_v_off)):
                RectangleRounded(lid_w, lid_h, radius=3.0)
        extrude(amount=-LID_T, mode=Mode.SUBTRACT)

        # 4. Sloped Rear Access Opening (clean solid top/bottom shelves, zero dangling bosses!)
        with BuildSketch(slope_pl):
            with Locations((0.0, lid_v_off)):
                RectangleRounded(open_w, open_h, radius=2.5)
        extrude(amount=-(LID_T + LID_SHELF_DEPTH + 10.0), mode=Mode.SUBTRACT)

        # 5. Drill 4x M3 pilot holes directly into the solid top & bottom lid support shelves
        with BuildSketch(slope_pl.offset(-LID_T)):
            for sx, sy in lid_screws:
                with Locations((sx, sy)):
                    Circle(radius=LID_BOSS_ID / 2.0)
        extrude(amount=-(LID_SHELF_DEPTH + 1.0), mode=Mode.SUBTRACT)

        # 6. Front Panel-Mating Connector Windows (symmetric, support-free 45-deg roofs)
        with BuildSketch(front_pl):
            # Left window (HUB75 Output / routing)
            Polygon(*_chamfered_window_pts(-58.0, 26.0, 70.0, 36.0, 12.0), align=None)
            # Center window (VH4 Power + center routing)
            Polygon(*_chamfered_window_pts(0.0, 26.0, 70.0, 54.0, 16.0), align=None)
            # Right window (HUB75 Input - aligned with adapter board HUB75!)
            Polygon(*_chamfered_window_pts(+58.0, 26.0, 70.0, 36.0, 12.0), align=None)
        extrude(amount=-(FRONT_WALL + 4.0), mode=Mode.SUBTRACT)

        # 7. Front Panel Mounting Holes (6 rear brass inserts, slotted +/-1.5 mm in X)
        with BuildSketch(front_pl):
            for u, v in PANEL_HOLES:
                with Locations((u, v)):
                    SlotOverall(
                        width=PANEL_SCREW_DIA + PANEL_SLOT_EXTRA,
                        height=PANEL_SCREW_DIA,
                    )
        extrude(amount=-(FRONT_WALL + 4.0), mode=Mode.SUBTRACT)

        # 8. Internal Floor Standoffs for Seengreat Adapter Board (E) Rev 2.2 (4x M2.5)
        hx = PCB_W / 2.0 - PCB_HOLE_INSET_X
        hy = PCB_L / 2.0 - PCB_HOLE_INSET_Y
        pcb_holes = [
            (PCB_X_CENTER - hx, PCB_Y_CENTER - hy),
            (PCB_X_CENTER + hx, PCB_Y_CENTER - hy),
            (PCB_X_CENTER - hx, PCB_Y_CENTER + hy),
            (PCB_X_CENTER + hx, PCB_Y_CENTER + hy),
        ]
        with BuildSketch(Plane.XY.offset(WALL)):
            for x, y in pcb_holes:
                with Locations((x, y)):
                    Circle(radius=PCB_STANDOFF_OD / 2.0)
        extrude(amount=PCB_STANDOFF_H, mode=Mode.ADD)

        with BuildSketch(Plane.XY.offset(WALL + PCB_STANDOFF_H)):
            for x, y in pcb_holes:
                with Locations((x, y)):
                    Circle(radius=PCB_STANDOFF_ID / 2.0)
        extrude(amount=-(PCB_STANDOFF_H + 1.5), mode=Mode.SUBTRACT)

        # 9. Rear Vertical Wall USB-C Cutouts (5V Power + ESP32-S3 Flash/Data)
        with BuildSketch(rear_pl):
            with Locations((-PWR_USB_X, PWR_USB_Z)):
                RectangleRounded(PWR_USB_CUT_W, PWR_USB_CUT_H, radius=2.5)
            with Locations((-ESP_USB_X, ESP_USB_Z)):
                RectangleRounded(ESP_USB_CUT_W, ESP_USB_CUT_H, radius=2.5)
        extrude(amount=-(WALL + 3.0), mode=Mode.SUBTRACT)

        # 10. Crisp Bold Debossed Port Labels + Pointer Triangles on Rear Vertical Wall
        with BuildSketch(rear_pl):
            # Bottom port: 5V PWR (adapter board power input only)
            pwr_arrow_tip_x = -PWR_USB_X - PWR_USB_CUT_W / 2.0 - 2.5
            Polygon(
                (pwr_arrow_tip_x, PWR_USB_Z),
                (pwr_arrow_tip_x - 3.0, PWR_USB_Z + 1.8),
                (pwr_arrow_tip_x - 3.0, PWR_USB_Z - 1.8),
                align=None,
            )
            with Locations((pwr_arrow_tip_x - 5.5, PWR_USB_Z)):
                Text(
                    "5V PWR",
                    font_size=LABEL_FONT_SIZE,
                    font_style=FontStyle.BOLD,
                    align=(Align.MAX, Align.CENTER),
                )

            # Top port: ESP FLASH (ESP32-S3 dual USB-C for programming/serial)
            esp_arrow_tip_x = -ESP_USB_X - ESP_USB_CUT_W / 2.0 - 2.5
            Polygon(
                (esp_arrow_tip_x, ESP_USB_Z),
                (esp_arrow_tip_x - 3.0, ESP_USB_Z + 1.8),
                (esp_arrow_tip_x - 3.0, ESP_USB_Z - 1.8),
                align=None,
            )
            with Locations((esp_arrow_tip_x - 5.5, ESP_USB_Z)):
                Text(
                    "ESP FLASH",
                    font_size=LABEL_FONT_SIZE,
                    font_style=FontStyle.BOLD,
                    align=(Align.MAX, Align.CENTER),
                )
        extrude(amount=-LABEL_DEPTH, mode=Mode.SUBTRACT)

    return body.part


def build_rear_lid(flat_for_print=True):
    """Build removable sloped rear cover with 4 countersunk M3 holes and passive vents."""
    lid_w, lid_h, lid_v_off, lid_screws = lid_cutout_dims()
    plate_w = lid_w - 2.0 * LID_CLEARANCE
    plate_h = lid_h - 2.0 * LID_CLEARANCE

    if flat_for_print:
        base_pl = Plane.XY
        v_shift = 0.0
        extrude_dir = 1.0
        csk_pl = Plane.XY
        csk_dir = 1.0
    else:
        base_pl = get_slope_plane()
        v_shift = lid_v_off
        extrude_dir = -1.0
        csk_pl = base_pl
        csk_dir = -1.0

    with BuildPart() as lid:
        with BuildSketch(base_pl):
            with Locations((0.0, v_shift)):
                RectangleRounded(plate_w, plate_h, radius=2.7)
        extrude(amount=extrude_dir * LID_T)

        # 4x M3 clearance holes
        with BuildSketch(base_pl):
            for sx, sy in lid_screws:
                sy_local = sy - lid_v_off + v_shift
                with Locations((sx, sy_local)):
                    Circle(radius=LID_SCREW_DIA / 2.0)
        extrude(amount=extrude_dir * (LID_T + 1.0), mode=Mode.SUBTRACT)

        # 4x 90-degree countersinks for flush M3 flat-head screws
        csk_depth = (LID_CSK_DIA - LID_SCREW_DIA) / 2.0
        with BuildSketch(csk_pl):
            for sx, sy in lid_screws:
                sy_local = sy - lid_v_off + v_shift
                with Locations((sx, sy_local)):
                    Circle(radius=LID_CSK_DIA / 2.0)
        extrude(amount=csk_dir * csk_depth, taper=45.0, mode=Mode.SUBTRACT)

        # Passive cooling vent slots (3 columns x 5 centered rows)
        vent_cols = [-48.0, 0.0, +48.0]
        vent_rows = [-18.0, -9.0, 0.0, +9.0, +18.0]
        with BuildSketch(base_pl):
            for vx in vent_cols:
                for vy in vent_rows:
                    with Locations((vx, vy + v_shift)):
                        SlotOverall(width=34.0, height=3.2)
        extrude(amount=extrude_dir * (LID_T + 1.0), mode=Mode.SUBTRACT)

    return lid.part


def build_fit_test_plate():
    """Quick 2 mm flat template to verify the 6 rear panel holes before printing the full body."""
    plate_t = 2.0
    with BuildPart() as tpl:
        with BuildSketch(Plane.XY):
            Rectangle(PANEL_W, PANEL_H)
            Polygon(
                *_chamfered_window_pts(-58.0, 26.0 - PANEL_H / 2.0, 70.0 - PANEL_H / 2.0, 36.0, 12.0),
                align=None,
                mode=Mode.SUBTRACT,
            )
            Polygon(
                *_chamfered_window_pts(0.0, 26.0 - PANEL_H / 2.0, 70.0 - PANEL_H / 2.0, 54.0, 16.0),
                align=None,
                mode=Mode.SUBTRACT,
            )
            Polygon(
                *_chamfered_window_pts(+58.0, 26.0 - PANEL_H / 2.0, 70.0 - PANEL_H / 2.0, 36.0, 12.0),
                align=None,
                mode=Mode.SUBTRACT,
            )
            for u, v in PANEL_HOLES:
                with Locations((u, v - PANEL_H / 2.0)):
                    Circle(radius=PANEL_SCREW_DIA / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=plate_t)
    return tpl.part


def build_reference_hardware():
    """Simplified reference geometry for LED matrix, Adapter Board (E), and ESP32-S3."""
    front_pl = get_front_plane()
    with BuildPart() as panel:
        with BuildSketch(front_pl):
            with Locations((0.0, PANEL_H / 2.0)):
                Rectangle(PANEL_W, PANEL_H)
        extrude(amount=PANEL_D)

    with BuildPart() as electronics:
        # Adapter PCB (60 x 70 x 1.6 mm)
        with Locations((PCB_X_CENTER, PCB_Y_CENTER, PCB_Z_BOT + PCB_T / 2.0)):
            Box(PCB_W, PCB_L, PCB_T)
        # Adapter USB-C (5V PWR)
        with Locations((PWR_USB_X, PCB_Y_BACK - 2.2, PWR_USB_Z)):
            Box(9.0, 7.0, 3.3)
        # DC-044 barrel jack (covered inside)
        with Locations((PCB_X_CENTER + 16.2, PCB_Y_BACK - 4.5, PCB_Z_TOP + 5.0)):
            Box(10.3, 11.8, 10.0)
        # HUB75 header
        with Locations((PCB_X_CENTER + 23.0, PCB_Y_CENTER - 4.0, PCB_Z_TOP + 4.5)):
            Box(9.0, 28.0, 9.0)
        # Two red VH-4P power headers
        with Locations((PCB_X_CENTER + 14.5, PCB_Y_CENTER - 23.0, PCB_Z_TOP + 5.0)):
            Box(8.5, 16.0, 10.0)
        with Locations((PCB_X_CENTER + 25.0, PCB_Y_CENTER - 23.0, PCB_Z_TOP + 5.0)):
            Box(8.5, 16.0, 10.0)
        # ESP32-S3-DevKitC-1 (63 x 28 mm, mounted on ~11 mm headers)
        esp_z_pcb = PCB_Z_TOP + 11.8
        with Locations((ESP_USB_X, PCB_Y_BACK - 31.5, esp_z_pcb)):
            Box(28.0, 63.0, 1.6)
        # Dual USB-C ports on ESP32-S3
        for dx in (-6.5, +6.5):
            with Locations((ESP_USB_X + dx, PCB_Y_BACK - 2.5, ESP_USB_Z)):
                Box(9.0, 7.0, 3.3)

    return panel.part, electronics.part


# ---------------------------------------------------------------------------
# AgentCAD Entry Point
# ---------------------------------------------------------------------------
PART_MODE = os.environ.get("ENCLOSURE_PART", "assembly").strip().lower()

if PART_MODE == "body":
    show_object(build_enclosure_body(), name="enclosure_body", options={"color": "steelblue"})
elif PART_MODE == "lid":
    show_object(build_rear_lid(flat_for_print=True), name="rear_lid", options={"color": "gray"})
elif PART_MODE == "fit_test":
    show_object(build_fit_test_plate(), name="fit_test_plate", options={"color": "orange"})
else:
    show_object(build_enclosure_body(), name="enclosure_body", options={"color": "steelblue"})
    show_object(build_rear_lid(flat_for_print=False), name="rear_lid", options={"color": "silver"})
    panel_ref, elec_ref = build_reference_hardware()
    show_object(panel_ref, name="led_panel_ref", options={"color": "black"})
    show_object(elec_ref, name="adapter_esp32_ref", options={"color": "forestgreen"})
