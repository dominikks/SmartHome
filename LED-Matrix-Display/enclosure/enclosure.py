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
# 1. Measured Hardware Dimensions (raw caliper / spec values — edit here first)
# ---------------------------------------------------------------------------
# LED Matrix Panel: Seengreat RGB Matrix P3.0 64x32 (H P3-2605-6124C-16S)
PANEL_W = 192.0                 # Outer width along X (spec)
PANEL_H = 96.0                  # Outer height along tilted face (spec)
PANEL_D = 15.0                  # Module thickness (for reference assembly mockup)

# Rear M3 brass insert distances measured from panel outer edges:
PANEL_CORNER_EDGE_X = 9.0       # Corner insert center from short edge (verified on fit test)
PANEL_CORNER_EDGE_Y = 18.0      # Corner insert center from top/bottom edge (verified on fit test)
PANEL_CENTER_SHORT_EDGE_X = 83.5  # Staggered center insert from nearer short edge (measured)
PANEL_CENTER_LONG_EDGE_Y = 10.5   # Staggered center insert from top/bottom edge (measured)

# Molded plastic alignment stubs on the two short sides (180-deg symmetric, measured):
PANEL_STUB_DIA = 2.4            # Pin outer diameter (measured)
PANEL_STUB_NEAR_EDGE_Y = 31.5   # Nearest top/bottom panel edge to near edge of stub (measured)

# Seengreat RGB Matrix Adapter Board (E) Rev 2.2:
PCB_W = 60.0                    # Short side along X (spec)
PCB_L = 70.0                    # Long side along Y (spec; USB-C / DC-044 on +Y edge)
PCB_T = 1.6                     # PCB thickness (spec)
PCB_HOLE_PITCH_X = 53.0         # Center-to-center M2.5 hole pitch across 60 mm side (measured)
PCB_HOLE_PITCH_Y = 62.0         # Center-to-center M2.5 hole pitch across 70 mm side (measured)
PCB_DC_JACK_OVERHANG = 1.8      # Max protrusion of DC barrel jack past +Y PCB edge (measured < 2 mm)
PCB_USB_FROM_HEADER_EDGE = 20.5 # Adapter USB-C center from header-side (-X) PCB edge (Rev 2.2)
PCB_USB_HEIGHT_ABOVE_PCB = 1.6  # Adapter USB-C port center above top PCB surface

# ESP32-S3-DevKitC-1 plugged into Adapter Board (E) Rev 2.2:
ESP_CENTER_FROM_HEADER_EDGE = 24.2  # ESP32-S3 centerline from adapter -X edge (Rev 2.2 silkscreen)
ESP_USB_HEIGHT_ABOVE_PCB = 14.5     # ESP32-S3 USB-C port center above top of adapter PCB (measured)
ESP_DUAL_USB_PITCH = 13.0           # Center-to-center spacing between the two S3 USB-C ports

# ---------------------------------------------------------------------------
# 2. Standard Fastener & Connector Constants
# ---------------------------------------------------------------------------
M3_SHANK_DIA = 3.0              # M3 thread nominal diameter
M3_CSK_HEAD_DIA = 6.0           # ISO 10642 / DIN 7991 M3 countersunk head diameter
M3_PILOT_DIA = 2.7              # Self-tapping pilot bore in PLA/PETG (use 4.0 for heat-set insert)

M25_SHANK_DIA = 2.5             # M2.5 thread nominal diameter
M25_PILOT_DIA = 2.2             # Self-tapping pilot bore in PLA/PETG (use 3.5 for heat-set insert)

USBC_BOOT_W = 12.5              # Typical USB-C cable overmold width (generous)
USBC_BOOT_H = 7.5               # Typical USB-C cable overmold height (generous)

# ---------------------------------------------------------------------------
# 3. Enclosure Design & Clearance Margins (tune tolerances here)
# ---------------------------------------------------------------------------
# Shell profile (triangular desk wedge, flush to panel back)
TILT_DEG = 15.0                 # Backward tilt angle from vertical (degrees)
WALL = 3.0                      # Side, floor, ceiling, and rear wall thickness
FRONT_WALL = 3.0                # Front panel-mating plate thickness
TOP_FLAT = 8.0                  # Flat top crest depth behind panel top edge
BASE_DEPTH = 98.0               # Total desk footprint depth (Y: 0..BASE_DEPTH)
REAR_VERT_H = 34.0              # Height of lower vertical rear port panel

