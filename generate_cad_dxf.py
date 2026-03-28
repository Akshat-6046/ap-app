"""
Generate DXF (CAD) floor plan files for all floors of the 30x40 East-facing home.
Uses ezdxf to produce industry-standard DXF files openable in AutoCAD, LibreCAD, etc.
Units: feet. Scale: 1 unit = 1 foot.
"""

import ezdxf
from ezdxf.enums import TextEntityAlignment
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "floor_plans")
os.makedirs(OUTPUT_DIR, exist_ok=True)

PLOT_W, PLOT_D = 40, 30
BUILD_W, BUILD_D = 25, 24
BX, BY = 5, 3  # building SW corner in plot coords
WALL_THICK = 0.75  # 9-inch walls in feet

LAYER_DEFS = {
    "PLOT":       {"color": 8},      # gray
    "WALLS":      {"color": 7},      # white/black
    "WALLS_INT":  {"color": 251},    # light gray
    "ROOMS":      {"color": 3},      # green
    "DIMS":       {"color": 1},      # red
    "WINDOWS":    {"color": 5},      # blue
    "DOORS":      {"color": 30},     # orange
    "TEXT":       {"color": 7},      # white/black
    "FURNITURE":  {"color": 8},      # gray
    "HATCH":      {"color": 252},    # light
    "STAIRCASE":  {"color": 4},      # cyan
    "PARKING":    {"color": 8},
    "GRID":       {"color": 9},      # lighter
    "SETBACK":    {"color": 9},
}


def _setup_doc(title):
    doc = ezdxf.new('R2010')
    doc.header['$INSUNITS'] = 2  # feet
    msp = doc.modelspace()

    for name, props in LAYER_DEFS.items():
        doc.layers.add(name, color=props["color"])

    # Title block text
    msp.add_text(title, dxfattribs={
        'layer': 'TEXT', 'height': 1.5, 'style': 'Standard',
    }).set_placement((0, PLOT_D + 4))

    msp.add_text("30ft x 40ft East-Facing Plot | Scale: 1 unit = 1 foot", dxfattribs={
        'layer': 'TEXT', 'height': 0.6, 'style': 'Standard',
    }).set_placement((0, PLOT_D + 2.5))

    return doc, msp


def _draw_plot(msp):
    msp.add_lwpolyline(
        [(0, 0), (PLOT_W, 0), (PLOT_W, PLOT_D), (0, PLOT_D), (0, 0)],
        dxfattribs={'layer': 'PLOT', 'linetype': 'DASHED'}
    )
    msp.add_text("ROAD (EAST)", dxfattribs={
        'layer': 'TEXT', 'height': 0.8,
    }).set_placement((PLOT_W + 1, PLOT_D / 2))

    msp.add_text("NORTH", dxfattribs={
        'layer': 'TEXT', 'height': 0.8,
    }).set_placement((PLOT_W / 2, PLOT_D + 1), align=TextEntityAlignment.CENTER)

    msp.add_text("SOUTH", dxfattribs={
        'layer': 'TEXT', 'height': 0.8,
    }).set_placement((PLOT_W / 2, -1.5), align=TextEntityAlignment.CENTER)

    msp.add_text("WEST", dxfattribs={
        'layer': 'TEXT', 'height': 0.8,
    }).set_placement((-2, PLOT_D / 2))


def _draw_building_outline(msp):
    points = [
        (BX, BY), (BX + BUILD_W, BY),
        (BX + BUILD_W, BY + BUILD_D),
        (BX, BY + BUILD_D), (BX, BY)
    ]
    msp.add_lwpolyline(points, dxfattribs={'layer': 'WALLS', 'lineweight': 50})


