"""
Generate floor plan images (PNG) for all floors of the 30x40 East-facing home.
Uses matplotlib to draw scaled, labeled, color-coded architectural floor plans.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "floor_plans")
os.makedirs(OUTPUT_DIR, exist_ok=True)

SCALE = 1.0
PLOT_W, PLOT_D = 40, 30  # East-West depth x North-South width (as drawn)
BUILD_W, BUILD_D = 25, 24
E_SETBACK, W_SETBACK = 10, 5
N_SETBACK, S_SETBACK = 3, 3

COLORS = {
    "living":    "#D4E8C2",
    "bedroom":   "#C9DAF8",
    "kitchen":   "#FDECC8",
    "bathroom":  "#D5E0F0",
    "staircase": "#E6D8C3",
    "passage":   "#F0EDED",
    "foyer":     "#E8F5E9",
    "balcony":   "#FFF9C4",
    "terrace":   "#FFF9C4",
    "study":     "#E1D5E7",
    "wc":        "#D5E0F0",
    "pooja":     "#FFE0B2",
    "parking":   "#ECEFF1",
    "setback":   "#FAFAFA",
    "plot":      "#F5F5F5",
}

WALL_COLOR = "#333333"
WALL_LW = 2.5
THIN_LW = 1.2
DIM_COLOR = "#888888"
WINDOW_COLOR = "#2196F3"
DOOR_COLOR = "#FF5722"


def _setup_figure(title, subtitle=""):
    fig, ax = plt.subplots(1, 1, figsize=(14, 12))
    ax.set_xlim(-2, PLOT_W + 4)
    ax.set_ylim(-4, PLOT_D + 4)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.suptitle(title, fontsize=18, fontweight='bold', y=0.97)
    if subtitle:
        ax.set_title(subtitle, fontsize=11, color="#555", pad=15)
    return fig, ax


def _draw_plot_boundary(ax):
    ax.add_patch(patches.Rectangle(
        (0, 0), PLOT_W, PLOT_D,
        linewidth=1.5, edgecolor='#999', facecolor=COLORS["plot"],
        linestyle='--', zorder=0
    ))
    ax.text(PLOT_W / 2, -2.5, "40 ft (East-West)", ha='center', fontsize=9, color=DIM_COLOR)
    ax.text(-1.5, PLOT_D / 2, "30 ft\n(N-S)", ha='center', va='center', fontsize=9,
            color=DIM_COLOR, rotation=90)


def _draw_compass(ax, x, y):
    ax.annotate('N', xy=(x, y + 1.8), fontsize=12, fontweight='bold',
                ha='center', va='center', color='#D32F2F')
    ax.annotate('', xy=(x, y + 1.5), xytext=(x, y),
                arrowprops=dict(arrowstyle='->', color='#D32F2F', lw=2))
    ax.text(x + 1.2, y + 0.7, 'E', fontsize=8, ha='center', color='#666')
    ax.text(x - 1.2, y + 0.7, 'W', fontsize=8, ha='center', color='#666')
    ax.text(x, y - 0.5, 'S', fontsize=8, ha='center', color='#666')


def _draw_room(ax, x, y, w, h, label, sublabel, color, fontsize=9):
    ax.add_patch(patches.Rectangle(
        (x, y), w, h,
        linewidth=WALL_LW, edgecolor=WALL_COLOR, facecolor=color, zorder=2
    ))
    lines = [label]
    if sublabel:
        lines.append(sublabel)
    text = '\n'.join(lines)
    ax.text(x + w / 2, y + h / 2, text,
            ha='center', va='center', fontsize=fontsize,
            fontweight='bold', color='#333', zorder=5,
            bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7, edgecolor='none'))


def _draw_window(ax, x1, y1, x2, y2):
    ax.plot([x1, x2], [y1, y2], color=WINDOW_COLOR, linewidth=4, solid_capstyle='round', zorder=6)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if x1 == x2:  # vertical wall
        ax.plot([x1 - 0.3, x1 + 0.3], [my, my], color=WINDOW_COLOR, lw=1.5, zorder=6)
    else:
        ax.plot([mx, mx], [y1 - 0.3, y1 + 0.3], color=WINDOW_COLOR, lw=1.5, zorder=6)


def _draw_door(ax, x, y, direction='right', size=2.5):
    """Draw a door arc. direction: 'right','left','up','down'"""
    import numpy as np
    if direction == 'right':
        arc = patches.Arc((x, y), size * 2, size * 2, angle=0, theta1=0, theta2=90,
                          color=DOOR_COLOR, lw=1.5, zorder=6)
    elif direction == 'left':
        arc = patches.Arc((x, y), size * 2, size * 2, angle=0, theta1=90, theta2=180,
                          color=DOOR_COLOR, lw=1.5, zorder=6)
    elif direction == 'up':
        arc = patches.Arc((x, y), size * 2, size * 2, angle=0, theta1=0, theta2=90,
                          color=DOOR_COLOR, lw=1.5, zorder=6)
    elif direction == 'down':
        arc = patches.Arc((x, y), size * 2, size * 2, angle=0, theta1=270, theta2=360,
                          color=DOOR_COLOR, lw=1.5, zorder=6)
    ax.add_patch(arc)


def _draw_staircase_symbol(ax, x, y, w, h):
    """Draw parallel lines to indicate staircase."""
    n_lines = 8
    for i in range(n_lines + 1):
        yi = y + i * h / n_lines
        ax.plot([x + 0.3, x + w - 0.3], [yi, yi], color='#666', lw=0.8, zorder=4)
    ax.annotate('', xy=(x + w / 2, y + h - 0.5), xytext=(x + w / 2, y + 0.5),
                arrowprops=dict(arrowstyle='->', color='#333', lw=1.5), zorder=5)


def _draw_dimension(ax, x1, y1, x2, y2, label, offset=0.6, fontsize=7):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if y1 == y2:  # horizontal
        ax.annotate('', xy=(x2, y1 - offset), xytext=(x1, y1 - offset),
                    arrowprops=dict(arrowstyle='<->', color=DIM_COLOR, lw=0.8))
        ax.text(mx, y1 - offset - 0.4, label, ha='center', fontsize=fontsize, color=DIM_COLOR)
    else:  # vertical
        ax.annotate('', xy=(x1 - offset, y2), xytext=(x1 - offset, y1),
                    arrowprops=dict(arrowstyle='<->', color=DIM_COLOR, lw=0.8))
        ax.text(x1 - offset - 0.5, my, label, ha='center', va='center',
                fontsize=fontsize, color=DIM_COLOR, rotation=90)


def _add_legend(ax):
    legend_items = [
        (WINDOW_COLOR, "Window"),
        (DOOR_COLOR, "Door swing"),
    ]
    for i, (c, lab) in enumerate(legend_items):
        ax.plot([PLOT_W + 1], [PLOT_D - 2 - i * 1.5], 's', color=c, markersize=8)
        ax.text(PLOT_W + 2, PLOT_D - 2 - i * 1.5, lab, fontsize=8, va='center')


def _add_orientation_labels(ax):
    ax.text(PLOT_W / 2, PLOT_D + 2.5, "NORTH", ha='center', fontsize=10,
            fontweight='bold', color='#D32F2F')
    ax.text(PLOT_W / 2, -3.5, "SOUTH", ha='center', fontsize=10,
            fontweight='bold', color='#666')
    ax.text(PLOT_W + 3, PLOT_D / 2, "EAST\n(ROAD)", ha='center', va='center',
            fontsize=10, fontweight='bold', color='#1B5E20')
    ax.text(-1.5, PLOT_D / 2, "WEST", ha='center', va='center', fontsize=10,
            fontweight='bold', color='#666', rotation=90)


# ─── Building origin in plot coordinates ───
# Building sits: East setback = 10ft from East boundary → building East wall at x = PLOT_W - E_SETBACK = 30
# Building West wall at x = W_SETBACK = 5
# Actually let's recalculate:
# Plot: 40ft E-W, 30ft N-S
# Road on East. East setback 10ft, West setback 5ft → building E-W = 40-10-5 = 25ft ✓
# North setback 3ft, South setback 3ft → building N-S = 30-3-3 = 24ft ✓
# Building SW corner in plot coords: (W_SETBACK, S_SETBACK) = (5, 3)
BX, BY = W_SETBACK, S_SETBACK  # building origin (SW corner)


def draw_site_plan():
    fig, ax = _setup_figure(
        "SITE PLAN — 30ft x 40ft East-Facing Plot",
        "Building footprint with setbacks, parking, and entry"
    )
    _draw_plot_boundary(ax)
    _add_orientation_labels(ax)
    _draw_compass(ax, PLOT_W + 2, 4)

    # Setback areas
    # East setback (parking)
    ax.add_patch(patches.Rectangle(
        (PLOT_W - E_SETBACK, 0), E_SETBACK, PLOT_D,
        facecolor=COLORS["parking"], edgecolor='none', alpha=0.5, zorder=1
    ))
    ax.text(PLOT_W - E_SETBACK / 2, PLOT_D / 2, "10ft EAST\nSETBACK\n(Parking &\nEntry)",
            ha='center', va='center', fontsize=8, color='#555', style='italic')

    # West setback
    ax.add_patch(patches.Rectangle(
        (0, 0), W_SETBACK, PLOT_D,
        facecolor=COLORS["setback"], edgecolor='none', alpha=0.5, zorder=1
    ))
    ax.text(W_SETBACK / 2, PLOT_D / 2, "5ft\nWEST",
            ha='center', va='center', fontsize=7, color='#999')

    # Building footprint
    ax.add_patch(patches.Rectangle(
        (BX, BY), BUILD_W, BUILD_D,
        linewidth=3, edgecolor='#1B5E20', facecolor='#E8F5E9', zorder=2
    ))
    ax.text(BX + BUILD_W / 2, BY + BUILD_D / 2,
            "BUILDING\n25ft x 24ft\n= 600 sq ft/floor\n(G+2)",
            ha='center', va='center', fontsize=12, fontweight='bold', color='#1B5E20')

    # Parking layout in East setback
    # Car
    car_x = PLOT_W - 8
    car_y = S_SETBACK + 2
    ax.add_patch(patches.Rectangle(
        (car_x, car_y), 6, 15,
        linewidth=1, edgecolor='#666', facecolor='#CFD8DC', zorder=3
    ))
    ax.text(car_x + 3, car_y + 7.5, "CAR\n6x15ft", ha='center', va='center', fontsize=8)

    # Bikes
    bike_x = PLOT_W - 8
    bike_y = S_SETBACK + 18
    ax.add_patch(patches.Rectangle(
        (bike_x, bike_y), 6, 6,
        linewidth=1, edgecolor='#666', facecolor='#CFD8DC', zorder=3
    ))
    ax.text(bike_x + 3, bike_y + 3, "BIKES\n(3)", ha='center', va='center', fontsize=8)

    # Entry walkway
    ax.add_patch(patches.Rectangle(
        (BX + BUILD_W, PLOT_D - N_SETBACK - 6), E_SETBACK, 4,
        linewidth=1, edgecolor='#999', facecolor='#FFF9C4', alpha=0.6,
        linestyle=':', zorder=3
    ))
    ax.text(BX + BUILD_W + E_SETBACK / 2, PLOT_D - N_SETBACK - 4,
            "ENTRY PATH", ha='center', fontsize=7, color='#666')

    # Main door indicator
    ax.plot([BX + BUILD_W, BX + BUILD_W], [PLOT_D - N_SETBACK - 5, PLOT_D - N_SETBACK - 2],
            color=DOOR_COLOR, lw=4, zorder=5)
    ax.text(BX + BUILD_W - 1.5, PLOT_D - N_SETBACK - 3.5, "MAIN\nDOOR",
            fontsize=7, color=DOOR_COLOR, fontweight='bold')

    # Gate
    ax.plot([PLOT_W, PLOT_W], [PLOT_D - 8, PLOT_D - 4], color='#333', lw=4, zorder=5)
    ax.text(PLOT_W + 0.5, PLOT_D - 6, "GATE", fontsize=8, fontweight='bold',
            rotation=90, va='center')

    # Road
    ax.add_patch(patches.Rectangle(
        (PLOT_W + 0.5, -1), 3, PLOT_D + 2,
        facecolor='#E0E0E0', edgecolor='#BDBDBD', zorder=0
    ))
    ax.text(PLOT_W + 2, PLOT_D / 2, "R O A D", ha='center', va='center',
            fontsize=10, color='#757575', rotation=90, fontweight='bold')

    # Dimensions
    _draw_dimension(ax, 0, 0, PLOT_W, 0, "40 ft", offset=1.5, fontsize=9)
    _draw_dimension(ax, 0, 0, 0, PLOT_D, "30 ft", offset=2.5, fontsize=9)
    _draw_dimension(ax, BX, BY, BX + BUILD_W, BY, "25 ft", offset=0.8)
    _draw_dimension(ax, BX, BY, BX, BY + BUILD_D, "24 ft", offset=1.2)

    fig.savefig(os.path.join(OUTPUT_DIR, "00_site_plan.png"), dpi=200, bbox_inches='tight',
                facecolor='white')
    plt.close(fig)
    print("  [OK] 00_site_plan.png")


def draw_ground_floor():
    fig, ax = _setup_figure(
        "GROUND FLOOR PLAN — Public & Service Zone",
        "Living Room | Kitchen | Entry Foyer | WC | Staircase  (600 sq ft)"
    )
    _draw_plot_boundary(ax)
    _add_orientation_labels(ax)
    _draw_compass(ax, PLOT_W + 2, 4)
    _add_legend(ax)

    # Building outline
    ax.add_patch(patches.Rectangle(
        (BX, BY), BUILD_W, BUILD_D,
        linewidth=3, edgecolor=WALL_COLOR, facecolor='white', zorder=1
    ))

    # ─── Rooms ───
    # Living Room: (0,10)→(20,24) in building coords → plot coords: (BX+0, BY+10)→(BX+20, BY+24)
    _draw_room(ax, BX, BY + 10, 20, 14, "LIVING ROOM", "14ft x 20ft = 280 sq ft",
               COLORS["living"], fontsize=10)

    # Entry Foyer: (20,16)→(25,24)
    _draw_room(ax, BX + 20, BY + 16, 5, 8, "ENTRY\nFOYER", "5x8ft",
               COLORS["foyer"], fontsize=8)

    # Kitchen: (16,0)→(25,10)
    _draw_room(ax, BX + 16, BY, 9, 10, "KITCHEN\n+ UTILITY", "9ft x 10ft = 90 sq ft",
               COLORS["kitchen"], fontsize=9)

    # Staircase: (0,0)→(7,9)
    _draw_room(ax, BX, BY, 7, 9, "STAIRCASE", "7x9ft [SW]",
               COLORS["staircase"], fontsize=8)
    _draw_staircase_symbol(ax, BX + 0.5, BY + 0.5, 6, 8)

    # WC: (7,0)→(12,4)
    _draw_room(ax, BX + 7, BY, 5, 4, "WC", "5x4ft",
               COLORS["wc"], fontsize=8)

    # Passage: (7,4)→(20,10) + (12,0)→(16,10)
    ax.add_patch(patches.Rectangle(
        (BX + 7, BY + 4), 13, 6,
        linewidth=THIN_LW, edgecolor=WALL_COLOR, facecolor=COLORS["passage"], zorder=2
    ))
    ax.add_patch(patches.Rectangle(
        (BX + 12, BY), 4, 4,
        linewidth=THIN_LW, edgecolor=WALL_COLOR, facecolor=COLORS["passage"], zorder=2
    ))
    ax.text(BX + 13, BY + 7, "PASSAGE", ha='center', va='center',
            fontsize=7, color='#999', style='italic')

    # Dining indicator in living room
    ax.add_patch(patches.Rectangle(
        (BX + 15, BY + 11), 4, 3,
        linewidth=0.8, edgecolor='#AAAAAA', facecolor='#FFF3E0',
        linestyle=':', zorder=3
    ))
    ax.text(BX + 17, BY + 12.5, "Dining\n4-seater", ha='center', fontsize=6,
            color='#999', style='italic')

    # Under-stair storage indicator
    ax.text(BX + 3.5, BY + 0.7, "storage\n(under-stair)", ha='center', fontsize=5,
            color='#AAAAAA', style='italic', zorder=6)

    # ─── Windows ───
    # W1: North wall, X=5 center, 4ft wide
    _draw_window(ax, BX + 3, BY + BUILD_D, BX + 7, BY + BUILD_D)
    # W2: North wall, X=12 center
    _draw_window(ax, BX + 10, BY + BUILD_D, BX + 14, BY + BUILD_D)
    # W3: West wall, Y=17 center
    _draw_window(ax, BX, BY + 15, BX, BY + 19)
    # W4: South wall (kitchen), X=20 center
    _draw_window(ax, BX + 18.5, BY, BX + 21.5, BY)
    # W5: ventilator WC on South wall
    _draw_window(ax, BX + 8.5, BY, BX + 10, BY)

    # ─── Doors ───
    # Main door: East wall at Y=20 (building coords)
    ax.plot([BX + BUILD_W, BX + BUILD_W], [BY + 19, BY + 22],
            color=DOOR_COLOR, lw=3, zorder=6)
    ax.text(BX + BUILD_W + 0.5, BY + 20.5, "MAIN\nDOOR", fontsize=7,
            color=DOOR_COLOR, fontweight='bold')

    # Kitchen door indicator
    ax.plot([BX + 16, BX + 16], [BY + 4, BY + 7],
            color=DOOR_COLOR, lw=2.5, zorder=6)

    # WC door
    ax.plot([BX + 12, BX + 12], [BY + 1, BY + 3.5],
            color=DOOR_COLOR, lw=2, zorder=6)

    # ─── Dimensions ───
    _draw_dimension(ax, BX, BY, BX + BUILD_W, BY, "25 ft", offset=2)
    _draw_dimension(ax, BX, BY, BX, BY + BUILD_D, "24 ft", offset=3)

    # Room internal dims
    _draw_dimension(ax, BX, BY + 10, BX + 20, BY + 10, "20 ft", offset=0.5, fontsize=6)
    _draw_dimension(ax, BX + 20.5, BY + 10, BX + 20.5, BY + 24, "14 ft", offset=-0.8, fontsize=6)

    # Parking area (in setback)
    ax.add_patch(patches.Rectangle(
        (BX + BUILD_W + 1, BY + 1), 6, 12,
        linewidth=0.8, edgecolor='#999', facecolor=COLORS["parking"],
        linestyle=':', zorder=1
    ))
    ax.text(BX + BUILD_W + 4, BY + 7, "CAR", ha='center', fontsize=7, color='#999')
    ax.add_patch(patches.Rectangle(
        (BX + BUILD_W + 1, BY + 14), 6, 5,
        linewidth=0.8, edgecolor='#999', facecolor=COLORS["parking"],
        linestyle=':', zorder=1
    ))
    ax.text(BX + BUILD_W + 4, BY + 16.5, "BIKES", ha='center', fontsize=7, color='#999')

    fig.savefig(os.path.join(OUTPUT_DIR, "01_ground_floor.png"), dpi=200, bbox_inches='tight',
                facecolor='white')
    plt.close(fig)
    print("  [OK] 01_ground_floor.png")


def draw_first_floor():
    fig, ax = _setup_figure(
        "FIRST FLOOR PLAN — Semi-Private Zone",
        "Master Bedroom | Daughter's Bedroom | Bathrooms | Balcony  (600 sq ft)"
    )
    _draw_plot_boundary(ax)
    _add_orientation_labels(ax)
    _draw_compass(ax, PLOT_W + 2, 4)
    _add_legend(ax)

    # Building outline
    ax.add_patch(patches.Rectangle(
        (BX, BY), BUILD_W, BUILD_D,
        linewidth=3, edgecolor=WALL_COLOR, facecolor='white', zorder=1
    ))

    # ─── Rooms ───
    # Master Bedroom: (0,10)→(14,24)
    _draw_room(ax, BX, BY + 10, 14, 14, "MASTER\nBEDROOM", "14ft x 14ft = 196 sq ft",
               COLORS["bedroom"], fontsize=10)

    # Master Bathroom: (8,2)→(14,10)
    _draw_room(ax, BX + 8, BY + 2, 6, 8, "MASTER\nBATH", "6x8ft = 48 sq ft",
               COLORS["bathroom"], fontsize=8)

    # Daughter's Bedroom: (14,12)→(25,24)
    _draw_room(ax, BX + 14, BY + 12, 11, 12, "DAUGHTER'S\nBEDROOM", "11ft x 12ft = 132 sq ft",
               COLORS["bedroom"], fontsize=9)

    # Daughter's Bathroom: (14,2)→(19,9)
    _draw_room(ax, BX + 14, BY + 2, 5, 7, "DAUGH.\nBATH", "5x7ft",
               COLORS["bathroom"], fontsize=7)

    # Balcony: (19,0)→(25,10)
    ax.add_patch(patches.Rectangle(
        (BX + 19, BY), 6, 10,
        linewidth=WALL_LW, edgecolor=WALL_COLOR, facecolor=COLORS["balcony"],
        linestyle='--', zorder=2
    ))
    ax.text(BX + 22, BY + 5, "BALCONY\n6x10ft = 60 sq ft\n(East-facing)",
            ha='center', va='center', fontsize=8, fontweight='bold', color='#333',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7, edgecolor='none'))

    # Staircase: (0,0)→(7,9)
    _draw_room(ax, BX, BY, 7, 9, "STAIRCASE", "7x9ft [SW]",
               COLORS["staircase"], fontsize=8)
    _draw_staircase_symbol(ax, BX + 0.5, BY + 0.5, 6, 8)

    # Lobby: (7,2)→(19,12)
    ax.add_patch(patches.Rectangle(
        (BX + 7, BY + 9, ), 7, 3,
        linewidth=THIN_LW, edgecolor=WALL_COLOR, facecolor=COLORS["passage"], zorder=2
    ))
    ax.add_patch(patches.Rectangle(
        (BX + 14, BY + 9), 5, 3,
        linewidth=THIN_LW, edgecolor=WALL_COLOR, facecolor=COLORS["passage"], zorder=2
    ))
    ax.text(BX + 12, BY + 10.5, "LOBBY", ha='center', va='center',
            fontsize=8, color='#888', style='italic')

    # Passage below lobby, connecting baths
    ax.add_patch(patches.Rectangle(
        (BX + 7, BY), 1, 9,
        linewidth=THIN_LW, edgecolor=WALL_COLOR, facecolor=COLORS["passage"], zorder=2
    ))

    # Pooja niche indicator
    ax.add_patch(patches.Rectangle(
        (BX + 18, BY + 22), 2, 1.5,
        linewidth=1, edgecolor='#FF8F00', facecolor=COLORS["pooja"], zorder=3
    ))
    ax.text(BX + 19, BY + 22.75, "POOJA", ha='center', va='center',
            fontsize=6, fontweight='bold', color='#E65100')

    # ─── Windows ───
    # Master BR: N wall, W wall
    _draw_window(ax, BX + 3, BY + BUILD_D, BX + 7, BY + BUILD_D)
    _draw_window(ax, BX, BY + 15, BX, BY + 19)
    # Daughter's BR: N wall, E wall
    _draw_window(ax, BX + 17, BY + BUILD_D, BX + 21, BY + BUILD_D)
    _draw_window(ax, BX + BUILD_W, BY + 16, BX + BUILD_W, BY + 20)
    # Master Bath: S wall
    _draw_window(ax, BX + 9.5, BY, BX + 12, BY)
    # Daughter's Bath: S wall ventilator
    _draw_window(ax, BX + 15.5, BY, BX + 17, BY)

    # ─── Doors ───
    # Master BR door to lobby
    ax.plot([BX + 14, BX + 14], [BY + 15.5, BY + 18.5],
            color=DOOR_COLOR, lw=2.5, zorder=6)
    # Master Bath door
    ax.plot([BX + 14, BX + 14], [BY + 5, BY + 7.5],
            color=DOOR_COLOR, lw=2, zorder=6)
    # Daughter's BR door
    ax.plot([BX + 14, BX + 14], [BY + 12.5, BY + 15],
            color=DOOR_COLOR, lw=2.5, zorder=6)
    # Daughter's Bath door
    ax.plot([BX + 14, BX + 14], [BY + 4, BY + 6.5],
            color=DOOR_COLOR, lw=2, zorder=6)
    # Balcony opening
    ax.plot([BX + 19, BX + 19], [BY + 3.5, BY + 6.5],
            color=DOOR_COLOR, lw=2, zorder=6)

    # ─── Dimensions ───
    _draw_dimension(ax, BX, BY, BX + BUILD_W, BY, "25 ft", offset=2)
    _draw_dimension(ax, BX, BY, BX, BY + BUILD_D, "24 ft", offset=3)
    _draw_dimension(ax, BX, BY + 10, BX + 14, BY + 10, "14 ft", offset=0.5, fontsize=6)
    _draw_dimension(ax, BX + 14.5, BY + 12, BX + 14.5, BY + 24, "12 ft", offset=-0.8, fontsize=6)

    fig.savefig(os.path.join(OUTPUT_DIR, "02_first_floor.png"), dpi=200, bbox_inches='tight',
                facecolor='white')
    plt.close(fig)
    print("  [OK] 02_first_floor.png")


def draw_second_floor():
    fig, ax = _setup_figure(
        "SECOND FLOOR PLAN — Private Zone",
        "Son's Bedroom | Study/WFH | Common Bath | Open Terrace  (600 sq ft)"
    )
    _draw_plot_boundary(ax)
    _add_orientation_labels(ax)
    _draw_compass(ax, PLOT_W + 2, 4)
    _add_legend(ax)

    # Building outline
    ax.add_patch(patches.Rectangle(
        (BX, BY), BUILD_W, BUILD_D,
        linewidth=3, edgecolor=WALL_COLOR, facecolor='white', zorder=1
    ))

    # ─── Rooms ───
    # Son's Bedroom: (0,10)→(15,24)
    _draw_room(ax, BX, BY + 10, 15, 14, "SON'S\nBEDROOM", "14ft x 15ft = 210 sq ft",
               COLORS["bedroom"], fontsize=10)

    # Study / WFH: (15,12)→(25,24)
    _draw_room(ax, BX + 15, BY + 12, 10, 12, "STUDY /\nWFH ROOM", "10ft x 12ft = 120 sq ft",
               COLORS["study"], fontsize=9)

    # Common Bathroom: (8,2)→(13,9)
    _draw_room(ax, BX + 8, BY + 2, 5, 7, "COMMON\nBATH", "5x7ft = 35 sq ft",
               COLORS["bathroom"], fontsize=8)

    # Open Terrace: (15,0)→(25,10)
    ax.add_patch(patches.Rectangle(
        (BX + 15, BY), 10, 10,
        linewidth=WALL_LW, edgecolor=WALL_COLOR, facecolor=COLORS["terrace"],
        linestyle='--', zorder=2
    ))
    ax.text(BX + 20, BY + 5,
            "OPEN\nTERRACE\n10x10ft = 100 sq ft\n(East-facing,\nopen-to-sky)",
            ha='center', va='center', fontsize=8, fontweight='bold', color='#333',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7, edgecolor='none'))

    # Staircase: (0,0)→(7,9)
    _draw_room(ax, BX, BY, 7, 9, "STAIRCASE", "7x9ft [SW]",
               COLORS["staircase"], fontsize=8)
    _draw_staircase_symbol(ax, BX + 0.5, BY + 0.5, 6, 8)

    # Passage: (7,2)→(15,12)
    ax.add_patch(patches.Rectangle(
        (BX + 7, BY + 9), 8, 3,
        linewidth=THIN_LW, edgecolor=WALL_COLOR, facecolor=COLORS["passage"], zorder=2
    ))
    ax.add_patch(patches.Rectangle(
        (BX + 13, BY + 2), 2, 7,
        linewidth=THIN_LW, edgecolor=WALL_COLOR, facecolor=COLORS["passage"], zorder=2
    ))
    ax.add_patch(patches.Rectangle(
        (BX + 7, BY), 1, 9,
        linewidth=THIN_LW, edgecolor=WALL_COLOR, facecolor=COLORS["passage"], zorder=2
    ))
    ax.text(BX + 11, BY + 10.5, "PASSAGE", ha='center', va='center',
            fontsize=7, color='#888', style='italic')

    # ─── Windows ───
    # Son's BR: N wall
    _draw_window(ax, BX + 3, BY + BUILD_D, BX + 7, BY + BUILD_D)
    # Son's BR: W wall
    _draw_window(ax, BX, BY + 15, BX, BY + 19)
    # Study: N wall
    _draw_window(ax, BX + 18, BY + BUILD_D, BX + 22, BY + BUILD_D)
    # Study: E wall
    _draw_window(ax, BX + BUILD_W, BY + 17, BX + BUILD_W, BY + 21)
    # Common Bath: S wall ventilator
    _draw_window(ax, BX + 9.5, BY, BX + 11.5, BY)

    # ─── Doors ───
    # Son's BR door
    ax.plot([BX + 15, BX + 15], [BY + 15.5, BY + 18.5],
            color=DOOR_COLOR, lw=2.5, zorder=6)
    # Study door
    ax.plot([BX + 15, BX + 15], [BY + 12.5, BY + 15],
            color=DOOR_COLOR, lw=2.5, zorder=6)
    # Common Bath door
    ax.plot([BX + 13, BX + 13], [BY + 4, BY + 6.5],
            color=DOOR_COLOR, lw=2, zorder=6)
    # Terrace opening
    ax.plot([BX + 15, BX + 15], [BY + 3.5, BY + 6.5],
            color=DOOR_COLOR, lw=2, zorder=6)

    # ─── Dimensions ───
    _draw_dimension(ax, BX, BY, BX + BUILD_W, BY, "25 ft", offset=2)
    _draw_dimension(ax, BX, BY, BX, BY + BUILD_D, "24 ft", offset=3)
    _draw_dimension(ax, BX, BY + 10, BX + 15, BY + 10, "15 ft", offset=0.5, fontsize=6)
    _draw_dimension(ax, BX + 15.5, BY + 12, BX + 15.5, BY + 24, "12 ft", offset=-0.8, fontsize=6)

    fig.savefig(os.path.join(OUTPUT_DIR, "03_second_floor.png"), dpi=200, bbox_inches='tight',
                facecolor='white')
    plt.close(fig)
    print("  [OK] 03_second_floor.png")


def draw_roof_plan():
    fig, ax = _setup_figure(
        "ROOF TERRACE PLAN",
        "Water tank | Solar provision | Staircase head room  (600 sq ft)"
    )
    _draw_plot_boundary(ax)
    _add_orientation_labels(ax)
    _draw_compass(ax, PLOT_W + 2, 4)

    # Building outline (roof)
    ax.add_patch(patches.Rectangle(
        (BX, BY), BUILD_W, BUILD_D,
        linewidth=3, edgecolor=WALL_COLOR, facecolor='#EFEBE9', zorder=1
    ))
    ax.text(BX + BUILD_W / 2, BY + BUILD_D / 2,
            "OPEN ROOF TERRACE\n25ft x 24ft = 600 sq ft\n\nWaterproofed surface\nParapet: 3.5ft + MS railing",
            ha='center', va='center', fontsize=11, fontweight='bold', color='#5D4037')

    # Mumty/Stairhead
    _draw_room(ax, BX, BY, 7, 5, "MUMTY\n(Stair head)", "7x5ft",
               COLORS["staircase"], fontsize=8)

    # Water tank (NW corner)
    ax.add_patch(patches.Rectangle(
        (BX + 1, BY + BUILD_D - 6), 5, 5,
        linewidth=1.5, edgecolor='#1565C0', facecolor='#BBDEFB', zorder=3
    ))
    ax.text(BX + 3.5, BY + BUILD_D - 3.5, "WATER\nTANK\n[NW]",
            ha='center', va='center', fontsize=8, fontweight='bold', color='#1565C0')

    # Solar panel zone (center-south)
    ax.add_patch(patches.Rectangle(
        (BX + 8, BY + 6), 14, 8,
        linewidth=1, edgecolor='#F57F17', facecolor='#FFF9C4', linestyle=':', zorder=2
    ))
    ax.text(BX + 15, BY + 10, "SOLAR PANEL\nPROVISION\n(optional)",
            ha='center', va='center', fontsize=9, color='#F57F17', style='italic')

    # Seating area (NE)
    ax.add_patch(patches.Rectangle(
        (BX + 18, BY + BUILD_D - 6), 6, 5,
        linewidth=1, edgecolor='#388E3C', facecolor='#C8E6C9', linestyle=':', zorder=2
    ))
    ax.text(BX + 21, BY + BUILD_D - 3.5, "TERRACE\nGARDEN /\nSEATING",
            ha='center', va='center', fontsize=7, color='#388E3C', style='italic')

    _draw_dimension(ax, BX, BY, BX + BUILD_W, BY, "25 ft", offset=2)
    _draw_dimension(ax, BX, BY, BX, BY + BUILD_D, "24 ft", offset=3)

    fig.savefig(os.path.join(OUTPUT_DIR, "04_roof_terrace.png"), dpi=200, bbox_inches='tight',
                facecolor='white')
    plt.close(fig)
    print("  [OK] 04_roof_terrace.png")


if __name__ == "__main__":
    print("Generating floor plan images...")
    draw_site_plan()
    draw_ground_floor()
    draw_first_floor()
    draw_second_floor()
    draw_roof_plan()
    print(f"\nAll images saved to: {OUTPUT_DIR}/")