# LED panel mounting, alignment & front connector cutout margins:
PANEL_BODY_SCREW_MARGIN = 1.0   # +1.0 mm over M3 shank -> 4.0 mm slot height (+/-0.5 mm vertical play)
PANEL_FIT_TEST_SCREW_MARGIN = 0.6  # Snugger 3.6 mm round gauge hole on fit-test plate
PANEL_SLOT_EXTRA_X = 3.0        # Extra horizontal slot length on body (+/-2.0 mm horizontal play)
PANEL_STUB_MARGIN = 2.2         # +2.2 mm over 2.4 mm stub -> 4.6 mm hole (+/-1.1 mm radial play)
FRONT_WINDOW_EDGE_MARGIN = 6.0  # Distance from corner/stub column (+/-87 mm) -> +/-81 mm (+5 mm/side wider)
FRONT_WINDOW_V_BOT = 23.0       # Bottom edge of front cutout (3 mm above corner slots, 10.5 mm above inner slot)
FRONT_WINDOW_V_TOP = 73.0       # Top edge of front cutout (3 mm below corner slots, 10.5 mm below inner slot)
FRONT_WINDOW_CORNER_R = 3.0     # Corner fillet radius of single rectangular front opening
PANEL_SCREWDRIVER_SHAFT_DIA = 7.0  # Screwdriver shaft diameter for straight 15-deg bottom panel screw access
FLOOR_SLOT_WIDTH = 8.4          # Width of hidden bottom-base screwdriver slots (leaves 1.8 mm inside side wall)
FLOOR_SLOT_EXTRA_Y = 4.0        # Extra length (+2 mm each end) beyond exact 15-deg shaft piercing span

# Internal PCB standoff & port cutout margins:
PCB_STANDOFF_H = 5.0            # Height above inner floor (PCB bottom at Z = WALL + 5.0)
PCB_STANDOFF_OD = 7.0           # Sturdy outer diameter of M2.5 floor standoffs
PCB_STANDOFF_ID = M25_PILOT_DIA
PCB_SCREWDRIVER_HOLE_DIA = 8.0  # Vertical screwdriver & screw drop-in hole above the 2 rear PCB standoffs
PCB_REAR_CLEARANCE = 0.7        # Extra safety gap behind DC barrel jack overhang -> 2.5 mm rear gap
PWR_USB_MARGIN_X = 3.5          # Extra cutout width beyond USB-C cable boot (+/-1.75 mm)
PWR_USB_MARGIN_Z = 2.5          # Extra cutout height beyond USB-C cable boot (+/-1.25 mm)
ESP_USB_MARGIN_X = 6.5          # Extra cutout width beyond dual USB-C boots (+/-3.25 mm)
ESP_USB_MARGIN_Z = 3.0          # Extra cutout height beyond USB-C cable boot (+/-1.5 mm)

# Rear port labels (debossed into outer vertical rear wall)
LABEL_DEPTH = 0.8
LABEL_FONT_SIZE = 5.6

# Removable sloped rear lid
LID_T = 3.0                     # Lid plate thickness
LID_CLEARANCE = 0.40            # Perimeter clearance per side around flush recessed lid
LID_MARGIN_X = 4.0              # Side wall rim outside lid
LID_MARGIN_TOP = 3.5            # Top rim above lid along slope
LID_MARGIN_BOT = 3.5            # Bottom rim below lid along slope
LID_SHELF_U = 4.5               # Left/right lid support ledge width
LID_SHELF_V = 8.0               # Top/bottom lid support ledge width (houses M3 screws)
LID_SHELF_DEPTH = 5.0           # Solid backing thickness behind flush lid recess
LID_SCREW_MARGIN = 0.6          # +0.6 mm over M3 shank -> 3.6 mm clearance hole in lid
LID_CSK_MARGIN = 0.4            # +0.4 mm over M3 csk head -> 6.4 mm countersink diameter
LID_BOSS_ID = M3_PILOT_DIA
LID_SCREW_X = 72.0              # Horizontal screw position (15 mm clear of panel +/-87 mm holes)