def _draw_column_grid(msp):
    grid_x = [0, 8, 16, 25]
    grid_y = [0, 10, 24]
    col_id = 1
    for gy in grid_y:
        for gx in grid_x:
            px, py = BX + gx, BY + gy
            cs = 0.375  # half of 9"
            msp.add_lwpolyline(
                [(px - cs, py - cs), (px + cs, py - cs), (px + cs, py + cs),
                 (px - cs, py + cs), (px - cs, py - cs)],
                dxfattribs={'layer': 'GRID'}
            )
            msp.add_text(f"C{col_id}", dxfattribs={
                'layer': 'GRID', 'height': 0.3,
            }).set_placement((px + 0.5, py + 0.5))
            col_id += 1

    for gx in grid_x:
        msp.add_line((BX + gx, BY - 1), (BX + gx, BY + BUILD_D + 1),
                     dxfattribs={'layer': 'GRID', 'linetype': 'CENTER'})
    for gy in grid_y:
        msp.add_line((BX - 1, BY + gy), (BX + BUILD_W + 1, BY + gy),
                     dxfattribs={'layer': 'GRID', 'linetype': 'CENTER'})


def _add_room_label(msp, cx, cy, name, dims=""):
    msp.add_text(name, dxfattribs={
        'layer': 'ROOMS', 'height': 0.5,
    }).set_placement((cx, cy + 0.3), align=TextEntityAlignment.CENTER)
    if dims:
        msp.add_text(dims, dxfattribs={
            'layer': 'ROOMS', 'height': 0.35,
        }).set_placement((cx, cy - 0.4), align=TextEntityAlignment.CENTER)


def _draw_wall(msp, x1, y1, x2, y2, layer='WALLS'):
    msp.add_line((x1, y1), (x2, y2), dxfattribs={'layer': layer, 'lineweight': 35})


def _draw_window(msp, x1, y1, x2, y2, width=0.3):
    """Draw a window symbol: line with small perpendicular ticks at ends."""
    msp.add_line((x1, y1), (x2, y2), dxfattribs={'layer': 'WINDOWS', 'lineweight': 25})
    # Glazing lines
    dx, dy = x2 - x1, y2 - y1
    if abs(dx) > abs(dy):  # horizontal
        for frac in [0.25, 0.5, 0.75]:
            wx = x1 + frac * dx
            msp.add_line((wx, y1 - width), (wx, y1 + width),
                         dxfattribs={'layer': 'WINDOWS'})
    else:  # vertical
        for frac in [0.25, 0.5, 0.75]:
            wy = y1 + frac * dy
            msp.add_line((x1 - width, wy), (x1 + width, wy),
                         dxfattribs={'layer': 'WINDOWS'})


