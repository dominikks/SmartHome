# LED Matrix Triangular Desk Enclosure (AgentCAD / build123d)

Parametric 15° angled triangular desk enclosure for a **Seengreat RGB Matrix P3.0 64×32** display driven by a **Seengreat RGB Matrix Adapter Board (E)** and an **ESP32-S3-DevKitC-1**.

## Previews

| Full Assembly | Main Body (`enclosure_body.stl`) |
| --- | --- |
| ![Full Assembly](./images/assembly_preview.png) | ![Enclosure Body](./images/body_preview.png) |

| Rear Lid (`rear_lid.stl`) | Fit-Test Plate (`fit_test_plate.stl`) |
| --- | --- |
| ![Rear Lid](./images/lid_preview.png) | ![Fit-Test Plate](./images/fit_test_preview.png) |

## Hardware

| Component | Model | Key Dimensions |
| --- | --- | --- |
| LED Matrix Panel | Seengreat RGB Matrix P3.0 64×32 (`P3-6432-2121-16S-D1.0`) | `192 × 96 × 15 mm`, 6 rear brass inserts |
| Adapter Board | Seengreat RGB Matrix Adapter Board (E) Rev 2.2 | `70 × 60 mm`, 4× M2.5 mounting holes |
| Microcontroller | 44-pin `ESP32-S3-DevKitC-1` (dual USB-C) | Plugs directly into Adapter Board (E) |

> **Compatibility note**: Seengreat's Adapter Board (E) supports **44-pin `ESP32-S3-DevKitC-1`** and **38-pin `ESP32-DevKitC V4`**. Standard 30-pin NodeMCU / DOIT DevKit V1 boards are **not** pin-compatible.

## Enclosure Features

- **Flush rear mount (no front bezel)**: Mates cleanly to the `192 × 96 mm` back of the LED panel at a **15° backward tilt** for desk viewing, with 3 support-free connector clearance windows (HUB75 IN, VH4 power, HUB75 OUT).
- **Slotted panel mounting holes & alignment stub clearances**: All 6 rear brass-insert positions are slotted (`±2.0 mm` horizontally, `±0.5 mm` vertically) and paired with 2 `Ø4.6 mm` clearance holes for the panel's `2.4 mm` short-side alignment stubs, plus a quick 2 mm **`fit_test_plate.stl`** to verify exact alignment.
- **Exposed, labeled USB-C ports**: Both the adapter board's **5V power USB-C** (`5V PWR`) and the ESP32-S3's **flashing/serial USB-C** (`ESP FLASH`) exit horizontally out the rear with debossed labels and pointer triangles.
- **2-piece, 100% support-free FDM printing**:
  - `enclosure_body.stl` prints upright on its flat desk base (`Z = 0`).
  - `rear_lid.stl` prints flat on its outer face (`Z = 0`) and mounts flush into the sloped back with 4× M3 countersunk screws, giving full straight screwdriver access to all 6 panel screws during assembly.

## Printing & Slicing

All exported files live in [`exports/`](./exports/):

| File | Slice for final print? | Print orientation & notes |
| --- | --- | --- |
| `exports/enclosure_body.stl` *(or `.step`)* | **Yes** | Prints upright on its flat desk base (`Z = 0`), **no supports** |
| `exports/rear_lid.stl` *(or `.step`)* | **Yes** | Prints flat outer-face down (`Z = 0`), **no supports** |
| `exports/fit_test_plate.stl` *(or `.step`)* | Optional | Quick 2 mm flat template (~15 min) to test rear LED panel hole alignment first |
| `exports/assembly_reference.step` / `.glb` | **No** | Combined 4-part visualization only (includes mock LED screen & PCB) |

*(Modern slicers such as Bambu Studio, OrcaSlicer, and PrusaSlicer can also import `enclosure_body.step` and `rear_lid.step` directly instead of `.stl` for exact curved edges.)*

### Recommended Slicer Settings
- **Material**: PLA or PETG
- **Layer height**: `0.2 mm` (`0.4 mm` nozzle)
- **Walls / perimeters**: `3` (keeps the self-tapping screw pilot holes and debossed rear labels sturdy)
- **Infill**: `15–20%`
- **Supports**: **Off**

## Fasteners & Assembly

- **LED panel → enclosure**: 6× `M3×6–8 mm` pan/socket screws driven from inside the open back straight into the panel's 6 built-in rear brass inserts *(keep length ≤ 8 mm so screws don't bottom out against the LED PCB behind the 3 mm wall; raw hardware dimensions and margins are grouped at the top of `enclosure.py`)*
- **Adapter Board (E) → standoffs**: 4× `M2.5×6 mm` screws (self-tapping into `Ø2.2 mm` pilot bores at `62 × 53 mm` pitch, or set `PCB_STANDOFF_ID = 3.5` for M2.5 heat-set inserts)
- **Rear lid → enclosure**: 4× `M3×8 mm` countersunk (flat-head) screws (self-tapping into `Ø2.7 mm` pilot bores, or set `LID_BOSS_ID = 4.0` for M3 heat-set inserts)

## Regenerating CAD / STLs with AgentCAD

All dimensions are parametric constants at the top of [`enclosure.py`](./enclosure.py).

```bash
# Requires Python 3.10–3.12 with agentcad installed (pip install agentcad)
agentcad init --name led-matrix-enclosure

# 1. Full colored assembly (with reference LED panel & PCB/ESP32)
ENCLOSURE_PART=assembly agentcad run enclosure.py --label assembly --no-daemon

# 2. Export printable parts
ENCLOSURE_PART=body     agentcad run enclosure.py --label body     --no-daemon --no-view
ENCLOSURE_PART=lid      agentcad run enclosure.py --label lid      --no-daemon --no-view
ENCLOSURE_PART=fit_test agentcad run enclosure.py --label fit_test --no-daemon --no-view

# Convert any version's output.step to STL / GLB
agentcad export <version_dir>/output.step --format stl
```