# ---------------------------------------------------------------------------
# 4. Derived Geometry & Coordinates (computed automatically from Sections 1-3)
# ---------------------------------------------------------------------------
TILT_RAD = radians(TILT_DEG)

# Panel rear coordinates (u, v):
#   u: distance from panel CENTER along +X (front-view right / back-view left; -96..+96)
#   v: distance from panel BOTTOM edge upward along the tilted face (0..96)
PANEL_CORNER_X = PANEL_W / 2.0 - PANEL_CORNER_EDGE_X             # 87.0 mm
PANEL_CORNER_V_BOT = PANEL_CORNER_EDGE_Y                         # 18.0 mm
PANEL_CORNER_V_TOP = PANEL_H - PANEL_CORNER_EDGE_Y               # 78.0 mm
PANEL_CENTER_OFFSET_X = PANEL_W / 2.0 - PANEL_CENTER_SHORT_EDGE_X  # 12.5 mm
PANEL_CENTER_BOT = (+PANEL_CENTER_OFFSET_X, PANEL_CENTER_LONG_EDGE_Y)
PANEL_CENTER_TOP = (-PANEL_CENTER_OFFSET_X, PANEL_H - PANEL_CENTER_LONG_EDGE_Y)

PANEL_HOLES = [
    (-PANEL_CORNER_X, PANEL_CORNER_V_BOT),
    (+PANEL_CORNER_X, PANEL_CORNER_V_BOT),
    (-PANEL_CORNER_X, PANEL_CORNER_V_TOP),
    (+PANEL_CORNER_X, PANEL_CORNER_V_TOP),
    PANEL_CENTER_BOT,
    PANEL_CENTER_TOP,
]

PANEL_STUB_CENTER_V = PANEL_STUB_NEAR_EDGE_Y + PANEL_STUB_DIA / 2.0  # 32.7 mm
PANEL_STUBS = [
    (+PANEL_CORNER_X, PANEL_H - PANEL_STUB_CENTER_V),  # HUB75 IN side (near top)
    (-PANEL_CORNER_X, PANEL_STUB_CENTER_V),            # HUB75 OUT side (near bottom)
]

PANEL_BODY_HOLE_DIA = M3_SHANK_DIA + PANEL_BODY_SCREW_MARGIN         # 4.0 mm
PANEL_FIT_TEST_HOLE_DIA = M3_SHANK_DIA + PANEL_FIT_TEST_SCREW_MARGIN # 3.6 mm
PANEL_STUB_HOLE_DIA = PANEL_STUB_DIA + PANEL_STUB_MARGIN             # 4.6 mm

FRONT_WINDOW_W = 2.0 * (PANEL_CORNER_X - FRONT_WINDOW_EDGE_MARGIN)   # 162.0 mm (+/-81.0 mm)
FRONT_WINDOW_H = FRONT_WINDOW_V_TOP - FRONT_WINDOW_V_BOT             # 50.0 mm
FRONT_WINDOW_V_CENTER = (FRONT_WINDOW_V_BOT + FRONT_WINDOW_V_TOP) / 2.0  # 48.0 mm

# Outer profile vertices in Y-Z plane (Y=0 at panel back-bottom, Z=0 on desk)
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

# Adapter PCB placement (centers 5V PWR USB-C dead-center at X = 0):
PCB_REAR_GAP = PCB_DC_JACK_OVERHANG + PCB_REAR_CLEARANCE             # 2.5 mm
PCB_Y_BACK = BASE_DEPTH - WALL - PCB_REAR_GAP                        # 92.5 mm
PCB_Y_CENTER = PCB_Y_BACK - PCB_L / 2.0                              # 57.5 mm
PCB_USB_X_REL = PCB_USB_FROM_HEADER_EDGE - PCB_W / 2.0               # -9.5 mm
ESP_USB_X_REL = ESP_CENTER_FROM_HEADER_EDGE - PCB_W / 2.0            # -5.8 mm
PCB_X_CENTER = -PCB_USB_X_REL                                        # +9.5 mm