def _draw_door(msp, x, y, swing_dir='right', size=2.5):
    """Draw a door with arc. swing_dir: 'right','left','up','down'."""
    import math
    n_pts = 20
    if swing_dir == 'right':
        pts = [(x + size * math.cos(math.radians(a)),
                y + size * math.sin(math.radians(a)))
               for a in range(0, 91, 90 // n_pts)]
        msp.add_line((x, y), (x + size, y), dxfattribs={'layer': 'DOORS'})
        msp.add_line((x, y), (x, y + size), dxfattribs={'layer': 'DOORS'})
    elif swing_dir == 'left':
        pts = [(x + size * math.cos(math.radians(a)),
                y + size * math.sin(math.radians(a)))
               for a in range(90, 181, 90 // n_pts)]
        msp.add_line((x, y), (x - size, y), dxfattribs={'layer': 'DOORS'})
        msp.add_line((x, y), (x, y + size), dxfattribs={'layer': 'DOORS'})
    elif swing_dir == 'up':
        pts = [(x + size * math.cos(math.radians(a)),
                y + size * math.sin(math.radians(a)))
               for a in range(0, 91, 90 // n_pts)]
        msp.add_line((x, y), (x + size, y), dxfattribs={'layer': 'DOORS'})
        msp.add_line((x, y), (x, y + size), dxfattribs={'layer': 'DOORS'})
    elif swing_dir == 'down':
        pts = [(x + size * math.cos(math.radians(a)),
                y - size * math.sin(math.radians(a)))
               for a in range(0, 91, 90 // n_pts)]
        msp.add_line((x, y), (x + size, y), dxfattribs={'layer': 'DOORS'})
        msp.add_line((x, y), (x, y - size), dxfattribs={'layer': 'DOORS'})

    msp.add_lwpolyline(pts, dxfattribs={'layer': 'DOORS'})


def _draw_staircase(msp, x, y, w, h, n_treads=9):
    """Draw staircase with tread lines and direction arrow."""
    msp.add_lwpolyline(
        [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)],
        dxfattribs={'layer': 'STAIRCASE', 'lineweight': 25}
    )
    # Treads (U-turn: first flight bottom half, second flight top half)
    half_h = h / 2
    for i in range(n_treads + 1):
        ty = y + i * half_h / n_treads
        msp.add_line((x, ty), (x + w / 2, ty), dxfattribs={'layer': 'STAIRCASE'})
    for i in range(n_treads + 1):
        ty = y + half_h + i * half_h / n_treads
        msp.add_line((x + w / 2, ty), (x + w, ty), dxfattribs={'layer': 'STAIRCASE'})
    # Mid-landing line
    msp.add_line((x, y + half_h), (x + w, y + half_h),
                 dxfattribs={'layer': 'STAIRCASE', 'lineweight': 18})
    # Arrow UP
    msp.add_text("UP", dxfattribs={
        'layer': 'STAIRCASE', 'height': 0.4,
    }).set_placement((x + w / 4, y + 0.5), align=TextEntityAlignment.CENTER)


def _add_dim(msp, x1, y1, x2, y2, offset=1.5):
    """Add an aligned dimension."""
    dim = msp.add_aligned_dim(
        p1=(x1, y1), p2=(x2, y2), distance=offset,
        dxfattribs={'layer': 'DIMS'}
    )
    dim.render()


def _draw_room_rect(msp, x, y, w, h, layer='WALLS_INT'):
    msp.add_lwpolyline(
        [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)],
        dxfattribs={'layer': layer, 'lineweight': 25}
    )


# ── GROUND FLOOR ──

def generate_ground_floor():
    doc, msp = _setup_doc("GROUND FLOOR PLAN - Public & Service Zone (600 sq ft)")
    _draw_plot(msp)
    _draw_building_outline(msp)
    _draw_column_grid(msp)

    ox, oy = BX, BY  # building origin

    # Living Room: (0,10)→(20,24)
    _draw_room_rect(msp, ox, oy + 10, 20, 14)
    _add_room_label(msp, ox + 10, oy + 17, "LIVING ROOM", "14ft x 20ft = 280 sq ft")

    # Entry Foyer: (20,16)→(25,24)
    _draw_room_rect(msp, ox + 20, oy + 16, 5, 8)
    _add_room_label(msp, ox + 22.5, oy + 20, "ENTRY FOYER", "5ft x 8ft")

    # Kitchen: (16,0)→(25,10)
    _draw_room_rect(msp, ox + 16, oy, 9, 10)
    _add_room_label(msp, ox + 20.5, oy + 5, "KITCHEN + UTILITY", "9ft x 10ft = 90 sq ft")
    # L-shaped counter
    msp.add_lwpolyline([
        (ox + 16.5, oy + 0.5), (ox + 16.5, oy + 9.5),
        (ox + 17, oy + 9.5), (ox + 17, oy + 0.5)
    ], dxfattribs={'layer': 'FURNITURE'})
    msp.add_lwpolyline([
        (ox + 16.5, oy + 0.5), (ox + 24.5, oy + 0.5),
        (ox + 24.5, oy + 1), (ox + 16.5, oy + 1)
    ], dxfattribs={'layer': 'FURNITURE'})

    # Staircase: (0,0)→(7,9)
    _draw_staircase(msp, ox, oy, 7, 9)
    _add_room_label(msp, ox + 3.5, oy + 7.5, "STAIRCASE [SW]", "7ft x 9ft")

    # WC: (7,0)→(12,4)
    _draw_room_rect(msp, ox + 7, oy, 5, 4)
    _add_room_label(msp, ox + 9.5, oy + 2, "WC / WASH", "5ft x 4ft")

    # Passage areas
    _draw_room_rect(msp, ox + 12, oy, 4, 10, 'WALLS_INT')
    _add_room_label(msp, ox + 14, oy + 7, "PASSAGE", "")

    # Dining table indicator
    msp.add_lwpolyline([
        (ox + 15, oy + 11), (ox + 19, oy + 11),
        (ox + 19, oy + 14), (ox + 15, oy + 14), (ox + 15, oy + 11)
    ], dxfattribs={'layer': 'FURNITURE', 'linetype': 'DASHED'})
    msp.add_text("DINING", dxfattribs={
        'layer': 'FURNITURE', 'height': 0.3,
    }).set_placement((ox + 17, oy + 12.5), align=TextEntityAlignment.CENTER)

    # Windows
    _draw_window(msp, ox + 3, oy + BUILD_D, ox + 7, oy + BUILD_D)   # N wall
    _draw_window(msp, ox + 10, oy + BUILD_D, ox + 14, oy + BUILD_D) # N wall
    _draw_window(msp, ox, oy + 15, ox, oy + 19)                      # W wall
    _draw_window(msp, ox + 18.5, oy, ox + 21.5, oy)                  # S wall (kitchen)
    _draw_window(msp, ox + 8.5, oy, ox + 10, oy)                     # S wall (WC)

    # Doors
    _draw_door(msp, ox + BUILD_W, oy + 19, 'left', 3)  # Main door
    msp.add_text("MAIN DOOR", dxfattribs={
        'layer': 'DOORS', 'height': 0.35,
    }).set_placement((ox + BUILD_W + 0.3, oy + 20))
    _draw_door(msp, ox + 16, oy + 4, 'left', 2.5)     # Kitchen door
    _draw_door(msp, ox + 12, oy + 1, 'left', 2)        # WC door

    # Parking in setback
    msp.add_lwpolyline([
        (ox + BUILD_W + 1, oy + 1),
        (ox + BUILD_W + 7, oy + 1),
        (ox + BUILD_W + 7, oy + 13),
        (ox + BUILD_W + 1, oy + 13),
        (ox + BUILD_W + 1, oy + 1)
    ], dxfattribs={'layer': 'PARKING', 'linetype': 'DASHED'})
    msp.add_text("CAR PARKING", dxfattribs={
        'layer': 'PARKING', 'height': 0.4,
    }).set_placement((ox + BUILD_W + 4, oy + 7), align=TextEntityAlignment.CENTER)

    msp.add_lwpolyline([
        (ox + BUILD_W + 1, oy + 14),
        (ox + BUILD_W + 7, oy + 14),
        (ox + BUILD_W + 7, oy + 19),
        (ox + BUILD_W + 1, oy + 19),
        (ox + BUILD_W + 1, oy + 14)
    ], dxfattribs={'layer': 'PARKING', 'linetype': 'DASHED'})
    msp.add_text("BIKES (3)", dxfattribs={
        'layer': 'PARKING', 'height': 0.35,
    }).set_placement((ox + BUILD_W + 4, oy + 16.5), align=TextEntityAlignment.CENTER)

    # Dimensions
    _add_dim(msp, ox, oy, ox + BUILD_W, oy, -2)         # overall width
    _add_dim(msp, ox, oy, ox, oy + BUILD_D, -2)          # overall height
    _add_dim(msp, ox, oy + 10, ox + 20, oy + 10, 0.8)   # living room width
    _add_dim(msp, ox + 20, oy + 10, ox + 20, oy + 24, 0.8)  # living room height
    _add_dim(msp, ox + 16, oy, ox + 25, oy, -1)          # kitchen width
    _add_dim(msp, ox, oy, ox + 7, oy, -1)                # staircase width

    path = os.path.join(OUTPUT_DIR, "01_ground_floor.dxf")
    doc.saveas(path)
    print(f"  [OK] {path}")


# ── FIRST FLOOR ──

def generate_first_floor():
    doc, msp = _setup_doc("FIRST FLOOR PLAN - Semi-Private Zone (600 sq ft)")
    _draw_plot(msp)
    _draw_building_outline(msp)
    _draw_column_grid(msp)

    ox, oy = BX, BY

    # Master Bedroom: (0,10)→(14,24)
    _draw_room_rect(msp, ox, oy + 10, 14, 14)
    _add_room_label(msp, ox + 7, oy + 17, "MASTER BEDROOM", "14ft x 14ft = 196 sq ft")

    # Master Bathroom: (8,2)→(14,10)
    _draw_room_rect(msp, ox + 8, oy + 2, 6, 8)
    _add_room_label(msp, ox + 11, oy + 6, "MASTER BATH", "6ft x 8ft = 48 sq ft")

    # Daughter's Bedroom: (14,12)→(25,24)
    _draw_room_rect(msp, ox + 14, oy + 12, 11, 12)
    _add_room_label(msp, ox + 19.5, oy + 18, "DAUGHTER'S BEDROOM", "11ft x 12ft = 132 sq ft")

    # Daughter's Bathroom: (14,2)→(19,9)
    _draw_room_rect(msp, ox + 14, oy + 2, 5, 7)
    _add_room_label(msp, ox + 16.5, oy + 5.5, "DAUGH. BATH", "5ft x 7ft = 35 sq ft")

    # Balcony: (19,0)→(25,10)
    msp.add_lwpolyline([
        (ox + 19, oy), (ox + 25, oy), (ox + 25, oy + 10),
        (ox + 19, oy + 10), (ox + 19, oy)
    ], dxfattribs={'layer': 'WALLS_INT', 'linetype': 'DASHED', 'lineweight': 18})
    _add_room_label(msp, ox + 22, oy + 5, "BALCONY", "6ft x 10ft = 60 sq ft")

    # Staircase: (0,0)→(7,9)
    _draw_staircase(msp, ox, oy, 7, 9)
    _add_room_label(msp, ox + 3.5, oy + 7.5, "STAIRCASE [SW]", "7ft x 9ft")

    # Lobby
    _draw_room_rect(msp, ox + 7, oy + 9, 12, 3, 'WALLS_INT')
    _add_room_label(msp, ox + 13, oy + 10.5, "LOBBY", "")

    # Passage
    _draw_room_rect(msp, ox + 7, oy, 1, 9, 'WALLS_INT')

    # Pooja niche
    msp.add_lwpolyline([
        (ox + 18, oy + 22), (ox + 20, oy + 22),
        (ox + 20, oy + 23.5), (ox + 18, oy + 23.5), (ox + 18, oy + 22)
    ], dxfattribs={'layer': 'FURNITURE'})
    msp.add_text("POOJA", dxfattribs={
        'layer': 'FURNITURE', 'height': 0.3,
    }).set_placement((ox + 19, oy + 22.75), align=TextEntityAlignment.CENTER)

    # Furniture: beds
    # Master bed
    msp.add_lwpolyline([
        (ox + 1, oy + 11.5), (ox + 7, oy + 11.5),
        (ox + 7, oy + 17), (ox + 1, oy + 17), (ox + 1, oy + 11.5)
    ], dxfattribs={'layer': 'FURNITURE', 'linetype': 'DASHED'})
    msp.add_text("BED", dxfattribs={'layer': 'FURNITURE', 'height': 0.3}
                 ).set_placement((ox + 4, oy + 14.25), align=TextEntityAlignment.CENTER)

    # Daughter's bed
    msp.add_lwpolyline([
        (ox + 15, oy + 13.5), (ox + 19.5, oy + 13.5),
        (ox + 19.5, oy + 18), (ox + 15, oy + 18), (ox + 15, oy + 13.5)
    ], dxfattribs={'layer': 'FURNITURE', 'linetype': 'DASHED'})
    msp.add_text("BED", dxfattribs={'layer': 'FURNITURE', 'height': 0.3}
                 ).set_placement((ox + 17.25, oy + 15.75), align=TextEntityAlignment.CENTER)

    # Windows
    _draw_window(msp, ox + 3, oy + BUILD_D, ox + 7, oy + BUILD_D)   # Master N
    _draw_window(msp, ox, oy + 15, ox, oy + 19)                      # Master W
    _draw_window(msp, ox + 17, oy + BUILD_D, ox + 21, oy + BUILD_D) # Daughter N
    _draw_window(msp, ox + BUILD_W, oy + 16, ox + BUILD_W, oy + 20) # Daughter E
    _draw_window(msp, ox + 9.5, oy, ox + 12, oy)                     # Master Bath S
    _draw_window(msp, ox + 15.5, oy, ox + 17, oy)                    # Daughter Bath S

    # Doors
    _draw_door(msp, ox + 14, oy + 16, 'left', 2.5)   # Master BR
    _draw_door(msp, ox + 14, oy + 5, 'left', 2)       # Master Bath
    _draw_door(msp, ox + 14, oy + 12, 'right', 2.5)   # Daughter BR
    _draw_door(msp, ox + 14, oy + 4, 'right', 2)      # Daughter Bath
    _draw_door(msp, ox + 19, oy + 4, 'left', 2.5)     # Balcony

    # Dimensions
    _add_dim(msp, ox, oy, ox + BUILD_W, oy, -2)
    _add_dim(msp, ox, oy, ox, oy + BUILD_D, -2)
    _add_dim(msp, ox, oy + 10, ox + 14, oy + 10, 0.8)
    _add_dim(msp, ox + 14, oy + 12, ox + 25, oy + 12, 0.8)
    _add_dim(msp, ox + 14, oy + 12, ox + 14, oy + 24, 0.8)

    path = os.path.join(OUTPUT_DIR, "02_first_floor.dxf")
    doc.saveas(path)
    print(f"  [OK] {path}")


# ── SECOND FLOOR ──

def generate_second_floor():
    doc, msp = _setup_doc("SECOND FLOOR PLAN - Private Zone (600 sq ft)")
    _draw_plot(msp)
    _draw_building_outline(msp)
    _draw_column_grid(msp)

    ox, oy = BX, BY

    # Son's Bedroom: (0,10)→(15,24)
    _draw_room_rect(msp, ox, oy + 10, 15, 14)
    _add_room_label(msp, ox + 7.5, oy + 17, "SON'S BEDROOM", "14ft x 15ft = 210 sq ft")

    # Study / WFH: (15,12)→(25,24)
    _draw_room_rect(msp, ox + 15, oy + 12, 10, 12)
    _add_room_label(msp, ox + 20, oy + 18, "STUDY / WFH ROOM", "10ft x 12ft = 120 sq ft")

    # Common Bathroom: (8,2)→(13,9)
    _draw_room_rect(msp, ox + 8, oy + 2, 5, 7)
    _add_room_label(msp, ox + 10.5, oy + 5.5, "COMMON BATH", "5ft x 7ft = 35 sq ft")

    # Open Terrace: (15,0)→(25,10)
    msp.add_lwpolyline([
        (ox + 15, oy), (ox + 25, oy), (ox + 25, oy + 10),
        (ox + 15, oy + 10), (ox + 15, oy)
    ], dxfattribs={'layer': 'WALLS_INT', 'linetype': 'DASHED', 'lineweight': 18})
    _add_room_label(msp, ox + 20, oy + 5, "OPEN TERRACE", "10ft x 10ft = 100 sq ft")
    msp.add_text("(open-to-sky)", dxfattribs={
        'layer': 'ROOMS', 'height': 0.3,
    }).set_placement((ox + 20, oy + 3.5), align=TextEntityAlignment.CENTER)

    # Staircase: (0,0)→(7,9)
    _draw_staircase(msp, ox, oy, 7, 9)
    _add_room_label(msp, ox + 3.5, oy + 7.5, "STAIRCASE [SW]", "7ft x 9ft")

    # Passage
    _draw_room_rect(msp, ox + 7, oy + 9, 8, 3, 'WALLS_INT')
    _draw_room_rect(msp, ox + 13, oy + 2, 2, 7, 'WALLS_INT')
    _draw_room_rect(msp, ox + 7, oy, 1, 9, 'WALLS_INT')
    _add_room_label(msp, ox + 11, oy + 10.5, "PASSAGE", "")

    # Furniture: son's bed
    msp.add_lwpolyline([
        (ox + 1, oy + 11.5), (ox + 7, oy + 11.5),
        (ox + 7, oy + 17.5), (ox + 1, oy + 17.5), (ox + 1, oy + 11.5)
    ], dxfattribs={'layer': 'FURNITURE', 'linetype': 'DASHED'})
    msp.add_text("BED", dxfattribs={'layer': 'FURNITURE', 'height': 0.3}
                 ).set_placement((ox + 4, oy + 14.5), align=TextEntityAlignment.CENTER)

    # Study desk
    msp.add_lwpolyline([
        (ox + 16, oy + 21), (ox + 22, oy + 21),
        (ox + 22, oy + 23), (ox + 16, oy + 23), (ox + 16, oy + 21)
    ], dxfattribs={'layer': 'FURNITURE', 'linetype': 'DASHED'})
    msp.add_text("DESK", dxfattribs={'layer': 'FURNITURE', 'height': 0.3}
                 ).set_placement((ox + 19, oy + 22), align=TextEntityAlignment.CENTER)

    # Windows
    _draw_window(msp, ox + 3, oy + BUILD_D, ox + 7, oy + BUILD_D)   # Son N
    _draw_window(msp, ox, oy + 15, ox, oy + 19)                      # Son W
    _draw_window(msp, ox + 18, oy + BUILD_D, ox + 22, oy + BUILD_D) # Study N
    _draw_window(msp, ox + BUILD_W, oy + 17, ox + BUILD_W, oy + 21) # Study E
    _draw_window(msp, ox + 9.5, oy, ox + 11.5, oy)                   # Bath S

    # Doors
    _draw_door(msp, ox + 15, oy + 16, 'left', 2.5)    # Son's BR
    _draw_door(msp, ox + 15, oy + 12, 'right', 2.5)   # Study
    _draw_door(msp, ox + 13, oy + 4, 'left', 2)       # Common Bath
    _draw_door(msp, ox + 15, oy + 4, 'left', 2.5)     # Terrace opening

    # Dimensions
    _add_dim(msp, ox, oy, ox + BUILD_W, oy, -2)
    _add_dim(msp, ox, oy, ox, oy + BUILD_D, -2)
    _add_dim(msp, ox, oy + 10, ox + 15, oy + 10, 0.8)
    _add_dim(msp, ox + 15, oy + 12, ox + 25, oy + 12, 0.8)
    _add_dim(msp, ox + 15, oy + 12, ox + 15, oy + 24, 0.8)

    path = os.path.join(OUTPUT_DIR, "03_second_floor.dxf")
    doc.saveas(path)
    print(f"  [OK] {path}")


# ── ROOF TERRACE ──

def generate_roof():
    doc, msp = _setup_doc("ROOF TERRACE PLAN (600 sq ft)")
    _draw_plot(msp)
    _draw_building_outline(msp)

    ox, oy = BX, BY

    _add_room_label(msp, ox + BUILD_W / 2, oy + BUILD_D / 2,
                    "OPEN ROOF TERRACE",
                    "25ft x 24ft = 600 sq ft")

    # Mumty
    _draw_room_rect(msp, ox, oy, 7, 5)
    _add_room_label(msp, ox + 3.5, oy + 2.5, "MUMTY", "(stair head room)")

    # Water tank
    msp.add_lwpolyline([
        (ox + 1, oy + 18), (ox + 6, oy + 18),
        (ox + 6, oy + 23), (ox + 1, oy + 23), (ox + 1, oy + 18)
    ], dxfattribs={'layer': 'FURNITURE'})
    _add_room_label(msp, ox + 3.5, oy + 20.5, "WATER TANK", "[NW]")

    # Solar provision
    msp.add_lwpolyline([
        (ox + 8, oy + 6), (ox + 22, oy + 6),
        (ox + 22, oy + 14), (ox + 8, oy + 14), (ox + 8, oy + 6)
    ], dxfattribs={'layer': 'FURNITURE', 'linetype': 'DASHED'})
    msp.add_text("SOLAR PANEL PROVISION", dxfattribs={
        'layer': 'FURNITURE', 'height': 0.4,
    }).set_placement((ox + 15, oy + 10), align=TextEntityAlignment.CENTER)

    # Parapet note
    msp.add_text("Parapet: 3.5ft + MS Railing all around", dxfattribs={
        'layer': 'TEXT', 'height': 0.4,
    }).set_placement((ox + BUILD_W / 2, oy - 1.5), align=TextEntityAlignment.CENTER)

    _add_dim(msp, ox, oy, ox + BUILD_W, oy, -2)
    _add_dim(msp, ox, oy, ox, oy + BUILD_D, -2)

    path = os.path.join(OUTPUT_DIR, "04_roof_terrace.dxf")
    doc.saveas(path)
    print(f"  [OK] {path}")


if __name__ == "__main__":
    print("Generating DXF CAD files...")
    generate_ground_floor()
    generate_first_floor()
    generate_second_floor()
    generate_roof()
    print(f"\nAll DXF files saved to: {OUTPUT_DIR}/")
