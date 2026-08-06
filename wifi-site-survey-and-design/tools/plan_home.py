"""
Part 1 floor plan: a single-story ranch home, ~76 ft x 40 ft plus an attached
garage. Geometry is in FEET with the main house's front-left interior corner
at local (0, 0); OX/OY shift the whole plan into positive ENE canvas space.

Layout (front of the house is the top / y = 0):

      0        24        34        50        60        76
   0  +--------+---------+---------+---------+---------+
      | (yard) | Foyer   | Living  | Bed 3 / | Master  |
   8  +--------+         | Room    | Office  | Bedroom |
      | GARAGE |         |         |         |         |
  18  |        +---------+---------+---------+         |
      |        |          Hall               |         |
  24  |        +---------+------+------+-----+---------+
      |        | Kitchen | Bed  | Hall | Master  | WIC |
  32  +---+----+ Dining  |  2   | Bath | Bath    |     |
      |Ut | Ldy|         |      |      |         |     |
  40  +---+----+---------+------+------+---------+-----+

Everything downstream (the ENE topology, the survey points, the drawn
floor-plan image) reads its coordinates from this one module, so the picture
in the README and the RF model in the emulator can never drift apart.
"""

OX, OY = 12.0, 20.0          # plan origin offset, in feet, into canvas space

W, H = 76.0, 40.0            # main-house interior envelope
GAR_X0, GAR_Y0, GAR_X1, GAR_Y1 = 0.0, 8.0, 24.0, 40.0


def P(fx, fy):
    """Local plan feet -> absolute feet (what enelib converts to pixels)."""
    return (fx + OX, fy + OY)


# ---------------------------------------------------------------------------
# Rooms: name, x0, y0, x1, y1, zone color
# ---------------------------------------------------------------------------

ROOMS = [
    ("Garage",              0,  8, 24, 32, "gray"),
    ("Utility / Mechanical", 0, 32, 12, 40, "gray"),
    ("Laundry / Mud",      12, 32, 24, 40, "gray"),
    ("Foyer",              24,  0, 34, 18, "green"),
    ("Living Room",        34,  0, 50, 18, "blue"),
    ("Bedroom 3 / Office", 50,  0, 60, 18, "purple"),
    ("Master Bedroom",     60,  0, 76, 24, "pink"),
    ("Hall",               24, 18, 60, 24, "green"),
    ("Kitchen / Dining",   24, 24, 44, 40, "orange"),
    ("Bedroom 2",          44, 24, 54, 40, "purple"),
    ("Hall Bath",          54, 24, 60, 33, "teal"),
    ("Linen",              54, 33, 60, 40, "teal"),
    ("Master Bath",        60, 24, 69, 40, "teal"),
    ("W.I.C.",             69, 24, 76, 40, "pink"),
]


# ---------------------------------------------------------------------------
# Walls. Each entry: (material, [(x, y), (x, y), ...]) - a polyline run.
# Doorways are simply gaps between runs; a closed interior door is a short
# "wood" segment; a window is a short "glass" segment punched into the
# exterior run. That is exactly how ENE's RF Wall pen tool models them.
# ---------------------------------------------------------------------------