PCB_Z_BOT = WALL + PCB_STANDOFF_H                                    # 8.0 mm
PCB_Z_TOP = PCB_Z_BOT + PCB_T                                        # 9.6 mm

# Rear USB-C port cutout centers & generous dimensions:
PWR_USB_X = PCB_X_CENTER + PCB_USB_X_REL                             # 0.0 mm
PWR_USB_Z = PCB_Z_TOP + PCB_USB_HEIGHT_ABOVE_PCB                     # 11.2 mm
PWR_USB_CUT_W = USBC_BOOT_W + PWR_USB_MARGIN_X                       # 16.0 mm
PWR_USB_CUT_H = USBC_BOOT_H + PWR_USB_MARGIN_Z                       # 10.0 mm

ESP_USB_X = PCB_X_CENTER + ESP_USB_X_REL                             # +3.7 mm
ESP_USB_Z = PCB_Z_TOP + ESP_USB_HEIGHT_ABOVE_PCB                     # 24.1 mm
ESP_USB_CUT_W = (ESP_DUAL_USB_PITCH + USBC_BOOT_W) + ESP_USB_MARGIN_X  # 32.0 mm
ESP_USB_CUT_H = USBC_BOOT_H + ESP_USB_MARGIN_Z                       # 10.5 mm

LID_SCREW_DIA = M3_SHANK_DIA + LID_SCREW_MARGIN                      # 3.6 mm
LID_CSK_DIA = M3_CSK_HEAD_DIA + LID_CSK_MARGIN                       # 6.4 mm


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

        # 6. Single Wide Rectangular Front Connector & Assembly Cutout (HUB75 IN, VH4, HUB75 OUT)
        with BuildSketch(front_pl):
            with Locations((0.0, FRONT_WINDOW_V_CENTER)):
                RectangleRounded(FRONT_WINDOW_W, FRONT_WINDOW_H, radius=FRONT_WINDOW_CORNER_R)
        extrude(amount=-(FRONT_WALL + 4.0), mode=Mode.SUBTRACT)

        # 7. Front Panel Mounting Holes (6 rear brass inserts, slotted +/-2.0 mm in X, +/-0.5 mm in Y)
        #    plus 2 generous clearance through-holes for the short-side alignment stubs
        with BuildSketch(front_pl):
            for u, v in PANEL_HOLES:
                with Locations((u, v)):
                    SlotOverall(
                        width=PANEL_BODY_HOLE_DIA + PANEL_SLOT_EXTRA_X,
                        height=PANEL_BODY_HOLE_DIA,
                    )
            for u, v in PANEL_STUBS:
                with Locations((u, v)):
                    Circle(radius=PANEL_STUB_HOLE_DIA / 2.0)
        extrude(amount=-(FRONT_WALL + 4.0), mode=Mode.SUBTRACT)

        # 8. Internal Floor Standoffs for Seengreat Adapter Board (E) Rev 2.2 (4x M2.5)
        hx = PCB_HOLE_PITCH_X / 2.0
        hy = PCB_HOLE_PITCH_Y / 2.0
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

        # 8b. Vertical Screwdriver Access Holes through bottom lid shelf above the 2 rear PCB standoffs
        #     (hidden completely under rear_lid.stl when closed!)
        rear_pcb_holes = [
            (PCB_X_CENTER - hx, PCB_Y_CENTER + hy),
            (PCB_X_CENTER + hx, PCB_Y_CENTER + hy),
        ]
        with BuildSketch(Plane.XY.offset(PCB_Z_TOP + 8.0)):
            for x, y in rear_pcb_holes:
                with Locations((x, y)):
                    Circle(radius=PCB_SCREWDRIVER_HOLE_DIA / 2.0)
        extrude(amount=45.0, mode=Mode.SUBTRACT)

        # 8c. Hidden Bottom-Base Screwdriver Slots for the 3 bottom LED panel screws
        #     Derived from the 15-deg screw axis so a straight Ø7 mm shaft reaches every bottom screw!
        bottom_panel_holes = [
            (-PANEL_CORNER_X, PANEL_CORNER_V_BOT),
            (+PANEL_CORNER_X, PANEL_CORNER_V_BOT),
            PANEL_CENTER_BOT,
        ]
        dz_half = (PANEL_SCREWDRIVER_SHAFT_DIA / 2.0) / cos(TILT_RAD)
        y_floor_min = front_inner_y(WALL) + 3.0
        y_floor_max = BASE_DEPTH - WALL - 3.0
        with BuildSketch(Plane.XY):
            for u, v in bottom_panel_holes:
                y0 = v * sin(TILT_RAD) + FRONT_WALL * cos(TILT_RAD)
                z0 = v * cos(TILT_RAD) - FRONT_WALL * sin(TILT_RAD)
                y_enter = y0 + ((z0 - WALL - dz_half) / sin(TILT_RAD)) * cos(TILT_RAD) - FLOOR_SLOT_EXTRA_Y / 2.0
                y_exit = y0 + ((z0 + dz_half) / sin(TILT_RAD)) * cos(TILT_RAD) + FLOOR_SLOT_EXTRA_Y / 2.0
                y_start = max(y_floor_min, y_enter)
                y_end = min(y_floor_max, y_exit)
                with Locations((u, (y_start + y_end) / 2.0)):
                    RectangleRounded(
                        FLOOR_SLOT_WIDTH,
                        y_end - y_start,
                        radius=FLOOR_SLOT_WIDTH / 2.0 - 0.1,
                    )
        extrude(amount=WALL + 1.0, mode=Mode.SUBTRACT)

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
            with Locations((0.0, FRONT_WINDOW_V_CENTER - PANEL_H / 2.0)):
                RectangleRounded(
                    FRONT_WINDOW_W,
                    FRONT_WINDOW_H,
                    radius=FRONT_WINDOW_CORNER_R,
                    mode=Mode.SUBTRACT,
                )
            for u, v in PANEL_HOLES:
                with Locations((u, v - PANEL_H / 2.0)):
                    Circle(radius=PANEL_FIT_TEST_HOLE_DIA / 2.0, mode=Mode.SUBTRACT)
            for u, v in PANEL_STUBS:
                with Locations((u, v - PANEL_H / 2.0)):
                    Circle(radius=PANEL_STUB_HOLE_DIA / 2.0, mode=Mode.SUBTRACT)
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
        with Locations((PWR_USB_X, PCB_Y_BACK - 1.7, PWR_USB_Z)):
            Box(9.0, 7.0, 3.3)
        # DC-044 barrel jack (covered inside)
        with Locations((PCB_X_CENTER + 16.2, PCB_Y_BACK + PCB_DC_JACK_OVERHANG - 5.9, PCB_Z_TOP + 5.0)):
            Box(10.3, 11.8, 10.0)
        # HUB75 header
        with Locations((PCB_X_CENTER + 23.0, PCB_Y_CENTER - 4.0, PCB_Z_TOP + 4.5)):
            Box(9.0, 28.0, 9.0)
        # Two red VH-4P power headers
        with Locations((PCB_X_CENTER + 14.5, PCB_Y_CENTER - 23.0, PCB_Z_TOP + 5.0)):
            Box(8.5, 16.0, 10.0)
        with Locations((PCB_X_CENTER + 25.0, PCB_Y_CENTER - 23.0, PCB_Z_TOP + 5.0)):
            Box(8.5, 16.0, 10.0)
        # ESP32-S3-DevKitC-1 (63 x 28 mm, mounted on headers)
        esp_z_pcb = ESP_USB_Z - 2.4
        with Locations((ESP_USB_X, PCB_Y_BACK - 31.5, esp_z_pcb)):
            Box(28.0, 63.0, 1.6)
        # Dual USB-C ports on ESP32-S3
        for dx in (-ESP_DUAL_USB_PITCH / 2.0, +ESP_DUAL_USB_PITCH / 2.0):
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