WALLS = [
    # --- main house, north (front) exterior ---------------------------------
    ("brick",  [(24, 0), (27, 0)]),
    ("wood",   [(27, 0), (30, 0)]),                       # front door
    ("brick",  [(30, 0), (35, 0)]),
    ("glass",  [(35, 0), (42, 0)]),                       # living room window
    ("brick",  [(42, 0), (52, 0)]),                       # fireplace / chimney wall
    ("glass",  [(52, 0), (58, 0)]),                       # bedroom 3 window
    ("brick",  [(58, 0), (63, 0)]),
    ("glass",  [(63, 0), (68, 0)]),                       # master window
    ("brick",  [(68, 0), (70, 0)]),
    ("glass",  [(70, 0), (74, 0)]),                       # master window
    ("brick",  [(74, 0), (76, 0)]),

    # --- main house, east exterior ------------------------------------------
    ("brick",  [(76, 0), (76, 6)]),
    ("glass",  [(76, 6), (76, 14)]),                      # master window
    ("brick",  [(76, 14), (76, 40)]),

    # --- main house, south (rear) exterior ----------------------------------
    ("brick",  [(24, 40), (30, 40)]),
    ("glass",  [(30, 40), (38, 40)]),                     # dining slider
    ("brick",  [(38, 40), (46, 40)]),
    ("glass",  [(46, 40), (52, 40)]),                     # bedroom 2 window
    ("brick",  [(52, 40), (62, 40)]),
    ("glass",  [(62, 40), (66, 40)]),                     # master bath window
    ("brick",  [(66, 40), (76, 40)]),

    # --- main house, west exterior above the garage setback -----------------
    ("brick",  [(24, 0), (24, 8)]),

    # --- garage / house common wall (fire-rated assembly) -------------------
    ("brick",  [(24, 8), (24, 32)]),
    ("brick",  [(24, 32), (24, 34)]),
    ("wood",   [(24, 34), (24, 37)]),                     # mud room -> kitchen door
    ("brick",  [(24, 37), (24, 40)]),

    # --- garage exterior (cinder block) -------------------------------------
    ("concrete", [(0, 8), (3, 8)]),
    ("brick",    [(3, 8), (21, 8)]),                      # steel overhead door
    ("concrete", [(21, 8), (24, 8)]),
    ("concrete", [(0, 8), (0, 40)]),
    ("concrete", [(0, 40), (2, 40)]),
    ("wood",     [(2, 40), (5, 40)]),                     # utility service door
    ("concrete", [(5, 40), (12, 40)]),
    ("glass",    [(12, 40), (16, 40)]),                   # laundry window
    ("concrete", [(16, 40), (24, 40)]),
    ("brick",    [(0, 32), (16, 32)]),                    # garage -> mud room wall
    ("wood",     [(16, 32), (19, 32)]),                   # garage -> mud room door
    ("brick",    [(19, 32), (24, 32)]),
    ("drywall",  [(12, 32), (12, 40)]),                   # utility / laundry

    # --- interior partitions ------------------------------------------------
    ("drywall", [(34, 0), (34, 6)]),                      # foyer / living
    ("drywall", [(34, 10), (34, 18)]),                    #   (cased opening 6-10)
    ("drywall", [(50, 0), (50, 18)]),                     # living / bedroom 3
    ("drywall", [(60, 0), (60, 19)]),                     # bedroom 3 / master
    ("wood",    [(60, 19), (60, 22)]),                    # master bedroom door
    ("drywall", [(60, 22), (60, 24)]),

    # hall north wall (openings: foyer 26-30, living 40-44)
    ("drywall", [(24, 18), (26, 18)]),
    ("drywall", [(30, 18), (40, 18)]),
    ("drywall", [(44, 18), (53, 18)]),
    ("wood",    [(53, 18), (56, 18)]),                    # bedroom 3 door
    ("drywall", [(56, 18), (60, 18)]),

    # hall south wall (opening: kitchen 30-36)
    ("drywall", [(24, 24), (30, 24)]),
    ("drywall", [(36, 24), (47, 24)]),
    ("wood",    [(47, 24), (50, 24)]),                    # bedroom 2 door
    ("drywall", [(50, 24), (55, 24)]),
    ("wood",    [(55, 24), (58, 24)]),                    # hall bath door
    ("drywall", [(58, 24), (60, 24)]),

    ("drywall", [(44, 24), (44, 40)]),                    # kitchen / bedroom 2
    ("drywall", [(54, 24), (54, 40)]),                    # bedroom 2 / hall bath
    ("drywall", [(54, 33), (60, 33)]),                    # hall bath / linen
    ("drywall", [(60, 24), (60, 40)]),                    # master bath west wall

    # master suite interior
    ("drywall", [(60, 24), (62, 24)]),
    ("wood",    [(62, 24), (65, 24)]),                    # master bath door
    ("drywall", [(65, 24), (71, 24)]),
    ("drywall", [(74, 24), (76, 24)]),                    #   (W.I.C. opening 71-74)
    ("drywall", [(69, 24), (69, 40)]),                    # master bath / W.I.C.
]


# ---------------------------------------------------------------------------
# RF obstructions - the household metal. Coordinates are the icon CENTER.
# ---------------------------------------------------------------------------

RFOS = [
    ("Furnace-WH", 6.0, 36.0,  "furnace + water heater"),
    ("Fireplace",  46.0, 3.2,  "masonry fireplace"),
    ("Appliances", 28.0, 30.0, "fridge + range"),
]


# ---------------------------------------------------------------------------
# Signal survey points the students walk the laptop to.
# ---------------------------------------------------------------------------

SURVEY = [
    ("P1", 41.0,  9.0, "Living Room"),
    ("P2", 34.0, 32.0, "Kitchen / Dining"),
    ("P3", 28.5, 12.0, "Foyer"),
    ("P4", 12.0, 20.0, "Garage"),
    ("P5", 55.0, 14.0, "Bedroom 3 / Office"),
    ("P6", 49.0, 32.0, "Bedroom 2"),
    ("P7", 68.0, 11.0, "Master Bedroom"),
    ("P8", 64.5, 33.0, "Master Bath"),
]

# Candidate wired data drops the students choose between for the second AP.
DROPS = [
    ("D1", 41.0, 16.5, "Living room media wall"),
    ("D2", 57.0, 21.0, "Hall linen closet"),
    ("D3", 12.0, 12.0, "Garage workbench"),
]
